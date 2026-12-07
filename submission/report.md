# Báo cáo Day 21 DMS, nhóm g03

## 1. Dữ liệu và cách làm

Ba clip tổng hợp 16 s, 480 frame, CFR 30 fps: c1 (fatigue, `synthetic_rgb`), c2 (distraction, `simulated_gray`, không
phải NIR), c3 (occlusion, tài xế đeo kính trong suốt). Mỗi clip có một track `face_state` từ frame 0 đến 479
(`role=driver`, `driver_id=drv-g03`) và một task landmark 4 ảnh: 3 ảnh tổng hợp và 1 ảnh LaPa. Tổng cộng 1440 frame, 12 mặt,
600 điểm. Quyền dữ liệu: `perm-synth-0001` cho media tổng hợp, `lapa-licence-teaching` cho ảnh thật; bài nộp không kèm ảnh.

Trước khi gán, nhóm tua từng clip và đánh dấu mọi frame có thay đổi, rồi phóng to vùng mắt, miệng và mặt ở frame đó và
hai frame hai bên để chốt biên. Trạng thái mắt chia theo ngưỡng 4.1: mắt mở cao khoảng 16–18 px giữa hai đường mi, frame
"half" chỉ còn khe khoảng 8 px (mi che chừng một nửa đến hai phần ba), "closed" là một vạch, hai mi trùng nhau.

## 2. Ca khó và cách quyết định

| Clip | Frame | Quan sát | Nhãn |
|---|---|---|---|
| c1 | 18–33 / 71–85 | nhắm 16 frame / nhắm 15 frame | event `true` 18 → `false` 34 / chỉ state `closed`, event `false` (15 frame = 0,5 s chưa đủ) |
| c1 | 126–154 | há miệng rộng gần 1 s | `mouth=yawn`, nhưng chỉ 29 frame nên `yawn_event=false` |
| c1 | 188–193 | mắt trái (theo ảnh) nhắm, mắt phải mở | `eye=unknown`, `review_reason=asymmetric`, `eyes_closed_event=unknown` |
| c1, c3 | 466–479, 472–479 | nhắm tới frame cuối | `true` + `partial_event`; công cụ ghi `pending` |
| c2 | 10–29 | điện thoại trong tay, mắt vẫn nhìn đường | `gaze=road`, không có phone event |
| c2 | 53–63 | mặt bị che hết, chỉ còn một khối tối | track `outside`, không kéo nhãn qua |
| c2 | 99–128 | cúi đầu, mắt nhìn xuống điện thoại, đúng 30 frame | `head=down`, `gaze=phone`, `phone_event` `true` 99 → `false` 129 |
| c2 | 155–177 / 206–230 | con ngươi nhìn xuống bảng đồng hồ / cúi nhìn đùi | `gaze=cluster` / `head=down`, `gaze=other` (không phải phone) |
| c2 | 253–280 / 305–321 | quay đầu trái / phải theo ảnh | `head=left` / `right`, `gaze=mirror` |
| c3 | 21–29 | ảnh nhoè, không đo được độ che của mi | mắt và gaze `unknown`, `review_reason=blur`, event mắt và phone `unknown` |
| c3 | 174–192 | bàn tay che mắt trái | `eye_left=occluded`, `eye=occluded`, `eyes_closed_event=unknown` |
| c3 | 228–254 | kính râm | hai mắt `occluded`, `gaze=unknown`, event mắt và phone `unknown` |
| c3 | 296–329, 360–394 | khẩu trang | `mouth=occluded`, `yawn_event=unknown` |

Landmark: ở các mắt nhắm (c1 f28, f81 và mắt trái c1 f191), mi trên và mi dưới trùng nhau, đúng mục 4.3. Ở c3 f178,
bàn tay che kín mắt trái nhưng mặt nhìn thẳng, nên 8 điểm `mattrai` để `occluded` (lý do `hand`), vị trí lấy đối xứng
mắt phải qua sống mũi (x = 320,5). Cẳng tay cũng che khoé môi trái nên điểm 30 để `occluded`. Ở c3 f233, mắt sau kính
râm để `outside` + `sunglasses`. Ở c3 f319, khẩu trang bắt đầu từ y ≈ 259: điểm mũi 12–13 để `occluded`, toàn bộ môi
để `outside` + `mask`. Điểm 10 (đỉnh sống mũi) nằm dưới gọng kính dày 3 px; nhóm giữ `visible` vì đường sống mũi hiện
lại ngay dưới gọng và vị trí không mơ hồ. Ảnh LaPa chỉ gán mặt có tâm gần điểm ghi trong README gói (bề rộng mặt khớp
460 / 286 / 247 px). Ảnh c1r quay nghiêng mạnh, mắt phía xa hẹp lại nhưng vẫn thấy.

## 3. Số liệu trước và sau

`check` lần 1 cho 15 flag (8 error, 7 review). Reviewer Kien xem từng flag trên CVAT: 12 là lỗi thật và đã sửa, 3 là
false positive (hai event chạm cuối clip và một cụm mắt bị tay che). Sáu lỗi gốc gồm: `false` đặt ở frame cuối thay vì
end+1 (c1 nhắm mắt, c3 ngáp), event điện thoại thừa ở c2 10–29, thiếu `review_reason` ở mắt lệch c1, cụm `songmui`
chưa Group ở c2 f261, và `moitrong` outside thiếu lý do ở c3 f319. Lần 2 còn 3 flag, đều là review đã ghi lý do;
không còn error.

| Tầng (mẫu số riêng) | Lần 1 | Sau sửa |
|---|---|---|
| A_state_frames (1429 frame quan sát, không tính 11 frame outside) | 28 frame sai = 1,96 % | 0 |
| A_landmark_points (600 điểm) | 12 điểm sai = 2,00 % | 0 |
| B_events (6 / 5 dòng `events.csv`) | 3 sai = 50 % | 0 |
| Quyết định (`qc_summary.json`) | Rework (batch): tầng event > 10 % | Release: mọi tầng ≤ 5 %, review xong |

28 frame là các frame có ít nhất một giá trị khác giữa `work/before/states.csv` và `work/after/states.csv`: c1 frame 33
và 188–193 (7), c2 10–29 (20), c3 frame 84 (1). `compare --ref work/after --pred work/before` cho 22 frame, vì lệnh này
không chấm `review_reason` / `can_review` (6 frame của mắt lệch c1).

Tầng event có mẫu số rất nhỏ (5–6 event), nên một lỗi đã là 17–20 %. Quyết định Rework của lần 1 phản ánh đúng rủi ro:
hai trên ba event thật bị lệch biên ngay tại ngưỡng 15/16 và 29/30 frame.

## 4. Đồng thuận và phân xử

Thọ gán lại c1 độc lập (video + 3 ảnh tổng hợp). `compare --intersect` giữa bản sau sửa của Minh và bản của Thọ:

* state: 480 frame, `frame_error_rate = 0`; agreement 1,0 ở mọi trường; Cohen's kappa 1,0 với eye_left, eye_right,
  eye, mouth và eyes_closed_event (head, gaze, yawn_event, phone_event chỉ có một lớp trong c1 nên kappa không xác định);
* event: nhắm mắt 18–33 khớp tuyệt đối (tIoU 1,0, lệch biên 0); đoạn chạm cuối 466–479 bị loại khỏi phép so vì cả hai
  bản đều `pending`;
* landmark: 150/150 điểm trong dung sai, NME 0,0016; hai bản cách nhau trung bình 0,6 px, xa nhất 1,6 px.

Bất đồng duy nhất là face box: Minh dùng [214, 106, 426, 392], Thọ dùng [216, 120, 424, 388]. `compare` không đo box và
guideline không quy định mép trên khi trán bị tóc mái che. Kien giữ box của Minh vì nó ôm cả phần trán dưới tóc mái, giống quy
ước của buổi demo. Đồng thuận cao ở c1 là hợp lý vì media tổng hợp có biên rõ; con số này không nói lên độ khó của video
thật.

## 5. Hạn chế

* Media tổng hợp có biên trạng thái sắc nét, nên đồng thuận và tỉ lệ lỗi ở đây thấp hơn nhiều so với clip thật (mờ,
  nhiễu, chuyển động liên tục). Chỉ c1 được gán hai lần; c2 và c3 không có số đo đồng thuận.
* Ca nhoè ở c3 21–29 là một lựa chọn: nhóm để `unknown` vì không đo được ngưỡng 20 % của mi, dù vẫn nhìn ra mống mắt
  xanh. Người khác có thể gán `open` + `blur`. Hai lần quay đầu ở c2 đều gán `gaze=mirror`; `side` cũng hợp lý nếu cho
  rằng tài xế nhìn ra cửa sổ.
* Điểm 10 dưới gọng kính (c3) có thể bị coi là `occluded`; nhóm chọn `visible` (mục 2).
* Ảnh LaPa không có nhãn trạng thái điểm để đối chiếu, nên vị trí và trạng thái trên ảnh thật chưa được đo với tham
  chiếu nào. Nhóm không tra nhãn gốc LaPa.
* `prepare` không chạy được vì máy thiếu `ffprobe`; CFR được kiểm bằng `ffmpeg showinfo` và `preflight`.
* Chạy trên CVAT 2.82.0 thay vì 2.75.0. Export vẫn đúng định dạng 1.1, và cả ba lượt chuẩn hóa đều không có issue.
* Checker chỉ báo flag (`accuracy: not_evaluated`). Quyết định Release chỉ áp dụng cho mẫu đã kiểm, không phải tuyên
  bố về sản phẩm.
