#!/usr/bin/env python3
"""Build the LaTeX tables of the report from the curated CSV files.

The script reads only ``data/*.csv`` inside this report directory.  The
Wilcoxon and Mann-Whitney implementations are imported from the project's
``Pathfinding`` source tree, which must sit next to the report directory.
"""

from __future__ import annotations

import csv
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TABLES = ROOT / "tables"
TABLES.mkdir(exist_ok=True)

sys.path.insert(0, str(ROOT.parent / "Pathfinding" / "src"))
from pathfinding.metrics import mann_whitney_u, wilcoxon_signed_rank  # noqa: E402


def read(name: str) -> list[dict]:
    with (DATA / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def vals(rows: list[dict], key: str) -> list[float]:
    out = []
    for row in rows:
        raw = row.get(key, "")
        if raw in ("", "nan", "None", "n/a"):
            continue
        out.append(float(raw))
    return out


def median(rows: list[dict], key: str) -> float | None:
    v = vals(rows, key)
    return statistics.median(v) if v else None


def iqr(rows: list[dict], key: str) -> float | None:
    v = sorted(vals(rows, key))
    if len(v) < 4:
        return None
    q1, _, q3 = statistics.quantiles(v, n=4, method="inclusive")
    return q3 - q1


def fnum(x: float | None, digits: int = 1, commas: bool = True) -> str:
    if x is None:
        return "n/a"
    if commas:
        return f"{x:,.{digits}f}"
    return f"{x:.{digits}f}"


def fgap(x: float | None, digits: int = 4) -> str:
    if x is None:
        return "n/a"
    if abs(x) < 0.5 * 10 ** (-digits):
        x = 0.0
    return f"{x:.{digits}f}"


def fp(p: float | None) -> str:
    if p is None:
        return "n/a"
    if p < 1e-300:
        return r"$<10^{-300}$"
    if p < 1e-3:
        mant, exp = f"{p:.2e}".split("e")
        return rf"${mant}\times10^{{{int(exp)}}}$"
    return f"{p:.4f}"


def write(name: str, text: str) -> None:
    (TABLES / name).write_text(text, encoding="utf-8")


def table(body: str, caption: str, label: str, *, size: str = "\\small",
          tabcolsep: str = "4pt", notes: str | None = None) -> str:
    out = [
        r"\begin{table}[htbp]",
        r"\centering",
        f"\\caption{{{caption}}}" if caption else "",
        f"\\label{{{label}}}",
        size,
        f"\\setlength{{\\tabcolsep}}{{{tabcolsep}}}",
        body.strip(),
    ]
    if notes:
        out += [
            r"\par\smallskip",
            r"\begin{minipage}{\linewidth}",
            r"\footnotesize " + notes,
            r"\end{minipage}",
        ]
    out.append(r"\end{table}")
    out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Main benchmark by family
# ---------------------------------------------------------------------------
main = read("main.csv")
rows = []
for algo, label in [
    ("astar", r"A$^*$"),
    ("thetastar", r"Theta$^*$"),
    ("jps", "JPS"),
    ("aco", "ACO naive"),
]:
    for fam in ("room", "maze"):
        sub = [r for r in main if r["algorithm"] == algo and r["family"] == fam]
        ok = [r for r in sub if r["success"] == "1"]
        gap = median(ok, "gap") if ok else None
        rows.append(
            f"{label} & {fam} & {len(sub):,} & {100 * len(ok) / len(sub):.1f} & "
            f"{fnum(median(sub, 'runtime_ms'), 1)} & {fgap(gap)} & "
            f"{'n/a' if algo == 'aco' else fnum(median(sub, 'expanded'), 1)} \\\\"
        )
body = r"""\begin{tabular}{@{}llrrrrr@{}}
\toprule
Algorithm & Family & $N$ & Success (\%) & Runtime (ms) & Gap & Expanded \\
\midrule
""" + "\n".join(rows[:6]) + "\n\\midrule\n" + "\n".join(rows[6:]) + r"""
\bottomrule
\end{tabular}"""
write(
    "main_family.tex",
    table(
        body,
        "Main benchmark on the 70 TEST scenarios. Runtime and expanded are medians over all runs; "
        "gap is the median over successful runs only. $N$ counts runs: deterministic algorithms contribute "
        "one run per scenario, ACO 30 seeds per scenario. ACO has no expanded-node metric.",
        "tab:main",
        notes=(
            "A$^*$ and JPS have gap exactly 0 on every scenario (verified against the theoretical optimum); "
            "Theta$^*$ has a negative gap because any-angle paths can be shorter than grid paths. "
            "The ACO naive gap is based on only 30 successful runs (room); it has no successful maze run. "
            "Source: \\path{results/final/main.csv}."
        ),
    ),
)

# ---------------------------------------------------------------------------
# ACO variants by family
# ---------------------------------------------------------------------------
aco_main = read("main.csv")
aco_sources = [
    ("ACO naive", "main.csv", "aco"),
    (r"ACO-Dijkstra ($\beta=2.5$)", "aco_informed_dijkstra_beta2.5.csv", "aco-informed-dijkstra"),
    (r"ACO-Dijkstra ($\beta=8$)", "aco_informed_dijkstra_beta8.csv", "aco-informed-dijkstra"),
    (r"ACO-Octile ($\beta=8$)", "aco_informed_octile_beta8.csv", "aco-informed-octile"),
]
rows = []
for label, fname, algo in aco_sources:
    data = aco_main if fname == "main.csv" else read(fname)
    for fam in ("room", "maze"):
        sub = [r for r in data if r["algorithm"] == algo and r["family"] == fam]
        ok = [r for r in sub if r["success"] == "1"]
        rows.append(
            f"{label} & {fam} & {len(sub):,} & {100 * len(ok) / len(sub):.1f} & "
            f"{fgap(median(ok, 'gap'))} & {fgap(iqr(ok, 'gap'))} & "
            f"{fnum(median(sub, 'evaluations'), 1)} \\\\"
        )
body = r"""\begin{tabular}{@{}llrrrrr@{}}
\toprule
Variant & Family & $N$ & Success (\%) & Median gap & IQR gap & Median evals \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}"""
write(
    "aco_family.tex",
    table(
        body,
        "ACO variants on the 70 TEST scenarios with 30 seeds per scenario. All variants use "
        "a 500 ms budget. Gap statistics are computed on successful runs only; the IQR is the "
        "interquartile range of the gap over those runs.",
        "tab:aco-family",
        notes=(
            "ACO naive is the pure metaheuristic baseline; the Dijkstra and octile variants are the "
            "hybrid A$^*$--ACO extension. The Dijkstra potential is a per-scenario cost-to-go array; "
            "its construction is excluded from the ACO search timer and costs about 2 MiB "
            "(Table~\\ref{tab:memory}). Sources: \\path{results/final/main.csv} and "
            "\\path{results/final/aco_informed_*.csv}."
        ),
    ),
)

# ---------------------------------------------------------------------------
# ACO hyperparameter sweeps (TUNE)
# ---------------------------------------------------------------------------
sweep_files = [
    (r"$\alpha$", "aco_sweep_alpha.csv"),
    (r"$\beta$", "aco_sweep_beta.csv"),
    (r"$\rho$", "aco_sweep_rho.csv"),
    (r"$n_{\mathrm{ants}}$", "aco_sweep_n_ants.csv"),
]
rows = []
for sweep, fname in sweep_files:
    data = read(fname)
    for i, r in enumerate(data):
        first = rf"\multirow{{{len(data)}}}{{*}}{{{sweep}}}" if i == 0 else ""
        rows.append(
            f"{first} & \\texttt{{{r['config'].replace('_', '\\_')}}} & {float(r['succ_pct']):.1f} & "
            f"{float(r['med_gap']):.4f} & {float(r['iqr_gap']):.4f} & "
            f"{float(r['med_evals']):.1f} \\\\"
        )
    rows.append(r"\midrule")
rows = rows[:-1]
body = r"""\begin{tabular}{@{}llrrrr@{}}
\toprule
Sweep & Configuration & Success (\%) & Median gap & IQR gap & Median evals \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}"""
write(
    "aco_sweep.tex",
    table(
        body,
        "Hyperparameter sweeps on the TUNE split (12 room scenarios, 10 runs per configuration, "
        "300 ms budget). Unless varied in the named sweep, parameters are $\\alpha=1.0$, "
        "$\\beta=2.5$, $\\rho=0.1$, and $n_{\\mathrm{ants}}=30$.",
        "tab:aco-sweep",
        notes=(
            "The sweep files are on TUNE, not TEST. $\\beta$ is the only parameter whose change "
            "produces a large success-rate change; $\\beta=8$ is selected for the primary informed "
            "configuration. Source: \\path{results/final/aco_sweep_*.csv}."
        ),
    ),
)

# ---------------------------------------------------------------------------
# JPS vs A* by family
# ---------------------------------------------------------------------------
jps = read("jps_vs_astar.csv")
pairs: dict[tuple[str, str], dict[str, dict]] = defaultdict(dict)
for r in jps:
    pairs[(r["map"], r["scenario_index"])][r["algorithm"]] = r


def paired_ratio(a: str, b: str, key: str, fam: str | None = None) -> float:
    selected = [
        p for p in pairs.values()
        if (fam is None or p[a]["family"] == fam) and a in p and b in p
    ]
    return statistics.median(float(p[a][key]) / float(p[b][key]) for p in selected)


def paired_values(a: str, b: str, key: str, fam: str | None = None):
    selected = [
        p for p in pairs.values()
        if (fam is None or p[a]["family"] == fam) and a in p and b in p
    ]
    return [float(p[a][key]) for p in selected], [float(p[b][key]) for p in selected]


rows = []
for fam, n in (("room", 40), ("maze", 30), ("overall", 70)):
    f = None if fam == "overall" else fam
    selected = [p for p in pairs.values() if f is None or p["astar"]["family"] == f]
    x_rt, y_rt = paired_values("astar", "jps", "runtime_ms", f)
    x_ex, y_ex = paired_values("astar", "jps", "expanded", f)
    p_rt = wilcoxon_signed_rank(x_rt, y_rt).p_value
    p_ex = wilcoxon_signed_rank(x_ex, y_ex).p_value
    rows.append(
        f"{fam} & {n} & {fnum(median([p['astar'] for p in selected], 'expanded'), 1)} & "
        f"{fnum(median([p['jps'] for p in selected], 'expanded'), 1)} & "
        f"{paired_ratio('astar', 'jps', 'expanded', f):.2f} & "
        f"{fnum(median([p['astar'] for p in selected], 'runtime_ms'), 1)} & "
        f"{fnum(median([p['jps'] for p in selected], 'runtime_ms'), 1)} & "
        f"{paired_ratio('astar', 'jps', 'runtime_ms', f):.2f} & {fp(p_ex)} & {fp(p_rt)} \\\\"
    )
body = r"""\begin{tabular}{@{}lrrrrrrrrr@{}}
\toprule
Family & $n$ & A$^*$ exp. & JPS exp. & Median ratio & A$^*$ ms & JPS ms & Median speedup & $p_{\mathrm{exp}}$ & $p_{\mathrm{rt}}$ \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}"""
write(
    "jps_family.tex",
    table(
        body,
        "JPS versus A$^*$ on the 70 TEST scenarios. Medians are shown for expanded nodes and runtime; "
        "the expansion ratio and speedup are medians of the per-scenario ratios (A$^*/$JPS). "
        "The last two columns report two-sided Wilcoxon signed-rank tests over paired scenarios.",
        "tab:jps-family",
        tabcolsep="3pt",
        size="\\footnotesize",
        notes=(
            "All 70/70 pairs are valid and have the same path cost. Ratios are paired medians, so "
            "they need not equal the ratio of the two displayed medians. Source: "
            "\\path{results/final/jps_vs_astar.csv}."
        ),
    ),
)

# ---------------------------------------------------------------------------
# JPS jump-cache ablation
# ---------------------------------------------------------------------------
rows = []
for fam, n in (("room", 40), ("maze", 30), ("overall", 70)):
    f = None if fam == "overall" else fam
    selected = [p for p in pairs.values() if f is None or p["astar"]["family"] == f]
    x_rt, y_rt = paired_values("jps", "jps_cached", "runtime_ms", f)
    p_rt = wilcoxon_signed_rank(x_rt, y_rt).p_value
    rows.append(
        f"{fam} & {n} & {fnum(median([p['jps'] for p in selected], 'runtime_ms'), 1)} & "
        f"{fnum(median([p['jps_cached'] for p in selected], 'runtime_ms'), 1)} & "
        f"{fnum(median([p['jps'] for p in selected], 'cells_scanned'), 1)} & "
        f"{fnum(median([p['jps_cached'] for p in selected], 'cells_scanned'), 1)} & {fp(p_rt)} \\\\"
    )
body = r"""\begin{tabular}{@{}lrrrrrr@{}}
\toprule
Family & $n$ & JPS (ms) & JPS + cache (ms) & JPS cells & Cached cells & $p_{\mathrm{rt}}$ \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}"""
write(
    "jps_cache.tex",
    table(
        body,
        "Ablation of the online jump cache. Entries are medians over the TEST scenarios; "
        "$p_{\\mathrm{rt}}$ is a two-sided Wilcoxon signed-rank test on paired runtimes.",
        "tab:jps-cache",
        notes=(
            "The cache slightly reduces the number of scanned cells but makes the Python "
            "implementation slower at run time, so the default configuration keeps the cache off. "
            "Source: \\path{results/final/jps_vs_astar.csv} (rows with \\texttt{jps\\_cached})."
        ),
    ),
)

# ---------------------------------------------------------------------------
# JPS by optimal-path-length bucket
# ---------------------------------------------------------------------------
rows = []
for name, lo, hi in (("Short ($<200$)", 0.0, 200.0), ("Medium ($200$--$600$)", 200.0, 600.0), ("Long ($\\geq 600$)", 600.0, 1e18)):
    selected = [
        p for p in pairs.values()
        if lo <= float(p["astar"]["optimal_distance"]) < hi
    ]
    x_rt, y_rt = paired_values("astar", "jps", "runtime_ms")
    # Recompute the paired ratio only for this bucket.
    ex = statistics.median(
        float(p["astar"]["expanded"]) / float(p["jps"]["expanded"]) for p in selected
    )
    sp = statistics.median(
        float(p["astar"]["runtime_ms"]) / float(p["jps"]["runtime_ms"]) for p in selected
    )
    rows.append(
        f"{name} & {len(selected)} & "
        f"{fnum(statistics.median(float(p['astar']['expanded']) for p in selected), 1)} & "
        f"{fnum(statistics.median(float(p['jps']['expanded']) for p in selected), 1)} & "
        f"{ex:.2f} & "
        f"{fnum(statistics.median(float(p['astar']['runtime_ms']) for p in selected), 1)} & "
        f"{fnum(statistics.median(float(p['jps']['runtime_ms']) for p in selected), 1)} & {sp:.2f} \\\\"
    )
body = r"""\begin{tabular}{@{}lrrrrrrr@{}}
\toprule
Optimal length $L^*$ & $n$ & A$^*$ exp. & JPS exp. & Median ratio & A$^*$ ms & JPS ms & Median speedup \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}"""
write(
    "jps_buckets.tex",
    table(
        body,
        "JPS versus A$^*$ grouped by the optimal path cost $L^*$ on the TEST set.",
        "tab:jps-buckets",
        notes=(
            "Ratio columns are medians of per-scenario A$^*$/JPS ratios. The bucket sizes are "
            "5, 25, and 40 scenarios. Source: \\path{results/final/jps_vs_astar.csv}."
        ),
    ),
)

# ---------------------------------------------------------------------------
# Per-map JPS appendix table
# ---------------------------------------------------------------------------
rows = []
for mapname in [
    "8room_000.map", "16room_000.map", "32room_000.map", "64room_000.map",
    "maze512-1-0.map", "maze512-8-0.map", "maze512-32-0.map",
]:
    selected = [p for (m, _), p in pairs.items() if m == mapname]
    fam = selected[0]["astar"]["family"]
    ex = statistics.median(
        float(p["astar"]["expanded"]) / float(p["jps"]["expanded"]) for p in selected
    )
    sp = statistics.median(
        float(p["astar"]["runtime_ms"]) / float(p["jps"]["runtime_ms"]) for p in selected
    )
    rows.append(
        f"\\texttt{{{mapname[:-4].replace('_', '\\_')}}} & {fam} & "
        f"{fnum(statistics.median(float(p['astar']['expanded']) for p in selected), 1)} & "
        f"{fnum(statistics.median(float(p['jps']['expanded']) for p in selected), 1)} & "
        f"{ex:.2f} & "
        f"{fnum(statistics.median(float(p['astar']['runtime_ms']) for p in selected), 1)} & "
        f"{fnum(statistics.median(float(p['jps']['runtime_ms']) for p in selected), 1)} & {sp:.2f} \\\\"
    )
body = r"""\begin{tabular}{@{}llrrrrrr@{}}
\toprule
Map & Family & A$^*$ exp. & JPS exp. & Median ratio & A$^*$ ms & JPS ms & Median speedup \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}"""
write(
    "jps_per_map.tex",
    table(
        body,
        "Per-map JPS versus A$^*$ results (medians over the 10 scenarios of each map).",
        "tab:jps-map",
        notes=(
            "Ratios are medians of the per-scenario A$^*$/JPS ratios. All 70 scenarios have zero "
            "optimality gap for both A$^*$ and JPS. Source: \\path{results/final/jps_vs_astar.csv}."
        ),
    ),
)

# ---------------------------------------------------------------------------
# Density scaling appendix table
# ---------------------------------------------------------------------------
density = read("density_scaling.csv")
rows = []
for d in sorted(set(float(r["density_target"]) for r in density)):
    for algo, label in (("astar", r"A$^*$"), ("thetastar", r"Theta$^*$"), ("jps", "JPS")):
        sub = [r for r in density if abs(float(r["density_target"]) - d) < 1e-9 and r["algorithm"] == algo]
        ok = [r for r in sub if r["success"] == "1"]
        rows.append(
            f"{d:.2f} & {label} & {fnum(median(sub, 'runtime_ms'), 3)} & "
            f"{fnum(median(sub, 'expanded'), 1)} & {'ref' if algo == 'astar' else fgap(median(ok, 'gap'))} & "
            f"{fnum(median(ok, 'cost'), 3)} \\\\"
        )
    rows.append(r"\midrule")
rows = rows[:-1]
body = r"""\begin{tabular}{@{}llrrrr@{}}
\toprule
Density & Algorithm & Median runtime (ms) & Median expanded & Median gap & Median cost \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}"""
write(
    "density.tex",
    table(
        body,
        "Synthetic obstacle-density scaling on 64$\\times$64 grids, 30 replicates per density. "
        "All runs succeeded. Values are medians over the 30 maps at each density.",
        "tab:density",
        notes=(
            "A$^*$ is the reference, so its gap is not applicable. The median A$^*$ path cost "
            "drops from 41.435 at 30\\% density to 18.950 at 40\\%, which explains the apparent "
            "speed-up at the highest density (percolation reduces the connected component). "
            "Source: \\path{results/final/density_scaling.csv}."
        ),
    ),
)

# ---------------------------------------------------------------------------
# Peak memory
# ---------------------------------------------------------------------------
memory = read("memory_probe.csv")
rows = []
for algo, label in [
    ("astar", r"A$^*$"), ("thetastar", r"Theta$^*$"), ("jps", "JPS"),
    ("aco", "ACO naive"), ("aco-informed-dijkstra", r"ACO-Dijkstra ($\beta=8$)"),
    ("aco-informed-octile", r"ACO-Octile ($\beta=8$)"),
]:
    sub = [r for r in memory if r["algorithm"] == algo]
    rows.append(
        f"{label} & {fnum(median(sub, 'peak_rss_mb'), 1)} & {fnum(median(sub, 'added_peak_mb'), 1)} & "
        f"{fnum(median(sub, 'runtime_ms'), 1)} \\\\"
    )
body = r"""\begin{tabular}{@{}lrrr@{}}
\toprule
Algorithm & Peak RSS (MiB) & Added peak (MiB) & Median runtime (ms) \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}"""
write(
    "memory.tex",
    table(
        body,
        "Peak memory of each algorithm, measured in a fresh subprocess per run and medianed over "
        "the seven MovingAI maps (scenario index 0).",
        "tab:memory",
        notes=(
            "The baseline interpreter plus map is about 19.2 MiB. The informed Dijkstra variant adds "
            "about 2 MiB for the \\texttt{array('d')} cost-to-go table (512$\\times$512$\\times$8 bytes). "
            "Differences below 0.2 MiB are within measurement noise. Source: "
            "\\path{results/final/memory_probe.csv}."
        ),
    ),
)

# ---------------------------------------------------------------------------
# Statistical tests
# ---------------------------------------------------------------------------
main_pairs = {}
for algo in ("astar", "thetastar", "jps"):
    for r in main:
        if r["algorithm"] == algo:
            main_pairs.setdefault((r["map"], r["scenario_index"]), {})[algo] = r


def wilcoxon_main(a: str, b: str, key: str):
    selected = [p for p in main_pairs.values() if a in p and b in p]
    return wilcoxon_signed_rank(
        [float(p[a][key]) for p in selected],
        [float(p[b][key]) for p in selected],
    )


# McNemar exact for paired success indicators
def mcnemar(a_rows: list[dict], a_algo: str, b_rows: list[dict], b_algo: str):
    da = {
        (r["map"], r["scenario_index"], r["seed"]): r["success"] == "1"
        for r in a_rows if r["algorithm"] == a_algo
    }
    db = {
        (r["map"], r["scenario_index"], r["seed"]): r["success"] == "1"
        for r in b_rows if r["algorithm"] == b_algo
    }
    keys = sorted(set(da) & set(db))
    b = sum(da[k] and not db[k] for k in keys)
    c = sum((not da[k]) and db[k] for k in keys)
    n = b + c
    if n == 0:
        return 1.0, len(keys)
    p = 2 * sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / (2 ** n)
    return min(1.0, p), len(keys)


def mwu_gap(a_rows: list[dict], a_algo: str, b_rows: list[dict], b_algo: str):
    def gaps(rows, algo):
        return [
            float(r["gap"]) for r in rows
            if r["algorithm"] == algo and r["success"] == "1" and r["gap"] not in ("", "nan")
        ]

    return mann_whitney_u(gaps(a_rows, a_algo), gaps(b_rows, b_algo))


dij = read("aco_informed_dijkstra_beta8.csv")
dij25 = read("aco_informed_dijkstra_beta2.5.csv")
octile = read("aco_informed_octile_beta8.csv")

test_rows = []
for a, b, label, key in [
    ("astar", "jps", r"A$^*$ vs JPS", "runtime_ms"),
    ("astar", "jps", r"A$^*$ vs JPS", "expanded"),
    ("astar", "thetastar", r"A$^*$ vs Theta$^*$", "runtime_ms"),
    ("astar", "thetastar", r"A$^*$ vs Theta$^*$", "expanded"),
    ("astar", "thetastar", r"A$^*$ vs Theta$^*$", "cost"),
]:
    res = wilcoxon_main(a, b, key)
    test_rows.append(
        f"{label} & \\texttt{{{key.replace('_', '\\_')}}} & {res.n} & Wilcoxon & {fp(res.p_value)} \\\\"
    )
res = wilcoxon_signed_rank(
    [float(p["jps"]["runtime_ms"]) for p in pairs.values()],
    [float(p["jps_cached"]["runtime_ms"]) for p in pairs.values()],
)
test_rows.append(f"JPS vs JPS + cache & \\texttt{{runtime\\_ms}} & {res.n} & Wilcoxon & {fp(res.p_value)} \\\\")
p, n = mcnemar(main, "aco", dij, "aco-informed-dijkstra")
test_rows.append(f"ACO naive vs ACO-Dijkstra $\\beta=8$ & success & {n} & McNemar & {fp(p)} \\\\")
p, n = mcnemar(dij25, "aco-informed-dijkstra", dij, "aco-informed-dijkstra")
test_rows.append(f"ACO-Dijkstra $\\beta=2.5$ vs $\\beta=8$ & success & {n} & McNemar & {fp(p)} \\\\")
p, n = mcnemar(dij, "aco-informed-dijkstra", octile, "aco-informed-octile")
test_rows.append(f"ACO-Dijkstra $\\beta=8$ vs Octile $\\beta=8$ & success & {n} & McNemar & {fp(p)} \\\\")
res = mwu_gap(dij, "aco-informed-dijkstra", octile, "aco-informed-octile")
test_rows.append(f"ACO-Dijkstra $\\beta=8$ vs Octile $\\beta=8$ & gap$|$success & {res.n} & Mann--Whitney & {fp(res.p_value)} \\\\")
res = mwu_gap(dij25, "aco-informed-dijkstra", dij, "aco-informed-dijkstra")
test_rows.append(f"ACO-Dijkstra $\\beta=2.5$ vs $\\beta=8$ & gap$|$success & {res.n} & Mann--Whitney & {fp(res.p_value)} \\\\")

body = r"""\begin{tabular}{@{}llrll@{}}
\toprule
Comparison & Metric & $n$ & Test & $p$-value \\
\midrule
""" + "\n".join(test_rows) + r"""
\bottomrule
\end{tabular}"""
write(
    "tests.tex",
    table(
        body,
        "Two-sided statistical tests for the main comparisons. Wilcoxon tests are paired by "
        "scenario (or scenario and seed); McNemar tests compare paired success indicators; "
        "Mann--Whitney tests compare gap distributions conditional on success.",
        "tab:tests",
        notes=(
            "The gap tests condition on success and are reported as a secondary check; the main "
            "ACO comparison is the success-rate test. $p<10^{-300}$ means the normal-approximation "
            "or exact tail is below floating-point resolution. Sources: "
            "\\path{results/final/main.csv}, \\path{results/final/aco_informed_*.csv}, and "
            "\\path{results/final/jps_vs_astar.csv}."
        ),
    ),
)

print("Wrote:", ", ".join(sorted(p.name for p in TABLES.glob("*.tex"))))

from translate_tables import translate_all  # noqa: E402

translate_all()
