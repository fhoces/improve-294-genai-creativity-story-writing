"""Compare out/s3_from_processed.tsv and out/s3_from_raw.tsv with the printed Table S3 (arXiv v2, PDF page 24).
Match rule for the main output: coefficient within 4 percent of the printed value, same sign. Other cells: equal when rounded to the printed digits."""
import pandas as pd, sys
printed = {  # outcome: (b1, se1, b5, se5, const, se_const, N, F, adjR2)
 "eval_novel_index":  (0.207,0.089,0.311,0.087,3.851,0.076,3519,6.42,0.0033),
 "eval_novel":        (0.215,0.096,0.304,0.095,4.023,0.083,3519,5.18,0.0028),
 "eval_original":     (0.168,0.094,0.339,0.093,3.972,0.081,3519,6.65,0.0032),
 "eval_rare":         (0.237,0.093,0.289,0.089,3.559,0.078,3519,5.68,0.0029),
 "eval_useful_index": (0.185,0.090,0.453,0.090,5.023,0.073,3519,13.2,0.0073),
 "eval_appropriate":  (0.132,0.090,0.324,0.092,5.708,0.078,3519,6.35,0.0032),
 "eval_feasible":     (0.193,0.101,0.518,0.100,4.810,0.082,3519,14.1,0.0075),
 "eval_publishable":  (0.230,0.105,0.518,0.106,4.551,0.086,3519,12.3,0.0070),
}
cols = ["b_cond2","se_cond2","b_cond3","se_cond3","constant","se_const","N","F","adjR2"]
dig  = [3,3,3,3,3,3,0,None,4]
out=[]; bad=0; total=0
for tag, f in (("processed route","out/s3_from_processed.tsv"),("raw route","out/s3_from_raw.tsv")):
    d = pd.read_csv(f, sep="\t").set_index("outcome")
    out.append(f"## {tag}")
    for y,p in printed.items():
        for c,pv,dg in zip(cols,p,dig):
            v = d.loc[y,c]
            if c=="F":
                ok = abs(v-pv) < (0.05 if pv>=10 else 0.005) + 1e-9   # printed to 3 significant digits
            else:
                ok = round(v,dg)==round(pv,dg) if dg is not None else False
            total+=1; bad += (not ok)
            out.append(f"{y:18s} {c:9s} printed {pv:<8} ours {v:<10.5f} {'ok' if ok else 'DIFFERENT'}")
    for y,c in (("eval_novel_index","b_cond3"),("eval_useful_index","b_cond3")):
        v=d.loc[y,c]; pv=printed[y][2]
        out.append(f"MAIN {y} 5-idea coefficient: printed {pv}, ours {v:.4f}, relative gap {abs(v-pv)/pv*100:.2f} percent, same sign {v*pv>0}: {'PASS' if abs(v-pv)/pv<0.04 and v*pv>0 else 'FAIL'}")
    for y,pct in (("eval_novel_index",8.1),("eval_useful_index",9.0)):
        v=d.loc[y,"b_cond3"]/d.loc[y,"constant"]*100
        out.append(f"PERCENT {y}: text {pct}, ours {v:.2f}, rounds to printed: {round(v,1)==pct}")
out.append(f"{total//2} printed cells, each compared on two routes: {total} comparisons, {bad} different")
open("out/checks.txt","w").write("\n".join(out)+"\n"); print("\n".join(out[-5:]))
sys.exit(1 if bad or any("FAIL" in x for x in out) else 0)
