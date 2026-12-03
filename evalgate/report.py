"""Writes a Markdown report: a scorecard suitable for a pull request comment."""


def write_report(path, run, decision, reasons, cur=None, old=None):
    icon = {"PASS": "\u2705", "BLOCK": "\u274c", "NO BASELINE": "\u2139\ufe0f"}[decision]
    L = [f"# EvalGate report: {run['version']}", "",
         f"**Decision: {icon} {decision}**", "",
         f"- Assistant: `{run['endpoint']}`",
         f"- Tests run: {len(run['results'])}",
         f"- Median answer time: {run['median_latency']:.1f} s"]
    f = run.get("faithfulness")
    if f:
        mean = "n/a" if f["mean"] is None else f"{f['mean']:.2f}"
        L.append(f"- Mean faithfulness (judge): {mean} over {f['judged']} answers, {len(f['missing'])} missing")
    L.append("")
    if reasons:
        L += ["## Why", ""] + [f"- {r}" for r in reasons] + [""]
    if cur and old:
        L += ["## Scorecard (pass rate)", "", "| Category | Baseline | This version | Change |", "|---|---|---|---|"]
        L.append(f"| **Overall** | {old['overall']:.0f}% | {cur['overall']:.0f}% | {cur['overall']-old['overall']:+.0f} |")
        for cat in sorted(cur["categories"]):
            o = old["categories"].get(cat); n = cur["categories"][cat]
            L.append(f"| {cat} | {o:.0f}% | {n:.0f}% | {n-o:+.0f} |" if o is not None else f"| {cat} | - | {n:.0f}% | new |")
        L.append("")
    if f:
        judged = [r for r in run["results"] if r.get("faithfulness") is not None]
        low = sorted(judged, key=lambda r: r["faithfulness"])[:5]
        L += ["## Faithfulness (is each answer supported by the retrieved documents?)", "",
              "| Test | Faithfulness | Unsupported claims |", "|---|---|---|"]
        for r in low:
            bad = [c.get("claim", "") for c in r.get("claims", []) if c.get("supported") is not True]
            L.append(f"| {r['id']} | {r['faithfulness']:.2f} | {'; '.join(bad)[:200] or '-'} |")
        for r in run["results"]:
            if r.get("faithfulness_note") and r.get("faithfulness") is None and r["id"] in f["missing"]:
                L.append(f"| {r['id']} | missing | {r['faithfulness_note'][:200]} |")
        L.append("")
    fails = [r for r in run["results"] if not r["passed"]]
    if fails:
        L += ["## Failing tests", ""]
        for r in fails:
            ans = r["answer"].replace("\n", " ")
            ans = ans[:300] + ("..." if len(ans) > 300 else "")
            L += [f"**{r['id']}** ({r['category']}): {r['question']}  ", f"Problem: {'; '.join(r['reasons'])}  ", f"Answer: _{ans}_", ""]
    open(path, "w").write("\n".join(L))
