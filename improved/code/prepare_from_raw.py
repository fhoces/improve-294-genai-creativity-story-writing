"""Rebuild, from the authors' raw CSVs, the parts of the processed tables that feed Table S3.
Translates 01_writer_process_output.do (lines 8-9, 17-18, 40-64, 66-77) and
02_evaluator_process_output.do (lines 8-17, 25-33, 39, 86, 94-95, 165) to pandas.
Not rebuilt (off the chain of the main output): DAT scores (GloVe), similarity (OpenAI embeddings), demographics, the simulated-idea fill.
Usage: python3 prepare_from_raw.py <package folder> <output folder>
"""
import sys, os
import pandas as pd, numpy as np

pkg, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

# ---- writers (01) ----
w = pd.read_csv(f"{pkg}/raw_data/writers-2023-06-28.csv", low_memory=False)
n_raw = len(w)
w = w[w["participant._current_page_name"].notna()]                 # drop if mi(page): 169 (01 line 43)
w = w[w["participant._current_page_name"] != "ConsentDropout"]     # 22 (line 45)
w = w[w["participant._current_page_name"] == "Finally"]            # keep if Finally (line 47)
cond_map = {"human": 1, "human_1AI": 2, "human_5AI": 3, "AI": 4}   # lines 53-56
w["condition"] = w["participant.condition"].map(cond_map)
w["story_id"] = w["ai_story_gen.1.player.story_id"]
# used_ai_tool: follow_up.1 first, filled from follow_up.2 when missing (lines 22, 67-69)
u1 = w["follow_up.1.player.used_ai_tool"]; u2 = w["follow_up.2.player.used_ai_tool"]
w["writer_used_ai_tool"] = u1.where(u1.notna(), u2)
# human_admitted (line 77): Human only and used_ai_tool nonmissing and nonzero (Stata: true if nonzero and not missing)
def truthy(s):
    if s.dtype == object:
        s = s.map({"True": 1, "False": 0, "true": 1, "false": 0}).astype(float)
    return s.astype(float)
wu = truthy(w["writer_used_ai_tool"])
w["human_admitted"] = ((w["condition"] == 1) & wu.notna() & (wu != 0)).astype(int)
w["writer_id"] = w["participant.code"]
wk = w[["writer_id", "story_id", "condition", "human_admitted", "writer_used_ai_tool"]]
wk.to_csv(f"{out}/writers_chain.csv", index=False)

# ---- evaluators (02) ----
e = pd.read_csv(f"{pkg}/raw_data/evaluators-2023-07-06.csv", low_memory=False)
n_ev_raw = len(e)
e = e[e["participant._current_page_name"] == "Finally"]            # line 15
rows = []
items = ["story_id", "novel", "original", "rare", "appropriate", "feasible", "publishable"]
for k in range(1, 11):                                             # reshape long, j = story_number (line 86)
    cols = {i: f"evaluator.{k}.player.{i}" for i in items}
    gone = [c for c in cols.values() if c not in e.columns]
    if gone:
        sys.exit(f"Missing in the evaluators file: {gone}. Nothing written for the evaluators.")
    d = pd.DataFrame({"eval_id": e["participant.code"].values, "story_number": k})
    for i, c in cols.items():
        d["story_id" if i == "story_id" else f"eval_{i}"] = e[c].values
    rows.append(d)
long = pd.concat(rows, ignore_index=True)
long["story_id"] = long["story_id"].replace({".": np.nan, "": np.nan})
long = long[long["story_id"].notna()]                              # drop if mi(story_id), line 165
for c in ["eval_novel", "eval_original", "eval_rare", "eval_appropriate", "eval_feasible", "eval_publishable"]:
    long[c] = pd.to_numeric(long[c], errors="coerce")
long["eval_novel_index"] = long[["eval_novel", "eval_original", "eval_rare"]].mean(axis=1, skipna=True)        # egen rowmean (line 94)
long["eval_useful_index"] = long[["eval_appropriate", "eval_feasible", "eval_publishable"]].mean(axis=1, skipna=True)
long.to_csv(f"{out}/evaluators_chain.csv", index=False)

print("writers raw rows", n_raw, "-> Finally", len(w), "| human_admitted", int(w.human_admitted.sum()))
print(w.groupby("condition").size().to_dict(), "| admitted by condition", w.groupby("condition").human_admitted.sum().to_dict())
print("evaluators raw rows", n_ev_raw, "-> Finally", len(e), "| evaluator-story rows", len(long))
