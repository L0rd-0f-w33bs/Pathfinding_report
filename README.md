# Báo cáo Pathfinding

Báo cáo LaTeX cho bài tập lớn môn Giải thuật Nâng cao (CO5115): *Tìm đường
trên lưới ở quy mô lớn --- So sánh A\*, Theta\*, JPS và Ant Colony
Optimization*. Nội dung báo cáo viết bằng tiếng Việt, giữ nguyên các thuật ngữ
chuyên ngành tiếng Anh của đề bài.

## Build

`main.pdf` đi kèm được compile bằng Tectonic 0.17.0 (XeTeX engine). Từ thư mục
này:

```bash
tectonic main.tex
```

Có thể compile bằng XeLaTeX và BibTeX:

```bash
latexmk -xelatex main.tex
```

Quá trình build cần các file `figures/pdf/*.pdf` và `tables/`. BibTeX dùng
`references.bib`.

Toolchain hiện được giữ cố định ở `../.report-tools` (Tectonic 0.17.0 và một
venv Python có PyMuPDF, CairoSVG, Pillow). Không xóa thư mục này để tránh phải
tải lại. Có thể build bằng script:

```bash
bash tools/build.sh
```

## Thông tin nhóm

Thông tin nhóm đã được điền trong `config/info.tex`:

- Trường/khoa: Đại học Quốc gia Thành phố Hồ Chí Minh, Trường Đại học Bách
  khoa, Khoa Khoa học và Kỹ thuật Máy tính;
- giảng viên hướng dẫn: Lê Hồng Trang;
- thành viên: Lê Quang Minh (2670328), Nguyễn Hoàng Quốc Tuấn (2670388),
  Trần Minh Triết (2670384), Trương Minh Sơn (2370273).

Logo trường nằm ở `figures/image.png`, được phóng lớn và đặt giữa trang bìa.
Các dòng chữ, tiêu đề, tên thành viên, giảng viên và ngày tháng đã được phóng
lớn để lấp đầy bố cục trang bìa. Trang bìa không còn dòng "Chương trình Thạc sĩ Khoa học Máy
tính", "Thành viên nhóm", "Kho mã nguồn" và dòng "Chủ đề 4" theo yêu cầu.
Ngày được căn giữa, không còn nhãn "Ngày:".

Phụ lục D đã thay `Thành viên A`--`Thành viên D` bằng tên thật; bảng D.1 dùng
tên đầy đủ. Mảng chuyên môn chính: Trương Minh Sơn – A*, Lê Quang Minh –
Theta*/LOS, Nguyễn Hoàng Quốc Tuấn – ACO, Trần Minh Triết – JPS.

Báo cáo có sẵn một statement về AI assistance ở Phụ lục D. Hãy chỉnh hoặc bỏ
tùy quy định của môn học.

## Nội dung

- `main.tex` --- tài liệu chính.
- `config/` --- preamble, title page và thông tin nhóm.
- `chapters/` --- tóm tắt, danh mục viết tắt, Chương 1--7.
- `appendices/` --- tái lập, kết quả bổ sung, đối chiếu yêu cầu và đóng góp.
- `tables/` --- các bảng LaTeX được sinh từ dữ liệu CSV.
- `data/` --- 12 file CSV curated copy từ
  `../Pathfinding/results/final/`.
- `figures/` --- 8 figure SVG copy từ
  `../Pathfinding/docs/figures/`, gallery `index.html`, và logo trường
  `image.png` dùng ở bìa.
- `figures/pdf/` --- bản PDF vector dùng bởi LaTeX. File
  `theta_counterexample_crop.pdf` là bản crop của figure gốc để chữ dễ đọc
  hơn; file nguồn đầy đủ vẫn là `figures/theta_counterexample.svg`.
- `tools/build_tables.py` --- dựng lại `tables/*.tex` từ `data/*.csv`.
- `tools/translate_tables.py` --- dịch caption/header/note của bảng sang
  tiếng Việt; `build_tables.py` gọi script này sau khi sinh bảng.
- `KE_HOACH_VIET_REPORT.md` --- kế hoạch báo cáo ban đầu (tiếng Việt).

## Dựng lại bảng

Từ thư mục này:

```bash
python3 tools/build_tables.py
```

Script import phần cài đặt Wilcoxon và Mann--Whitney từ checkout
`Pathfinding/src` bên cạnh, nên thư mục `Pathfinding/` phải nằm cạnh
`Pathfinding_report/` (như hiện tại). Script chỉ đọc các file CSV trong
`data/`.

## Nguồn dữ liệu

`data/*.csv` là bản sao byte-identical của các file curated trong
`Pathfinding/results/final/`. Các figure SVG là bản sao byte-identical của
`Pathfinding/docs/figures/`. Main benchmark và JPS-focused experiment là hai
lần chạy riêng trên cùng máy; median expanded node của chúng khớp chính xác
trong khi runtime hơi khác. Báo cáo ghi nguồn của từng bảng/figure và không so
sánh absolute runtime giữa hai lần chạy.

`main.pdf` hiện tại có 56 trang, gồm front matter và các phụ lục.
