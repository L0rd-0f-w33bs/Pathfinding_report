#!/usr/bin/env python3
"""Dịch các nhãn bảng được sinh sang tiếng Việt.

`build_tables.py` sinh phần thân bảng bằng tiếng Anh; script này thay các
caption, header và note bằng tiếng Việt (giữ nguyên các thuật ngữ chuyên ngành
tiếng Anh). Chạy trực tiếp cũng được; `build_tables.py` gọi hàm translate_all()
sau khi sinh bảng.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "tables"

REPLACEMENTS = [
    ("overall & ", "tổng thể & "),
    # Generic labels ---------------------------------------------------------
    ("Source:", "Nguồn:"),
    ("Table~", "Bảng~"),
    ("Success (\\%)", "Thành công (\\%)"),
    (" & overall & ", " & tổng thể & "),
    (" & Algorithm & ", " & Thuật toán & "),
    ("Algorithm & ", "Thuật toán & "),
    ("Variant & ", "Biến thể & "),
    ("Family & ", "Map family & "),
    ("Sweep & Configuration & ", "Sweep & Cấu hình & "),
    (" & Family & ", " & Map family & "),
    ("Grid & Family & ", "Bản đồ & Map family & "),
    ("Map & Family & ", "Bản đồ & Map family & "),
    ("Comparison & ", "So sánh & "),
    ("Optimal length $L^*$", "Độ dài tối ưu $L^*$"),
    ("A$^*$ exp.", "A$^*$ expanded"),
    ("JPS exp.", "JPS expanded"),
    ("Density & ", "Density & "),
    ("Short ($<200$)", "Ngắn ($<200$)"),
    ("Medium ($200$--$600$)", "Trung bình ($200$--$600$)"),
    ("Long ($\\geq 600$)", "Dài ($\\geq 600$)"),
    (" vs ", " so với "),

    # main_family -----------------------------------------------------------
    (
        "Main benchmark on the 70 TEST scenarios. Runtime and expanded are medians over all runs; "
        "gap is the median over successful runs only. $N$ counts runs: deterministic algorithms contribute "
        "one run per scenario, ACO 30 seeds per scenario. ACO has no expanded-node metric.",
        "Benchmark chính trên 70 scenario TEST. Runtime và expanded là median trên toàn bộ run; "
        "gap là median trên các successful run. $N$ là số run: thuật toán deterministic đóng góp một "
        "run mỗi scenario, ACO có 30 seed mỗi scenario. ACO không có expanded-node metric.",
    ),
    (
        "A$^*$ and JPS have gap exactly 0 on every scenario (verified against the theoretical optimum); "
        "Theta$^*$ has a negative gap because any-angle paths can be shorter than grid paths. "
        "The ACO naive gap is based on only 30 successful runs (room); it has no successful maze run. "
        "Source: \\path{results/final/main.csv}.",
        "A$^*$ và JPS có gap đúng bằng 0 trên mọi scenario (đã kiểm chứng so với reference optimum); "
        "Theta$^*$ có gap âm vì any-angle path có thể ngắn hơn grid path. Gap của ACO naive chỉ dựa trên "
        "30 successful run (room); nó không có successful maze run nào. Nguồn: "
        "\\path{results/final/main.csv}.",
    ),

    # aco_family ------------------------------------------------------------
    (
        "ACO variants on the 70 TEST scenarios with 30 seeds per scenario. All variants use "
        "a 500 ms budget. Gap statistics are computed on successful runs only; the IQR is the "
        "interquartile range of the gap over those runs.",
        "Các ACO variant trên 70 scenario TEST với 30 seed mỗi scenario. Mọi variant dùng budget "
        "500 ms. Gap statistics chỉ tính trên successful run; IQR là interquartile range của gap "
        "trên các run đó.",
    ),
    (
        "ACO naive is the pure metaheuristic baseline; the Dijkstra and octile variants are the "
        "hybrid A$^*$--ACO extension. The Dijkstra potential is a per-scenario cost-to-go array; "
        "its construction is excluded from the ACO search timer and costs about 2 MiB "
        "(Table~\\ref{tab:memory}). Sources: \\path{results/final/main.csv} and "
        "\\path{results/final/aco_informed_*.csv}.",
        "ACO naive là pure metaheuristic baseline; các variant Dijkstra và octile là hybrid "
        "A$^*$--ACO extension. Dijkstra potential là cost-to-go array theo từng scenario; việc dựng "
        "nó bị loại khỏi ACO search timer và tốn khoảng 2 MiB (Bảng~\\ref{tab:memory}). Nguồn: "
        "\\path{results/final/main.csv} và \\path{results/final/aco_informed_*.csv}.",
    ),

    # aco_sweep -------------------------------------------------------------
    (
        "Hyperparameter sweeps on the TUNE split (12 room scenarios, 10 runs per configuration, "
        "300 ms budget). Unless varied in the named sweep, parameters are $\\alpha=1.0$, "
        "$\\beta=2.5$, $\\rho=0.1$, and $n_{\\mathrm{ants}}=30$.",
        "Các hyperparameter sweep trên TUNE split (12 scenario room, 10 run mỗi cấu hình, budget "
        "300 ms). Trừ khi được thay đổi trong sweep được đặt tên, tham số là $\\alpha=1.0$, "
        "$\\beta=2.5$, $\\rho=0.1$ và $n_{\\mathrm{ants}}=30$.",
    ),
    (
        "The sweep files are on TUNE, not TEST. $\\beta$ is the only parameter whose change "
        "produces a large success-rate change; $\\beta=8$ is selected for the primary informed "
        "configuration. Source: \\path{results/final/aco_sweep_*.csv}.",
        "Các file sweep chạy trên TUNE, không phải TEST. $\\beta$ là tham số duy nhất mà thay đổi "
        "của nó tạo ra thay đổi lớn về success rate; $\\beta=8$ được chọn cho cấu hình informed "
        "chính. Nguồn: \\path{results/final/aco_sweep_*.csv}.",
    ),

    # jps_family ------------------------------------------------------------
    (
        "JPS versus A$^*$ on the 70 TEST scenarios. Medians are shown for expanded nodes and runtime; "
        "the expansion ratio and speedup are medians of the per-scenario ratios (A$^*/$JPS). "
        "The last two columns report two-sided Wilcoxon signed-rank tests over paired scenarios.",
        "JPS so với A$^*$ trên 70 scenario TEST. Median được hiển thị cho expanded node và runtime; "
        "expansion ratio và speedup là median của per-scenario ratio (A$^*/$JPS). Hai cột cuối "
        "báo cáo two-sided Wilcoxon signed-rank test trên paired scenario.",
    ),
    (
        "All 70/70 pairs are valid and have the same path cost. Ratios are paired medians, so "
        "they need not equal the ratio of the two displayed medians. Source: "
        "\\path{results/final/jps_vs_astar.csv}.",
        "Toàn bộ 70/70 cặp đều hợp lệ và có cùng path cost. Ratio là paired median, nên chúng "
        "không nhất thiết bằng ratio của hai median được hiển thị. Nguồn: "
        "\\path{results/final/jps_vs_astar.csv}.",
    ),

    # jps_cache -------------------------------------------------------------
    (
        "Ablation of the online jump cache. Entries are medians over the TEST scenarios; "
        "$p_{\\mathrm{rt}}$ is a two-sided Wilcoxon signed-rank test on paired runtimes.",
        "Ablation của online jump cache. Các entry là median trên TEST scenario; "
        "$p_{\\mathrm{rt}}$ là two-sided Wilcoxon signed-rank test trên paired runtime.",
    ),
    (
        "The cache slightly reduces the number of scanned cells but makes the Python "
        "implementation slower at run time, so the default configuration keeps the cache off. "
        "Source: \\path{results/final/jps_vs_astar.csv} (rows with \\texttt{jps\\_cached}).",
        "Cache giảm nhẹ số scanned cell nhưng làm implementation Python chậm hơn khi chạy, nên "
        "cấu hình mặc định giữ cache tắt. Nguồn: \\path{results/final/jps_vs_astar.csv} "
        "(các dòng với \\texttt{jps\\_cached}).",
    ),

    # jps_buckets -----------------------------------------------------------
    (
        "JPS versus A$^*$ grouped by the optimal path cost $L^*$ on the TEST set.",
        "JPS so với A$^*$ nhóm theo optimal path cost $L^*$ trên TEST set.",
    ),
    (
        "Ratio columns are medians of per-scenario A$^*$/JPS ratios. The bucket sizes are "
        "5, 25, and 40 scenarios. Source: \\path{results/final/jps_vs_astar.csv}.",
        "Các cột ratio là median của per-scenario A$^*$/JPS ratio. Kích thước bucket là "
        "5, 25 và 40 scenario. Nguồn: \\path{results/final/jps_vs_astar.csv}.",
    ),

    # jps_per_map -----------------------------------------------------------
    (
        "Per-map JPS versus A$^*$ results (medians over the 10 scenarios of each map).",
        "Kết quả JPS so với A$^*$ theo từng bản đồ (median trên 10 scenario của mỗi bản đồ).",
    ),
    (
        "Ratios are medians of the per-scenario A$^*$/JPS ratios. All 70 scenarios have zero "
        "optimality gap for both A$^*$ and JPS. Source: \\path{results/final/jps_vs_astar.csv}.",
        "Ratio là median của per-scenario A$^*$/JPS ratio. Toàn bộ 70 scenario có optimality gap "
        "bằng 0 cho cả A$^*$ và JPS. Nguồn: \\path{results/final/jps_vs_astar.csv}.",
    ),

    # density ---------------------------------------------------------------
    (
        "Synthetic obstacle-density scaling on 64$\\times$64 grids, 30 replicates per density. "
        "All runs succeeded. Values are medians over the 30 maps at each density.",
        "Scaling tổng hợp theo obstacle density trên lưới 64$\\times$64, 30 replicate mỗi density. "
        "Mọi run đều thành công. Giá trị là median trên 30 bản đồ ở mỗi density.",
    ),
    (
        "Density & Algorithm & Median runtime (ms) & Median expanded & Median gap & Median cost \\\\",
        "Density & Thuật toán & Median runtime (ms) & Median expanded & Median gap & Median cost \\\\",
    ),
    (
        "A$^*$ is the reference, so its gap is not applicable. The median A$^*$ path cost "
        "drops from 41.435 at 30\\% density to 18.950 at 40\\%, which explains the apparent "
        "speed-up at the highest density (percolation reduces the connected component). "
        "Source: \\path{results/final/density_scaling.csv}.",
        "A$^*$ là reference nên gap của nó không áp dụng. Median A$^*$ path cost giảm từ 41.435 "
        "ở density 30\\% xuống 18.950 ở density 40\\%, điều này giải thích mức tăng tốc biểu kiến ở "
        "density cao nhất (percolation làm connected component co lại). Nguồn: "
        "\\path{results/final/density_scaling.csv}.",
    ),

    # memory ----------------------------------------------------------------
    (
        "Peak memory of each algorithm, measured in a fresh subprocess per run and medianed over "
        "the seven MovingAI maps (scenario index 0).",
        "Peak memory của từng thuật toán, đo trong một subprocess mới mỗi run và lấy median trên "
        "bảy bản đồ MovingAI (scenario index 0).",
    ),
    (
        "The baseline interpreter plus map is about 19.2 MiB. The informed Dijkstra variant adds "
        "about 2 MiB for the \\texttt{array('d')} cost-to-go table (512$\\times$512$\\times$8 bytes). "
        "Differences below 0.2 MiB are within measurement noise. Source: "
        "\\path{results/final/memory_probe.csv}.",
        "Baseline interpreter cộng với map khoảng 19.2 MiB. Informed Dijkstra variant thêm khoảng "
        "2 MiB cho bảng cost-to-go \\texttt{array('d')} (512$\\times$512$\\times$8 byte). Khác biệt "
        "dưới 0.2 MiB nằm trong measurement noise. Nguồn: "
        "\\path{results/final/memory_probe.csv}.",
    ),

    # tests -----------------------------------------------------------------
    (
        "Two-sided statistical tests for the main comparisons. Wilcoxon tests are paired by "
        "scenario (or scenario and seed); McNemar tests compare paired success indicators; "
        "Mann--Whitney tests compare gap distributions conditional on success.",
        "Các kiểm định thống kê two-sided cho các so sánh chính. Wilcoxon test được paired theo "
        "scenario; McNemar test so sánh paired success indicator theo cặp (scenario, seed); "
        "Mann--Whitney test so sánh phân phối gap conditional on success.",
    ),
    (
        "The gap tests condition on success and are reported as a secondary check; the main "
        "ACO comparison is the success-rate test. $p<10^{-300}$ means the normal-approximation "
        "or exact tail is below floating-point resolution. Sources: "
        "\\path{results/final/main.csv}, \\path{results/final/aco_informed_*.csv}, and "
        "\\path{results/final/jps_vs_astar.csv}.",
        "Các gap test condition on success và được báo cáo như kiểm tra thứ cấp; so sánh ACO "
        "chính là success-rate test. $p<10^{-300}$ có nghĩa normal approximation hoặc exact tail "
        "nằm dưới giới hạn floating-point. Nguồn: \\path{results/final/main.csv}, "
        "\\path{results/final/aco_informed_*.csv} và \\path{results/final/jps_vs_astar.csv}.",
    ),
]


FILE_REPLACEMENTS = {
    "jps_family.tex": [
        (
            "Map family & $n$ & A$^*$ expanded & JPS expanded & Median ratio & "
            "A$^*$ ms & JPS ms & Median speedup",
            "Family & $n$ & A$^*$ exp. & JPS exp. & Ratio & A$^*$ ms & JPS ms & Speedup",
        ),
    ],
    "jps_per_map.tex": [
        (
            "Bản đồ & Map family & A$^*$ expanded & JPS expanded & Median ratio & "
            "A$^*$ ms & JPS ms & Median speedup",
            "Bản đồ & Family & A$^*$ exp. & JPS exp. & Ratio & A$^*$ ms & JPS ms & Speedup",
        ),
    ],
    "jps_buckets.tex": [
        (
            "Độ dài tối ưu $L^*$ & $n$ & A$^*$ expanded & JPS expanded & Median ratio & "
            "A$^*$ ms & JPS ms & Median speedup",
            "Độ dài $L^*$ & $n$ & A$^*$ exp. & JPS exp. & Ratio & A$^*$ ms & JPS ms & Speedup",
        ),
    ],
}


def translate_all() -> None:
    for path in sorted(TABLES.glob("*.tex")):
        text = path.read_text(encoding="utf-8")
        for old, new in reversed(REPLACEMENTS):
            text = text.replace(old, new)
        for old, new in FILE_REPLACEMENTS.get(path.name, []):
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    translate_all()
    print(f"Translated tables in {TABLES}")
