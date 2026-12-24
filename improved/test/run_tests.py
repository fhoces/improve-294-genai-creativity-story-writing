"""Tests on made-up files (no data of the authors). Run from the folder that holds code/: python3 test/run_tests.py
1. The preparation keeps the right rows, and the R regressions give the clustered standard errors computed here a second way.
2. The preparation stops when a rating column is missing.
3. The R script loads only the packages the README names."""
import os, re, subprocess, sys, tempfile
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEMS = ["novel", "original", "rare", "appropriate", "feasible", "publishable"]
rng = np.random.default_rng(1)
page = "participant._current_page_name"

def made_up(folder, drop=None):
    os.makedirs(f"{folder}/raw_data")
    n = 32
    w = pd.DataFrame({page: ["Finally"] * 30 + ["Story", None], "participant.code": [f"w{i}" for i in range(n)],
                      "participant.condition": [["human", "human_1AI", "human_5AI"][i % 3] for i in range(n)],
                      "ai_story_gen.1.player.story_id": [f"s{i}" for i in range(n)],
                      "follow_up.1.player.used_ai_tool": [1.0 if i in (0, 1) else (np.nan if i == 3 else 0.0) for i in range(n)],
                      "follow_up.2.player.used_ai_tool": [1.0 if i == 3 else np.nan for i in range(n)]})
    w.to_csv(f"{folder}/raw_data/writers-2023-06-28.csv", index=False)
    e = {page: ["Finally"] * 40 + ["Consent"] * 3, "participant.code": [f"e{i}" for i in range(43)]}
    for k in range(1, 11):
        used = k <= 4
        e[f"evaluator.{k}.player.story_id"] = [f"s{rng.integers(0, 30)}" if used else np.nan for _ in range(43)]
        for v in ITEMS:
            e[f"evaluator.{k}.player.{v}"] = rng.integers(1, 10, 43).astype(float) if used else np.nan
    if drop: del e[drop]
    pd.DataFrame(e).to_csv(f"{folder}/raw_data/evaluators-2023-07-06.csv", index=False)

def run(*a):
    return subprocess.run(a, cwd=HERE, capture_output=True, text=True)

def clustered(d, y):
    X = np.column_stack([np.ones(len(d)), d.condition == 2, d.condition == 3]).astype(float); Y = d[y].to_numpy(float)
    A = np.linalg.inv(X.T @ X); b = A @ X.T @ Y; u = Y - X @ b; M = np.zeros((3, 3)); G = d.eval_id.nunique(); N = len(d)
    for _, i in d.reset_index(drop=True).groupby("eval_id").groups.items():
        s = X[i].T @ u[i]; M += np.outer(s, s)
    V = A @ M @ A * G / (G - 1) * (N - 1) / (N - 3)
    return b[2], np.sqrt(V[2, 2]), b[1:] @ np.linalg.inv(V[1:, 1:]) @ b[1:] / 2, N

with tempfile.TemporaryDirectory() as t:
    made_up(f"{t}/a")
    r = run(sys.executable, "code/prepare_from_raw.py", f"{t}/a", f"{t}/a/out"); assert r.returncode == 0, r.stderr
    w = pd.read_csv(f"{t}/a/out/writers_chain.csv"); e = pd.read_csv(f"{t}/a/out/evaluators_chain.csv")
    assert len(w) == 30 and len(e) == 160, (len(w), len(e))
    assert set(w.story_id[w.human_admitted == 1]) == {"s0", "s3"}      # s1 is not in the Human only condition; s3 comes from the second form
    r = run("Rscript", "code/main_from_processed.R", f"{t}/a/out", f"{t}/a/s3.tsv"); assert r.returncode == 0, r.stderr
    d = e.merge(w[w.human_admitted == 0][["story_id", "condition"]], on="story_id"); res = pd.read_csv(f"{t}/a/s3.tsv", sep="\t").set_index("outcome")
    for y in ("eval_novel_index", "eval_useful_index"):
        b, se, F, N = clustered(d, y); o = res.loc[y]
        assert np.allclose([b, se, F, N], [o.b_cond3, o.se_cond3, o.F, o.N], rtol=1e-8), (y, b, se, F, N, o)
    print("test 1 passed: rows, and clustered standard errors a second way")
    made_up(f"{t}/b", drop="evaluator.3.player.story_id")
    r = run(sys.executable, "code/prepare_from_raw.py", f"{t}/b", f"{t}/b/out"); assert r.returncode != 0, "a missing column went unnoticed"
    print("test 2 passed: a missing column stops the preparation")
libs = set(re.findall(r"library\((\w+)\)", open(f"{HERE}/code/main_from_processed.R").read()))
assert libs == {"haven", "sandwich"}, libs
print("test 3 passed: only haven and sandwich are loaded")
