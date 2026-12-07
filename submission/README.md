# Day 21 DMS, bài nộp nhóm g03

Gói đề `day21-g03`: 3 clip tổng hợp (c1 fatigue, c2 distraction, c3 occlusion; 16 s, CFR 30 fps, 480 frame) và
12 ảnh landmark (mỗi clip 3 ảnh tổng hợp + 1 ảnh thật LaPa). `driver_id = drv-g03`.

## Phiên bản

| Thành phần | Phiên bản |
|---|---|
| CVAT | Community 2.82.0 (chạy cục bộ, `http://localhost:8080`) |
| Toolkit | `dms_lab` 1.1.0 (repo đề, commit `b5a03cf`) |
| Guideline | `dms-lab-v1.1` (`config/taxonomy.v1.1.yaml`, `config/skeleton50.yaml`) |
| Python | 3.13.2 |

CVAT 2.82.0 mới hơn bản lab đã thử (2.75.0). `preflight --cvat on` báo WARN về phiên bản, còn lại `0 FAIL`;
exporter `CVAT for video 1.1` / `CVAT for images 1.1` và importer `CVAT 1.1` đều có.

## Phân vai

| Thành viên | Vai | Đóng góp |
|---|---|---|
| Minh | Annotator c1, data engineer | Gán clip c1 và 4 ảnh landmark của c1; gom 6 ZIP, làm sạch ZIP, chạy `normalize`, `check`, `compare`, `qc`; sửa 2 lỗi của c1 (biên event nhắm mắt, thiếu lý do ở mắt lệch). |
| Hậu | Annotator c2, QC | Gán clip c2 và 4 ảnh của c2; sửa event điện thoại thừa và cụm sống mũi chưa Group; điền phiếu QC `qc_form.csv`. |
| Lương | Annotator c3, báo cáo | Gán clip c3 và 4 ảnh của c3; sửa biên event ngáp và lý do khẩu trang; viết `report.md`. |
| Thọ | Annotator độc lập | Gán độc lập c1 (`-r2`: video + 3 ảnh tổng hợp), không xem bản của Minh trước khi xong; cùng Kien đọc kết quả đồng thuận. |
| Kien | Reviewer / adjudicator | Xem 15 flag lần 1 trên CVAT, ghi `review_log.csv`; phân xử bất đồng giữa Minh và Thọ; chốt quyết định QC. |

## Lệnh chạy lại

Chạy ở gốc repo, sau khi giải nén `day21-g03-package.zip` và điền `.env` (không commit).

```bash
python -m dms_lab preflight --config config/lab.yaml --cvat on      # 0 FAIL, [PASS] CVAT auth

# tạo task trên CVAT (dry-run trước, rồi --apply)
python -m dms_lab create-tasks --clips c1 --apply                   # Minh: day21-g03-state-g03-c1 + day21-g03-landmark-g03-c1
python -m dms_lab create-tasks --clips c2 --apply                   # Hậu
python -m dms_lab create-tasks --clips c3 --apply                   # Lương
python -m dms_lab create-tasks --clips c1 --replica 2 --apply       # Thọ: ...-g03-c1-r2

# lần 1: export, xoá e-mail trong <owner>, chuẩn hóa, kiểm
python -m dms_lab export --out exports/before
python submission/tools/scrub_exports.py exports/before exports/clean/before
python -m dms_lab normalize --input exports/clean/before --out work/before
python -m dms_lab check --input work/before --out reports/before   # 15 flag: 8 error, 7 review

# sau khi review và sửa trên CVAT
python -m dms_lab export --out exports/after
python submission/tools/scrub_exports.py exports/after exports/clean/after
python -m dms_lab normalize --input exports/clean/after --out work/after
python -m dms_lab check --input work/after --out reports/after     # 3 flag review, 0 error

# đồng thuận trên phần chung c1
python -m dms_lab export --replica 2 --out exports/overlap
python submission/tools/scrub_exports.py exports/overlap exports/clean/overlap
python -m dms_lab normalize --input exports/clean/overlap --out work/overlap
python -m dms_lab compare --ref work/after --pred work/overlap --intersect --out qc/agreement.json

# quyết định QC và phiếu QC
python -m dms_lab qc --input qc/qc_input_after.yaml --before qc/qc_input_before.yaml --out qc/qc_summary.json
python -m dms_lab qc --form-template qc/qc_form.csv
```

`scrub_exports.py` chép ZIP sang thư mục mới và chỉ xoá giá trị `<email>` trong `<owner>`/`<assignee>`; tên task, frame
và nhãn giữ nguyên. Thư mục `exports/` trong bài nộp là bản đã làm sạch, đúng bản đã chạy `normalize`.

`prepare` chưa chạy được trên máy này vì thiếu `ffprobe`. `frame_map.csv` lấy từ gói đề (cột `task_id` do
`create-tasks` ghi thêm). Nhóm kiểm CFR riêng bằng `ffmpeg -vf showinfo`: cả 479 khoảng cách PTS của c1 đều là
33,333 ms; `preflight` báo `media CFR 30/1` và thời lượng 16,00 s cho cả 3 clip.

## Nội dung

| Đường dẫn | Nội dung |
|---|---|
| `manifest/` | `clips.csv`, `frame_map.csv` của gói g03 |
| `exports/before`, `exports/after` | 6 ZIP annotations-only mỗi lượt (3 state + 3 landmark) |
| `exports/overlap` | 2 ZIP `-r2` của c1 |
| `normalized/` | đầu ra `normalize` từ `exports/after` |
| `qc/before`, `qc/after` | `issues.csv`, `summary.json`, `report.html` |
| `qc/review_log.csv` | 15 flag lần 1 đã xem: 12 `fixed`, 3 `false_positive` |
| `qc/agreement.json` | `compare --intersect` giữa Minh (after) và Thọ (`-r2`) |
| `qc/qc_input_*.yaml`, `qc/qc_summary.json`, `qc/qc_form.csv` | số liệu theo tầng, quyết định trước/sau, phiếu QC |
| `report.md` | ca khó, số liệu, phân xử, hạn chế |

Bài nộp không có ảnh, video, gói đề hay `.env`.
