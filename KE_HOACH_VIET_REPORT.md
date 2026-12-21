# Kế hoạch viết báo cáo — Grid Pathfinding: A\*, Theta\*, JPS, ACO

> **Môn:** Giải thuật Nâng cao (CO5115) — Chủ đề 4: *Metaheuristics vs Heuristic Search*  
> **Ngày lập:** 2026-12-21  
> **Thư mục báo cáo:** `Pathfinding_report/`  
> **Nguồn chính:** `Pathfinding/README.md` (721 dòng), `Pathfinding/docs/*.md`, `Pathfinding/results/final/*.csv`  
> **Hình đã copy:** 8 file SVG trong `Pathfinding_report/figures/` (kèm `index.html` để mở xem nhanh)

---

## 1. Mục tiêu và sản phẩm

1. Viết **báo cáo PDF bằng tiếng Việt** (giữ tên thuật toán/thuật ngữ tiếng Anh khi cần), độ dài gợi ý 25–35 trang, bám sát rubric của đề.
2. Dùng đúng **8 hình benchmark đã vẽ**, không vẽ thêm hình thay thế nếu chưa cần; mọi hình phải được nhắc tới và phân tích trong thân bài.
3. Mọi bảng số liệu trong báo cáo phải lấy từ **`Pathfinding/results/final/*.csv`** hoặc tái lập được bằng lệnh trong mục 10.
4. Sản phẩm ngoài báo cáo (không viết trong tài liệu này): mã nguồn + README, video thuyết trình 20–25 phút (mỗi thành viên tối thiểu 4 phút).
5. **Không chép nguyên README vào báo cáo.** README là đặc tả/kế hoạch kỹ thuật; báo cáo phải là tài liệu phân tích: đặt vấn đề → lý thuyết → cách làm → kết quả → bàn luận.

Định dạng đề xuất: **LaTeX (XeLaTeX, hỗ trợ tiếng Việt) → PDF**, thuận tiện cho công thức, bảng, số hình và trích dẫn. Nếu nhóm muốn nhanh hơn có thể dùng Markdown → Pandoc/Word, nhưng cần chốt trước khi viết để tránh làm lại.

---

## 2. Chốt nguồn dữ liệu trước khi viết (bắt buộc)

### 2.1. File dữ liệu chuẩn

| File trong `results/final/` | Số dòng dữ liệu | Dùng cho |
|---|---:|---|
| `main.csv` | 2,310 | Bảng benchmark chính (A\*, Theta\*, JPS, ACO naive); nguồn của Hình 5.1 |
| `aco_informed_dijkstra_beta8.csv` | 2,100 | Kết quả ACO chính (biến thể informed, Dijkstra potential) |
| `aco_informed_octile_beta8.csv` | 2,100 | Ablation potential: octile vs Dijkstra |
| `aco_informed_dijkstra_beta2.5.csv` | 2,100 | So sánh mặc định β = 2.5 với β = 8 |
| `aco_sweep_alpha.csv`, `aco_sweep_beta.csv`, `aco_sweep_rho.csv`, `aco_sweep_n_ants.csv` | 3 / 4 / 3 / 3 | Sweep tham số trên TUNE; nguồn Hình 5.3 |
| `aco_curves_16room_000_0.csv` | 344 | Đường hội tụ ACO; nguồn Hình 5.4 |
| `jps_vs_astar.csv` | 210 | A\*, JPS, JPS có cache theo từng scenario; nguồn Hình 5.5 và ablation jump cache |
| `density_scaling.csv` | 450 | Scaling theo mật độ vật cản; nguồn Hình 5.6 |
| `memory_probe.csv` | 42 | Peak RSS theo thuật toán; nguồn Hình 5.7 |

### 2.2. Quy tắc bất di bất dịch

1. **Một nguồn số liệu:** mọi bảng/hình lấy từ `results/final/`; nếu phải dùng nguồn khác thì ghi rõ trong caption.
2. **Không trộn các lần chạy khác nhau.** `main.csv` và `jps_vs_astar.csv` là hai lần đo riêng (cùng máy, khác thời điểm/commit): số `runtime` có thể lệch vài phần trăm dù `expanded` trùng. Chỉ so sánh **trong cùng một bảng/hình**; không lấy runtime của bảng này trừ bảng kia.
3. **Không dùng số cũ trong `docs/jps_analysis.md`** (tài liệu đó còn ghi môi trường Windows 11/Python 3.13.13 từ nhánh cũ). Nếu muốn dẫn số theo map, tính lại từ `jps_vs_astar.csv` và ghi nguồn.
4. **TUNE ≠ TEST.** Các sweep α, β, ρ, `n_ants` chạy trên TUNE (12 scenario: 3 scenario × 4 map room, budget 300 ms); kết quả báo cáo chính chạy trên TEST (70 scenario, budget 500 ms). Không dùng TUNE để tuyên bố thắng thua cuối cùng.
5. **ACO naive ≠ ACO informed.** Naive là baseline metaheuristic thuần; informed là **phần mở rộng hybrid A\*–ACO**, dùng potential từ Dijkstra/octile. Phải gọi đúng tên, không trình bày informed như "ACO thuần".
6. **Không "best of seeds":** ACO báo med + IQR trên 30 seed; số liệu naive chỉ tính gap trên các run thành công và phải ghi rõ cỡ mẫu.
7. **Không sửa dữ liệu giữa chừng:** nếu phát hiện lỗi và chạy lại, phải cập nhật lại **tất cả** bảng/hình liên quan và xóa số cũ khỏi bản thảo.

### 2.3. Điểm cần kiểm tra provenance ngay khi bắt đầu

- `results/env.json` (main benchmark) ghi Python 3.14.4, WSL2/Linux, AMD Ryzen 7 8745H, 11.7 GB RAM, commit `4ed10fc`; `results/jps/env.json` cùng máy nhưng commit `d879db3`.
- CSV `results/final/*.csv` được đưa vào commit `60c685e` (2026-12-21), sau các commit sửa thuật toán. Khi viết, ghi môi trường theo `env.json` và nói rõ các bảng là các lần đo độc lập.
- **Việc nên làm đầu tiên:** tạo `Pathfinding_report/data/` và copy các CSV ở bảng 2.1 vào đó (kèm một `README.md` ghi nguồn + commit + lệnh sinh). Việc này giúp báo cáo tự chứa dữ liệu và dễ đối chiếu khi review.
- Nếu còn đủ thời gian: chạy lại toàn bộ benchmark trên **một commit, một môi trường** rồi sinh lại CSV + hình. Đây là cách sạch nhất để loại bỏ khác biệt runtime giữa các lần đo; nếu không, dùng quy tắc 2.2 mục 2.

---

## 3. Cấu trúc báo cáo đề xuất

### Phần đầu

- **Trang bìa:** tên môn, mã môn, nhóm, thành viên + MSSV, giảng viên, ngày nộp.
- **Tóm tắt (abstract, ~250–300 từ):** bài toán, 4 thuật toán, dữ liệu, kết quả chính (A\*/JPS tối ưu 70/70; JPS giảm mạnh expanded; Theta\* cho gap âm nhưng chậm hơn; ACO naive thất bại, informed Dijkstra β=8 gần tối ưu), kết luận No Free Lunch.
- **Mục lục**, danh mục hình, danh mục bảng, **bảng chữ viết tắt** (ACO, JPS, LOS, TUNE/TEST, IQR, RSS…).
- **Bảng đóng góp:** mỗi thành viên làm phần nào (code/báo cáo/video).

### Chương 1 — Mở đầu (khoảng 3–4 trang)

1. Bối cảnh và lý do chọn Chủ đề 4 (so sánh metaheuristic và heuristic search).
2. **Phát biểu bài toán hình thức:** lưới `W × H`, ô tự do/vật cản, start/goal; 8 hướng, chi phí 1 và √2; **cấm cắt góc**; mục tiêu tối thiểu hóa tổng chi phí; Theta\* là không gian any-angle nên waypoint không cần kề 8 hướng.
3. Làm rõ **vì sao cấm cắt góc**: `.scen` sinh đúng theo mô hình này; nới lỏng sẽ làm sai benchmark (dẫn chứng -738.09 trên maze512-1-0, -55.65 trên 8room_000 trong README §3.4).
4. Phạm vi, đóng góp chính (A\*, Theta\*, JPS, ACO naive, informed ACO; 7 map/70 scenario; 145 test; 8 hình), và cấu trúc báo cáo.
5. Có thể chèn một hình minh họa mô hình chi phí/cấm cắt góc nếu tự vẽ; **không thay thế 8 hình benchmark**.

### Chương 2 — Cơ sở lý thuyết và phân tích thuật toán (khoảng 7–9 trang) — trọng số rubric 20%

Đây là chương phải chứng minh phần lý thuyết, không chỉ mô tả code.

1. **A\*:** công thức `f = g + h`; chứng minh octile admissible và consistent dưới mô hình 8 hướng không cắt góc; hệ quả mỗi node mở rộng tối đa một lần và A\* tối ưu; tie-break theo `h`; độ phức tạp `O(|E| log |V|)` thời gian, `O(|V|)` bộ nhớ; so sánh với Dijkstra.
2. **Theta\*:** any-angle, heuristic Euclidean (admissible nhưng yếu hơn octile trên lưới); quy tắc **supercover LOS** 4 điều kiện; PATH 1/PATH 2; lý do không tối ưu toàn cục; **phản ví dụ 3×3** (Hình 2.1) và cách đọc kết quả: supercover cho chi phí 2.0, Bresenham cho √2 nhưng cắt góc nên không hợp lệ theo mô hình; chi phí gọi LOS ảnh hưởng runtime; không có `heuristic=` override.
3. **JPS:** tính đối xứng đường đi; neighbor pruning; natural/forced neighbor; định lý/proof sketch bảo toàn tối ưu khi cấm cắt góc; jump point; `_jump` lặp; các điều kiện làm mất tối ưu (forced diagonal, chi phí không đồng nhất, heuristic không admissible); độ phức tạp `O(|V_J| log |V_J| + C_scan)` và bộ nhớ `O(|V_J|)`; worst case.
4. **ACO:** xác suất chọn theo `τ^α · η^β`; cấm lặp, xử lý ngõ cụt; cập nhật pheromone; tham số mặc định; **chi phí mỗi vòng `O(n_ants · L)`**; ý nghĩa **hội tụ** (best-so-far theo iteration, median ± IQR qua 30 seed — không phải chứng minh tối ưu); **No Free Lunch**; phân tích lỗi scale của `η = 1/(1+d)`; công thức excess-cost `η = 1/(1 + c(i,j) + h(j) − h(i))` của informed ACO; chi phí tiền xử lý Dijkstra và bộ nhớ potential.
5. **Ghi chú phạm vi:** SPSO/3D UAV chỉ là hướng mở rộng, **chưa làm**, không được viết như đã triển khai.

### Chương 3 — Phương pháp và cài đặt (khoảng 4–5 trang)

1. Kiến trúc repo: `grid`, `scenario`, `movement`, `heuristics`, `los`, `metrics`, `benchmark`, `cli`, `algorithms/*`, `scripts/*`, `tests/*`.
2. Hợp đồng chung: `solve(grid, start, goal) → SearchResult`; `success=False` thay vì ném exception; kiểm tra tính hợp lệ của path; `expanded` (pop) tách khỏi `evaluations` (lời giải hoàn chỉnh); `runtime_ms` chỉ đo vòng tìm kiếm.
3. Quyết định cài đặt đáng bàn: heap + lazy deletion; `closed`/`g_score`; `_jump` lặp tránh đệ quy; sparse pheromone + lazy evaporation; xử lý seed/budget; cache cost-to-go; validate path độc lập.
4. Kiểm thử: 145 test, 70/70 khớp `optimal_distance` cho A\* và JPS, test LOS/corner cases, CI Python 3.10/3.12.
5. Bảng module → trách nhiệm → test tương ứng (nếu không quá dài, đưa chi tiết vào phụ lục).

### Chương 4 — Giao thức thực nghiệm (khoảng 4–5 trang)

1. **Bộ dữ liệu:** bảng 7 map (room ×4, maze ×3), 512×512, 10 scenario/map, tổng 70; hai họ room/maze; cách lấy mẫu scenario có seed; cảnh báo `bucket` không phải khóa duy nhất.
2. **Cấu hình chạy:** A\*/Theta\*/JPS deterministic (1 lần/scenario); ACO 30 seed (0..29), budget 500 ms; tham số `n_ants=30, α=1.0, β=2.5, ρ=0.1, q=100, max_iterations=200`; cấu hình informed (β=8) và các biến thể ablation.
3. **Metric:** cost, optimality gap so với **A\*** (không phải `.scen`), runtime, expanded, evaluations, success rate, peak memory; nêu rõ ACO không có expanded (`n/a`).
4. **Thống kê:** median + IQR; Wilcoxon signed-rank / Mann–Whitney U; không "best of"; cách xử lý run thất bại/timeout trong success rate và gap.
5. **Tính công bằng và hiệu lực:** cùng map/start/goal/movement model; không đổi data giữa tuning và report; runtime phụ thuộc Python nên nhấn mạnh các metric độc lập ngôn ngữ; nêu giới hạn một máy.
6. **Môi trường:** bảng CPU/RAM/OS/Python/wall-clock/peak RSS từ `results/env.json` (và `results/jps/env.json` nếu dùng bảng JPS riêng).

### Chương 5 — Kết quả thực nghiệm (khoảng 8–10 trang) — trọng số rubric 25%

Mỗi mục nên theo khung: **câu hỏi → hình/bảng → quan sát → diễn giải → cảnh báo/giới hạn**.

1. **5.1 Benchmark chính (Hình 5.1, Bảng 5.1).** A\*, Theta\*, JPS theo họ room/maze: success, median runtime, median gap, median expanded. Kết luận: A\* và JPS gap 0 (70/70), JPS giảm hàng chục đến hàng trăm lần expanded và nhanh hơn rõ rệt; Theta\* có **gap âm** vì any-angle ngắn hơn lưới nhưng **chậm hơn** do LOS và không tối ưu; ACO naive chỉ 30/2100 run thành công (1.4%).
   - *Lưu ý caption:* Hình 5.1 **không gồm ACO**; bảng main có ACO naive.
2. **5.2 ACO — naive, informed, tuning, hội tụ (Hình 5.2, 5.3, 5.4; Bảng 5.2, 5.3).** Success/gap của 4 biến thể; vì sao naive thất bại (η phụ thuộc scale, trước khi có lời giải hành vi gần random walk); vì sao informed Dijkstra β=8 là kết quả ACO chính (room 100%, maze 96.7%, gap median 0.0022/0.0045; chỉ fail maze512-1-0 scenario 9); informed octile kém (room 31.9%, maze 3.3%); sweep β quan trọng nhất; hội tụ trên 16room_000 scenario 0 (naive 0/10, informed 10/10).
   - Ghi rõ **runtime ACO không tính thời gian dựng potential Dijkstra** (potential được cache theo scenario, dựng ngoài `Timer`); chi phí bộ nhớ ~2 MiB (Hình 5.7).
   - Nêu rõ informed là phần mở rộng hybrid, không phải ACO thuần.
3. **5.3 JPS vs A\* theo độ dài đường (Hình 5.5; Bảng 5.4).** Scaling log-log runtime/expanded theo `optimal_distance`; so sánh theo họ; chỉ ra worst case maze512-1-0 và map 8room; ablation `use_jump_cache` từ cột `jps_cached` trong `jps_vs_astar.csv` (cache giảm nhẹ cells_scanned nhưng chậm hơn trong Python — báo cáo đúng số, không viết theo kỳ vọng).
   - Đây là bảng/hình dùng `jps_vs_astar.csv`, không trộn với Bảng 5.1.
4. **5.4 Scaling theo mật độ vật cản (Hình 5.6).** 64×64, density 5–40%, 30 replicate; xu hướng tăng từ 5% → 30%; **40% giảm bất thường do percolation** làm thành phần liên thông nhỏ lại, không phải thuật toán nhanh hơn; cảnh báo slope log-log bị méo nếu chỉ dùng density mà không kiểm soát độ dài đường.
5. **5.5 Peak memory (Hình 5.7).** Baseline ~19 MiB; deterministic gần như không tăng; informed Dijkstra +~2 MiB đúng bằng mảng cost-to-go 512² × 8 byte; nhiễu đo 0.0–0.2 MiB.
6. **5.6 Tổng hợp ablation (Bảng 5.5).** β sweep; Dijkstra vs octile potential; supercover vs Bresenham LOS; jump cache; heuristic; corner-cutting (chỉ ablation, không dùng cho kết quả chính). Mỗi ablation phải nói rõ thay đổi gì, cố định gì, kết quả và kết luận thiết kế.
7. **5.7 Kiểm định thống kê (Bảng 5.6).** Wilcoxon signed-rank/Mann–Whitney cho các cặp chính (A\* vs JPS, naive vs informed, octile vs Dijkstra...), kèm median ± IQR, cỡ mẫu, p-value; tránh khẳng định "A thắng B" nếu thiếu test.

### Chương 6 — Thảo luận (khoảng 3–4 trang)

- Trả lời câu hỏi nghiên cứu: heuristic search vs metaheuristic trên benchmark này.
- **No Free Lunch:** kết luận theo họ bản đồ (room vs maze, rộng vs hẹp), không tổng quát hóa.
- Trade-off: optimality (A\*/JPS) vs any-angle (Theta\*) vs xấp xỉ (ACO); runtime vs memory; informed ACO đổi preprocessing/bộ nhớ lấy chất lượng; JPS lợi thế phụ thuộc hình học.
- **Giới hạn và threat to validity:** 10 scenario/map; một máy, Python; ACO budget 500 ms và không có expanded; các lần đo khác nhau; LOS bảo thủ; chưa có 3D SPSO; độ phủ tham số; runtime phụ thuộc cài đặt; informed ACO dùng thông tin cost-to-go chính xác nên so sánh với ACO thuần cần thận trọng.
- Những gì sẽ thay đổi kết luận nếu mở rộng (map lớn hơn, weighted grid, nhiều seed/budget hơn, C++).

### Chương 7 — Kết luận và hướng phát triển (khoảng 1–2 trang)

- Tóm tắt 4–5 kết luận có số liệu.
- Hướng phát triển: thêm metaheuristic (GA/PSO), ACO song song, weighted/terrain grid, 3D UAV + SPSO (bonus), exact any-angle/visibility graph, tối ưu cài đặt ở ngôn ngữ biên dịch.
- **Không** tuyên bố đã làm phần chưa làm.

### Tài liệu tham khảo và phụ lục

- Tham khảo tối thiểu 7 nguồn trong README: Theta\* (Nash et al. 2010), JPS (Harabor & Grastien 2011), A\* (Hart et al. 1968), ACO (Stützle & Dorigo 2002), SPSO (Phung & Ha 2021), MovingAI, SPSO reference code.
- **Phụ lục A:** lệnh tái lập + môi trường.
- **Phụ lục B:** bảng chi tiết theo map/scenario; bảng test 145 case.
- **Phụ lục C:** bảng đối chiếu yêu cầu đề → mục báo cáo (có thể lấy từ mục 6 dưới đây).
- **Phụ lục D (nếu môn yêu cầu):** phân công, tỷ lệ đóng góp, tuyên bố sử dụng công cụ/AI.

---

## 4. Kế hoạch dùng 8 hình

Thứ tự đánh số gợi ý: Hình 2.1 cho phản ví dụ, còn lại Hình 5.1–5.7.

| STT | Tệp trong `figures/` | Vị trí | Ý chính phải phân tích | Nguồn dữ liệu |
|---:|---|---|---|---|
| 1 | `theta_counterexample.svg` | **Hình 2.1**, §2.2 | Theta\* supercover LOS bảo thủ: đường hợp lệ chi phí 2.0; đoạn chéo √2 cắt góc vật cản (0,0) nên bị loại; không phải bug | `docs/theta_star_analysis.md`; code minh họa |
| 2 | `main_runtime_expanded.svg` | **Hình 5.1**, §5.1 | Runtime và expanded trung vị (log scale) theo room/maze cho A\*, Theta\*, JPS; **không gồm ACO** | `results/final/main.csv` |
| 3 | `aco_quality.svg` | **Hình 5.2**, §5.2 | Success rate và median gap của ACO naive, Dijkstra β=2.5/β=8, octile β=8; gap naive chỉ trên run thành công | `main.csv` + 3 CSV informed |
| 4 | `aco_beta_sweep.svg` | **Hình 5.3**, §5.2 | Sweep β trên TUNE (Dijkstra potential): β tăng → success tăng, gap giảm; β=8 được chọn | `aco_sweep_beta.csv` |
| 5 | `aco_convergence.svg` | **Hình 5.4**, §5.2 | Best-so-far median + IQR trên 16room_000 scenario 0 (10 seed); naive 0/10; đường tham chiếu A\* optimal; ý nghĩa hội tụ | `aco_curves_16room_000_0.csv` |
| 6 | `jps_scaling.svg` | **Hình 5.5**, §5.3 | Quan hệ log-log giữa `optimal_distance` và runtime/expanded của A\* vs JPS trên 70 scenario | `jps_vs_astar.csv` |
| 7 | `density_scaling.svg` | **Hình 5.6**, §5.4 | A\*/Theta\*/JPS theo obstacle density (64×64, 30 replicate); chú ý điểm 40% percolation | `density_scaling.csv` |
| 8 | `peak_memory.svg` | **Hình 5.7**, §5.5 | Peak RSS và added peak so với baseline; informed Dijkstra tốn thêm ~2 MiB | `memory_probe.csv` |

**Ghi chú tạo caption:**

- Caption phải nêu **metric + đơn vị + phạm vi + nguồn**. Ví dụ:
  - *Hình 5.1. Thời gian tìm kiếm trung vị và số node mở rộng trung vị của A\*, Theta\*, JPS theo hai họ bản đồ (thang log; không gồm ACO). Nguồn: `results/final/main.csv`.*
  - *Hình 5.4. Hội tụ ACO informed Dijkstra trên `16room_000` scenario 0 (10 seed): best-so-far trung vị và IQR; naive ACO 0/10 run thành công. Nguồn: `results/final/aco_curves_16room_000_0.csv`.*
  - *Hình 5.6. Runtime và số node mở rộng trung vị theo mật độ vật cản (lưới 64×64, 30 replicate). Nguồn: `results/final/density_scaling.csv`.*
- Trong LaTeX: chuyển SVG → PDF vector (Inkscape/rsvg-convert) hoặc dùng gói `svg`; **không chụp màn hình** làm mất nét. Giữ nguyên SVG gốc.
- Các figure hiện có nhãn tiếng Anh; có thể giữ nguyên và dịch caption. Nếu muốn nhãn tiếng Việt thì phải sửa `make_figures.py` và sinh lại, không sửa tay file SVG.
- `figures/index.html` chỉ để xem nhanh gallery, không nộp thay hình.

---

## 5. Kế hoạch bảng và số liệu

| Bảng | Nội dung | Nguồn |
|---|---|---|
| 1.1 | 7 map: tên, family, blocked cells, `T`, số scenario | README §4.1–4.2 |
| 2.1 | Tham số mặc định của 4 thuật toán + điều kiện dừng | README §7, `aco.py` |
| 4.1 | Môi trường đo (CPU, RAM, OS, Python, commit, timestamp) | `results/env.json`, `results/jps/env.json` |
| 5.1 | Main benchmark theo family: N, success, median time, median gap, median expanded | `main.csv` |
| 5.2 | ACO variants: naive, Dijkstra β=2.5/β=8, octile β=8 | 4 CSV tương ứng |
| 5.3 | Sweep α/β/ρ/`n_ants` trên TUNE | `aco_sweep_*.csv` |
| 5.4 | JPS vs A\* theo map: expanded, runtime, speedup, jump cache, p-value | `jps_vs_astar.csv` |
| 5.5 | Tổng hợp ablation | các CSV trên |
| 5.6 | Kiểm định thống kê (Wilcoxon/Mann–Whitney) | tính lại từ CSV bằng `tests/test_stats.py` |
| 5.7 | Density scaling (medians) | `density_scaling.csv` |
| 5.8 | Peak memory | `memory_probe.csv` |
| B.1 | Kết quả chi tiết từng scenario (nếu cần) | `main.csv` / `jps_vs_astar.csv` |
| B.2 | Danh sách test/coverage | `tests/` |

**Cách làm bảng an toàn:** nên viết một script nhỏ (ví dụ `scripts/make_report_tables.py` trong repo Pathfinding, hoặc script trong thư mục report) đọc `results/final/*.csv` và xuất Markdown/LaTeX; sau đó dán vào báo cáo. Không gõ tay số từ CSV. Mọi bảng phải nêu rõ run/budget/seed trong caption hoặc ghi chú.

**Không được làm:** dùng "best run" của ACO; lấy gap theo `.scen` thay cho A\*; báo `expanded` của ACO; so sánh Theta\* như thuật toán tối ưu; bỏ qua các run fail/timeout khi tính success rate.

---

## 6. Đối chiếu yêu cầu đề bài / rubric

| Yêu cầu | Vị trí trong báo cáo |
|---|---|
| Phát biểu bài toán + độ khó | §1.2, §1.3 |
| Correctness: complete/optimal/bounded | §2.1–2.4; §5.1 |
| Complexity: thời gian, bộ nhớ, cấu trúc dữ liệu | §2.1–2.4; bảng 2.1 |
| Empirical verification (log-log) | §5.3, §5.4, Hình 5.5–5.6 |
| Ablation | §5.2, §5.5, §5.6 |
| Optimality gap | §5.1, §5.2, §5.7 |
| A\*, Theta\*, ít nhất một metaheuristic; ≥2 map families | §1.2, §4.1, §5.1–5.2 |
| ACO ≥30 run/scenario | §4.2, §5.2 |
| Metric: path length, gap vs A\*, runtime, expanded/evaluations | §4.3, §5.1–5.3 |
| Admissibility/consistency + mỗi node mở rộng ≤1 lần | §2.1 |
| Phản ví dụ Theta\* không tối ưu | §2.2, Hình 2.1 |
| Phức tạp mỗi vòng của metaheuristic | §2.4 |
| Ý nghĩa hội tụ ACO | §2.4, §5.2, Hình 5.4 |
| No Free Lunch | §2.4, §6 |
| So sánh phản biện A\*, Theta\*, JPS | §5.1, §5.3, §6 |
| Reproducibility | §3.4, §4.6, Phụ lục A |
| Đóng góp / video | Phần đầu; kế hoạch ngoài báo cáo |

Ghi chú rubric: *Overview 10% · Algorithm analysis 20% · Method/implementation 10% · Experiments 25% · Code/reproducibility 10% · Video 25% · Extension +1*. Chương 2 và 5 là hai chương được đầu tư nhất.

---

## 7. Thứ tự viết và mốc thời gian

| Bước | Việc | Thời lượng gợi ý | Đầu ra |
|---|---|---:|---|
| P0 | Chốt format/ngôn ngữ; copy CSV vào `data/`; ghi provenance; đối chiếu README vs CSV; chốt "không trộn run" | 0.5 ngày | `data/`, bảng số liệu thô |
| P1 | Viết Chương 1 + 2; vẽ/kiểm Hình 2.1 | 1 ngày | bản nháp Ch1–2 |
| P2 | Viết Chương 3 + 4 | 0.5–1 ngày | bản nháp Ch3–4 |
| P3 | Tính bảng, viết Chương 5, gắn 7 hình còn lại, kiểm định thống kê | 1–1.5 ngày | bản nháp Ch5 + bảng |
| P4 | Chương 6 + 7 + abstract + references | 0.5 ngày | bản nháp đầy đủ |
| P5 | Rà soát số liệu chéo, thống nhất thuật ngữ, format, build PDF, phản biện nội bộ | 0.5–1 ngày | PDF gần cuối |
| P6 | Chốt PDF, đối chiếu checklist, nộp | 0.5 ngày | bản nộp |
| Video | Kịch bản + quay sau khi số liệu đã chốt; 20–25 phút, mỗi thành viên ≥4 phút | riêng | video + slide |

Gợi ý phân công (theo đúng thế mạnh trong README §12, có thể điều chỉnh):

| Thành viên | Phần phụ trách chính | Reviewer |
|---|---|---|
| A (Infra + A\* + JPS) | §2.1, §2.3, §3.1, §5.3 | B/D |
| B (Theta\* + LOS) | §2.2, §3.2, Hình 2.1, §5.4 | A/C |
| C (ACO + tuning + stats) | §2.4, §5.2, §5.7 | D/A |
| D (Benchmark + plots + report) | §4, §5.1, §5.5, §5.6, figures/captions, build PDF | A/B/C |

- Chương 1, 6, 7: cả nhóm cùng chốt; một người viết chính.
- Mỗi mục có **1 người viết chính + 1 người phản biện**; commit từ tài khoản cá nhân để có lịch sử đóng góp.
- Nên review chéo trước khi build PDF cuối: người đọc phải tự kiểm được ít nhất 2 con số trong bảng từ CSV.

---

## 8. Rủi ro và cách xử lý

| Rủi ro | Biểu hiện | Cách xử lý |
|---|---|---|
| Trộn số giữa các lần chạy | Runtime A\* bảng này khác hình kia | ghi nguồn từng bảng; chỉ so sánh trong cùng run; cân nhắc chạy lại thống nhất |
| Dùng số cũ trong docs | `jps_analysis.md` khác `jps_vs_astar.csv` | coi `results/final` là chuẩn; không trích số cũ |
| Hiểu sai ACO | "ACO đạt 100%" | nói rõ đó là informed Dijkstra β=8 (hybrid), naive chỉ 1.4% thành công |
| Hiểu sai Theta\* | "Theta\* optimal" hoặc "gap âm là bug" | giải thích any-angle vs grid; supercover bảo thủ; dẫn Hình 2.1 |
| Density 40% gây ngộ nhận | "tăng density thì nhanh hơn" | nêu percolation; phân tích kèm path length |
| JPS cache | kỳ vọng cache nhanh hơn | báo cáo đúng số: cache giảm nhẹ cells_scanned nhưng chậm hơn trong Python |
| Hội tụ ACO | coi best-so-far là bằng chứng tối ưu | giải thích đúng nghĩa; chỉ một scenario minh họa, không tổng quát |
| Báo cáo quá dài, chép README | mất trọng tâm phân tích | timebox từng chương; README chỉ dùng làm nguồn số/đặc tả |
| Hình bị raster hóa/mờ | chụp màn hình SVG | chuyển vector sang PDF hoặc dùng gói `svg` |
| Quên phụ lục/tái lập | không reproduce được | chạy lại lệnh Phụ lục A trên bản sạch trước khi nộp |

---

## 9. Checklist trước khi nộp

- [ ] Đủ 6 điểm bắt buộc của báo cáo: phát biểu + độ khó, correctness, complexity, empirical/log-log, ablation, optimality gap.
- [ ] Đủ yêu cầu Chủ đề 4: A\*, Theta\*, metaheuristic, ≥2 họ bản đồ, ≥30 run ACO, các metric, admissibility/consistency, phản ví dụ Theta\*, phức tạp mỗi vòng, ý nghĩa hội tụ, No Free Lunch, so sánh phản biện.
- [ ] 8 hình đã chèn đúng vị trí, caption có nguồn, tất cả được nhắc trong thân bài.
- [ ] Mọi bảng có nguồn CSV; không có số gõ tay không đối chiếu.
- [ ] Không trộn `main.csv` và `jps_vs_astar.csv`; ghi rõ run/môi trường trong phụ lục.
- [ ] A\*/JPS gap = 0, 70/70; Theta\* gap âm được giải thích; ACO naive vs informed tách bạch.
- [ ] Có median + IQR và kiểm định Wilcoxon/Mann–Whitney cho các so sánh chính.
- [ ] LaTeX/PDF build sạch: mục lục, số trang, hình vector, font tiếng Việt, không lỗi tràn bảng.
- [ ] Chạy lại `python3 tasks.py test` (145 test) và `python3 tasks.py verify`; ghi kết quả vào phụ lục.
- [ ] Có lệnh tái lập toàn bộ bảng/hình; `results/final` được commit.
- [ ] Bìa + bảng đóng góp + references + tuyên bố AI (nếu cần).
- [ ] Video 20–25 phút hoàn tất, mỗi thành viên ≥4 phút; nộp trước deadline ít nhất 2 ngày.
- [ ] Tên file báo cáo PDF rõ ràng, đúng quy định lớp/môn.

---

## 10. Phụ lục — Lệnh tái lập chính

Chạy trong thư mục `Pathfinding/` (trừ khi có ghi khác):

```bash
python3 tasks.py verify
python3 tasks.py test

PYTHONPATH=src python3 -m pathfinding.cli bench \
  --algo astar thetastar jps aco --runs 30 --time-budget-ms 500 \
  --group-by family --out results/main.csv

PYTHONPATH=src python3 scripts/aco_experiments.py main \
  --algos aco-informed-dijkstra --runs 30 --budget-ms 500 --beta 8 \
  --split test --out results/aco/dijkstra_beta8/main.csv

PYTHONPATH=src python3 scripts/aco_experiments.py main \
  --algos aco-informed-octile --runs 30 --budget-ms 500 --beta 8 \
  --split test --out results/aco/octile_beta8/main.csv

PYTHONPATH=src python3 scripts/jps_experiments.py

PYTHONPATH=src python3 scripts/density_scaling.py \
  --width 64 --height 64 --densities 0.05 0.1 0.2 0.3 0.4 \
  --replicates 30 --seed 0 --out-dir results/density
PYTHONPATH=src python3 scripts/memory_probe.py \
  --algos astar thetastar jps aco aco-informed-dijkstra aco-informed-octile \
  --out-dir results/memory

python3 scripts/make_figures.py
```

- `make_figures.py` ghi SVG + `index.html` vào `docs/figures/`. Nếu sinh lại, copy 8 SVG mới sang `Pathfinding_report/figures/` và so sánh số liệu trước khi thay.
- Nếu muốn báo cáo tự chứa dữ liệu: copy `results/final/*.csv` vào `Pathfinding_report/data/`, kèm `README.md` ghi commit + lệnh sinh + lưu ý các run độc lập.

---

## 11. Quyết định cần chốt trước khi viết

1. **Ngôn ngữ/định dạng:** tiếng Việt + LaTeX/XeLaTeX (đề xuất) hay Word/Markdown?
2. **Dữ liệu:** giữ `results/final` và ghi rõ các lần đo riêng, hay chạy lại tất cả trên một commit/môi trường? (Đề xuất: nếu có ≥1 ngày, chạy lại; nếu gấp, giữ `final` + cảnh báo provenance.)
3. **Phạm vi ACO:** có đưa naive ACO vào như kết quả phản diện và informed là phần mở rộng không? (Đề xuất: có — câu chuyện "metaheuristic thuần yếu trên lưới lớn, hybrid cải thiện mạnh" rất phù hợp Chủ đề 4.)
4. **Dữ liệu trong thư mục report:** có copy CSV vào `Pathfinding_report/data/` không? (Đề xuất: có.)
5. **Thông tin nhóm:** tên, MSSV, phân công/tỷ lệ đóng góp để điền bìa và phụ lục.
