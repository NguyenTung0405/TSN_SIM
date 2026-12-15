# emit_site — một web cho cả chuyên đề

Một máy chủ, một cổng, một file mở. Trang chủ có hai khu vực:

| Đường dẫn | Nội dung |
|---|---|
| `/` | **Câu chuyện E-MIT** (bìa + 17 màn, bấm "Tiếp", 6 chặng): bài toán → 3 bước của E-MIT → so sánh → chứng minh (kiểm bằng tay, ca biên Hình 6) → **tái lập Huang** (đầu vào Bảng 4, chạy mô phỏng 184 chuyến theo từng giờ cho 3 phương pháp, đối chiếu Bảng 5; nút mở trang S06 `/s06`) → **Tân Sơn Nhất** (6 màn, cùng quy trình với Huang: giữ/đổi so với Huang, kịch bản 144 chuyến, chạy theo kỳ cho 3 phương pháp, kết quả và cái giá, độ nhạy theo năng lực qua 38 cấu hình, vét cạn 12 ca; rồi sang trang mô phỏng đầy đủ). Số liệu lấy trực tiếp từ bộ giải Bắc Kinh (`recovery`, `hand`, `baffle-empty`, `huang`) và từ các file `ORACLE_*.json` của `tsn_live/outputs`. Có nút đổi nền sáng/tối. |
| `/s06` | **Bộ thí nghiệm Huang (S06)** cùng nền sáng/tối và màu với câu chuyện: tự chạy thí nghiệm chính khi mở; đổi năng lực (Hình 9) và đổi thời gian suy giảm (Hình 10) chạy khi bấm; biểu đồ theo chỉ tiêu, chênh lệch % của E-MIT so với cách đối chứng tốt hơn, bảng số, CSV/JSON, kiểm tra vét cạn. Chạy bộ giải Python qua `/api/huang/*` (đã có sẵn), không đổi lõi. Ca E-MIT chạm giới hạn tài nguyên hiện là khoảng trống, không phải số 0. |
| `/tsn/` | **Mô phỏng Tân Sơn Nhất ARR** (`tsn_live`), cùng bảng màu và nút đổi nền với câu chuyện; radar là hình chính bên trái, bên phải là 6 tab (Kết quả, Chi phí, Slot, Cách chia, Độ nhạy, Kiểm chứng), mỗi lúc chỉ hiện một tab; chú thích mặc định tắt (nút "Chú thích"); không còn công thức suy dẫn trên trang (công thức để ở báo cáo và slide); trang được phục vụ nguyên văn, không chèn thanh điều hướng. Mở trực tiếp bằng file vẫn chạy (số tính sẵn). |
| `/story`, `/lab` | Báo cáo 3 chương và bản kỹ thuật 6 tab của Bắc Kinh (`beijing_emit`), chỉ còn là liên kết nhỏ "Hồ sơ kỹ thuật" |
| (mọi trang) | **Một thanh trên chung**: logo + 6 chặng + nút đổi nền. Câu chuyện, `/s06` và `/tsn/` dùng cùng `topbar.css` (trang `/tsn/` chép nguyên khối vì phải chạy khi mở file; test kiểm hai bản giống hệt). Bấm một chặng ở trang khác sẽ về đúng chặng đó trong câu chuyện (`/#act-0` … `/#act-5`). `/lab` và `/story` cũ chỉ có nền tối nên dùng bản tối của cùng thanh (`nav.js`, `nav.css`) và được coi là hồ sơ kỹ thuật. |
| `/portal/...` | Tệp tĩnh của câu chuyện (`theme.css`, `story/*.js`) và thanh điều hướng cũ (`nav.js`, `nav.css`) cho các trang `/story`, `/lab`, `/tsn/` |
| `/api/oracle` | Chỉ đọc: tóm tắt các file vét cạn `ORACLE_*.json` (không tính lại) |
| `/api/sensitivity` | Chỉ đọc: bảng độ nhạy theo năng lực đã lưu (`SENSITIVITY_CAPACITY_E1_E2.csv`, không tính lại) |
| `/api/inputs` | Chỉ đọc: nguồn gốc từng đầu vào TSN (lấy từ bài báo / nhóm giả định / tính ra), đọc thẳng từ các file trong `data/` và hợp đồng v2; nhãn nguồn gốc là cột provenance của chính file |
| `/api/...` | Hai bộ API cũ, giữ nguyên tên (`/api/solve`, `/api/meta` của TSN; `/api/run`, `/api/scenarios`... của Bắc Kinh) |

Bộ giải Bắc Kinh chỉ nhận một lần tính tại một thời điểm (trả 429 khi bận), nên câu chuyện gọi `/api/run` lần lượt và tự thử lại.

## Mở

- Windows: nhấp đúp `MO_WEB_E_MIT.cmd` (ở thư mục `TSN_SIM`). Giữ cửa sổ lệnh; Ctrl+C để dừng.
- Dòng lệnh: `python -B -m emit_site.server --open` (cổng mặc định 8770, bận thì thử cổng kế).
- Tự kiểm: `python -B -m emit_site.server --check`.

## Module này làm gì và không làm gì

- Không có mã mô hình. Chỉ chuyển yêu cầu cho hai handler có sẵn (`beijing_emit.server.Handler`, `tsn_live.server.Handler`) và chèn thanh điều hướng vào hai trang kỹ thuật của Bắc Kinh (`/story`, `/lab`); trang `/` và `/tsn/` có thanh riêng nên không chèn. Trang gốc của hai bên không bị sửa trên đĩa; thanh điều hướng được chèn lúc phục vụ.
- Không đổi `tsn_sim`, `tsn_live/engine.py`, `beijing_emit/{model,solver,verifier,scenarios}.py`. Mã băm `code_sha256` của TSN không đổi.
- Hai chỗ duy nhất trong Bắc Kinh bị sửa: ba liên kết "Bản kỹ thuật" trong `web/story.html` (2) và `web/story/main.js` (1) đổi từ `/` sang `/lab`, vì `/` giờ là trang chủ chung.
- Chế độ ngoài mạng (mở `file://`) chỉ có ở trang TSN (`tsn_live/web/index.html`, số đã tính sẵn). Câu chuyện ở `/` và khu Bắc Kinh cần máy chủ Python (câu chuyện gọi `/api/scenarios` và `/api/run`).

## Kiểm thử

`python -B -m unittest tests.test_emit_site` — định tuyến, chống đọc ngoài thư mục, API TSN trùng `engine.solve`, API Bắc Kinh trùng `solver.run`, rào Origin của POST còn hiệu lực, thanh điều hướng chỉ thêm đúng hai thẻ.

`python -B -m unittest tests.test_emit_story` — 11 kiểm thử cho câu chuyện: số trên màn hình (kể cả chặng chứng minh) đều suy ra từ kết quả bộ giải, bảng của paper hoặc file vét cạn. Test của cổng còn kiểm hai khối màu của `theme.css` và `tsn_live/web/styles.css` giống hệt nhau. `node tests/story_derive_harness.mjs` kiểm các hàm suy dẫn thuần (cần Node).

## Cập nhật 29/10/2026: mô phỏng nói rõ "chứng minh điều gì"

- **Màn "Kết quả chính"** (ngay sau màn Bài toán): bốn thẻ câu hỏi, gồm *bộ giải có làm đúng E-MIT không*, *E-MIT tốt hơn bao nhiêu ở TSN*, *có luôn thắng không* và *ai chịu cái giá*. Mỗi thẻ có một con số, hai dòng bằng chứng và nút tới màn chứng minh. Dải "Phạm vi kết luận" luôn đi kèm. Màn kết lặp lại bốn thẻ dạng gọn. Số do `keyFindings()` trong `derive.js` đọc lại từ cùng kết quả mà các màn bằng chứng dùng.
- **Dòng câu hỏi + nguồn số liệu** trên mỗi tiêu đề: câu hỏi màn đó trả lời, và nhãn *Tính trực tiếp khi mở trang*, *Đọc kết quả đã lưu*, *Đọc từ file đầu vào* hoặc *Tính trực tiếp + kết quả đã lưu*. Mỗi màn khai báo `ask` và `src`.
- **Màn "Các con số đầu vào lấy từ đâu?"** (chặng TSN, sau màn kịch bản): ba cột màu, gồm lấy từ bài báo, nhóm giả định và tính ra. Dữ liệu lấy từ `/api/inputs`; công thức chi phí mỗi phút được kiểm lại trên chính file chi phí.
- **Màn "Ai chịu cái giá?"** (sau màn kết quả): phút chờ trung bình theo nhóm luồng của 3 phương pháp, E1 và E2, kèm hạn ngạch E-MIT ở kỳ suy giảm. Hạn ngạch 0 hiện màu đỏ. Ở E2, E-MIT cho G4 và G5 hạn ngạch 0 ở cả hai kỳ suy giảm.
- Chặng được tính từ vị trí màn (không còn số màn viết tay), nên thêm hay bớt màn không làm lệch thanh 6 chặng.

## Sửa lỗi trộn cấu hình khi quét độ nhạy (`tsn_live/web/app.js`)

Lỗi đã tái hiện: bấm "Quét năng lực" rồi đổi kịch bản E1 → E2 giữa chừng, bảng ghi "kịch bản E2" nhưng năng lực 4–9 là số của E1. Đổi β hay năng lực giữa lượt quét cũng làm lẫn cấu hình. Cách sửa:
- Lượt quét chụp cấu hình (kịch bản, β/năng lực, chế độ trực tiếp/snapshot) lúc bắt đầu và chỉ hỏi đúng cấu hình đó.
- Mỗi kết quả máy chủ trả về được so với cấu hình đã hỏi (`request`) trước khi giữ.
- Đổi kịch bản thì huỷ lượt quét và xoá biểu đồ cũ. Đổi β hay năng lực giữa chừng không ảnh hưởng, và bảng được ghi nhãn theo cấu hình đã chụp.
- Chỉ một lượt quét chạy tại một thời điểm.
- Bảng số và CSV ghi rõ "tính trực tiếp" hay "đọc từ snapshot" theo đúng lượt quét.

Kiểm bằng `tests/test_tsn_sweep_browser.py` (trình duyệt thật, cần Playwright; tự bỏ qua nếu thiếu). Bản `app.js` cũ trượt cả 3 test, bản mới qua cả 3. 57 giá trị J quét trực tiếp trùng khớp bảng `SENSITIVITY_CAPACITY_E1_E2.csv`.
