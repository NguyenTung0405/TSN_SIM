# Cập nhật web mô phỏng E-MIT, 29/10/2026

## Mục đích

Web đẹp và trực quan nhưng chưa nói rõ mô phỏng **chứng minh điều gì**. Mô phỏng để làm gì (khác với slide):
1. Cho thấy cơ chế E-MIT phân bổ slot khi sector suy giảm.
2. So sánh công bằng: cùng chuyến bay, cùng kịch bản, cùng cách tính chi phí, chỉ đổi phương pháp.
3. Cho phép hỏi "nếu… thì sao" (năng lực, β) và thấy cả ca E-MIT không thắng.
4. Tự chứng minh cài đặt đúng (kiểm tay, ca biên, vét cạn, tái lập Huang).

Bản này đưa bốn ý trên thành bốn câu hỏi có con số, không dựng lại web, không đổi phong cách, không đổi bộ giải.

## Đã đổi

| Tệp | Thay đổi |
|---|---|
| `tsn_live/web/app.js` | Sửa lỗi trộn cấu hình khi quét độ nhạy (xem README của `emit_site`). Không đổi engine: `code_sha256` giữ nguyên. |
| `emit_site/server.py` | Thêm `/api/inputs` (chỉ đọc file đầu vào), thêm vào `--check`. |
| `emit_site/web/index.html` | Thêm dòng `#ask` trên tiêu đề. |
| `emit_site/web/story/app.js` | Chèn màn Kết quả chính; dòng câu hỏi + nguồn số liệu; chặng tính theo vị trí màn; tải thêm E2 và `/api/inputs`; màn kết có bốn thẻ. |
| `emit_site/web/story/summary.js` | Tệp mới: màn Kết quả chính và thẻ dùng lại ở màn kết. |
| `emit_site/web/story/derive.js` | Thêm `tsnGroups`, `inputLedger`, `keyFindings`, `LIMITS`. |
| `emit_site/web/story/tsn.js` | Thêm màn "Các con số đầu vào lấy từ đâu?" và "Ai chịu cái giá?"; gắn `ask`/`src`/`id` cho các màn TSN. |
| `emit_site/web/story/scenes.js`, `proof.js` | Chỉ thêm `ask`/`src` (và `id` cho màn kiểm tay, vét cạn). |
| `emit_site/web/story/story.css` | Kiểu cho dòng câu hỏi, thẻ kết quả, bảng nguồn gốc, hạn ngạch 0; thu gọn khi màn thấp (720p). |
| `tests/test_emit_story.py`, `tests/story_derive_harness.mjs` | 3 test mới: theo nhóm trùng từng chuyến của engine; bảng nguồn gốc trùng file và hợp đồng; thẻ kết quả trùng số màn bằng chứng. |
| `tests/test_emit_site.py` | Test `/api/inputs`. |
| `tests/test_tsn_sweep_browser.py` | Tệp mới: tái hiện lỗi quét trong trình duyệt thật. |

## Thứ tự câu chuyện (22 màn + bìa)

Bài toán → **Kết quả chính (4 câu hỏi)** → 3 bước E-MIT → lịch cất cánh → so sánh → kiểm tay → ca biên → Huang: đầu vào, chạy, Bảng 5 → TSN: giữ/đổi → kịch bản → **nguồn gốc đầu vào** → chạy theo kỳ → kết quả → **ai chịu cái giá** → độ nhạy → vét cạn → **tổng kết (4 câu trả lời)**.

## Chưa làm (có chủ ý)

- Không đổi bộ giải, kịch bản hay số liệu; không thêm độ nhạy thời lượng thời tiết.
- Trang `/tsn/` chỉ sửa phần quét; giao diện giữ nguyên.
- Màn nguồn gốc và màn kết quả chính hơi dài ở màn hình 1280×720 (cuộn nhẹ khoảng 30 px); ở 1366×860 vừa khít.

## Cập nhật 30/10/2026: trang mô phỏng Tân Sơn Nhất (`/tsn/`) và S06

| Tệp | Thay đổi |
|---|---|
| `tsn_live/web/app.js` | **Tab Kết quả**: đoạn phạm vi đổi thành 4 nhãn ngắn (luôn hiện). Thêm khối **"Ai chịu cái giá"** gồm phút chờ trung bình theo nhóm của 3 phương pháp và hạn ngạch E-MIT kỳ 3 · kỳ 4 (0 slot tô đỏ). Khối tính lại theo kịch bản, năng lực và β đang chọn, đọc từng chuyến engine trả về, chạy được cả khi mở file không có máy chủ. **Tab Độ nhạy**: mở tab là tự quét năng lực rồi quét β (vẫn là lần giải thật, cùng cơ chế khoá cấu hình); đổi kịch bản khi đang mở tab thì quét lại. **Tab Slot**: chữ to hơn, đọc được khi chiếu. **Tab Kiểm chứng**: bảng MIT và "năm chỗ bài báo tự mâu thuẫn" thu vào mục mở rộng; bảng "chỗ khác paper" giữ nguyên. |
| `tsn_live/web/index.html` | Nút quét thành "Quét lại…"; thanh tiến trình quét đổi tên lớp thành `sweep-prog`. |
| `tsn_live/web/styles.css` | Sửa lỗi vạch xanh vắt ngang đáy trang sau khi quét: lớp `.progress` của thanh quét trùng với lớp của thanh trên cùng. Thêm kiểu cho nhãn phạm vi và khối theo nhóm. |
| `emit_site/web/story/s06.js` | Trục tung tròn số (ví dụ 0 · 500.000 · 1.000.000 thay cho 263.336 · 526.672…). |
| `tests/test_tsn_sweep_browser.py` | Thêm 3 test: mở tab Độ nhạy tự quét đúng kịch bản đang chọn; khối "ai chịu cái giá" trùng từng chuyến của engine (E2: G4, G5 hạn ngạch 0); thanh tiến trình nằm trong khung. |
