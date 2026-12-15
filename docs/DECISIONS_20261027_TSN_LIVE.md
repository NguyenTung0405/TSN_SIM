# Quyết định ngày 27/10/2026: phần TSN live và báo cáo

Người quyết định: Tung, trong phiên làm việc với Claude (chat). Mỗi quyết định dưới đây là một trong các phương án Claude đề xuất kèm số liệu; Tung chọn đúng phương án được đề xuất.
Trạng thái: quyết định của nghiên cứu viên, **chưa qua GVHD**. Không sửa hồ sơ C01–C12 hiện có (`docs/acceptance_v1/`); văn bản này bổ sung.

## Đã chốt

### D1. Ca chính dùng α = β = 1, thêm bảng β
- Khớp C08 đã chấp nhận có điều kiện; không đổi kết quả đóng băng.
- Lý do cần bảng β: ở β = 1 thành phần L gần như không tác dụng.
- Số liệu (tính trực tiếp, năng lực 12, `tsn_live/outputs/SENSITIVITY_BETA_E1_E2.csv`):

| Kịch bản | β | L của E-MIT | Chi phí so với β = 1 |
|---|---|---|---|
| E1 | 1 đến 30 | 57 | 0,00% |
| E1 | 100 | 37 | +0,44% |
| E1 | 300 và 1000 | 27 | +1,18% |
| E2 | 1 đến 100 | 45 | 0,00% |
| E2 | 300 và 1000 | 35 | +0,40% |

### D2. Quy ước q so với K
- TSN dùng q ≤ K (không nghiêm ngặt). Bắc Kinh giữ q < K.
- Căn cứ: Eq.(7) in dấu "<", nhưng cột ILP của Bảng 5 có COR1 = 16 = K_n.
- Đã kiểm chứng ở phiên trước: hai bộ giải cho kết quả giống nhau khi cùng quy ước.
- Việc còn lại: chạy lại và ghi con số độ nhạy q < K ở TSN vào báo cáo. Ước tính ở phiên trước là J xấu đi khoảng 0,4%, **chưa tái lập trong phiên này nên chưa dùng làm số liệu**.

### D3. Thay AF bằng chỉ tiêu "chậm vượt so với bình thường"
- Lý do: AF luôn bằng toàn bộ nhóm đối chứng (113 ở E1, 112 ở E2) nên không phân biệt được phương pháp.
- Định nghĩa: trên nhóm đối chứng cố định, so với lịch "mọi kỳ năng lực bình thường 23 slot/giờ" của cùng yêu cầu:
  - `TD_excess_ctl_min` = tổng chậm của phương pháp trừ tổng chậm của lịch bình thường;
  - `excess_cost_vs_normal` = Cost_ctl trừ Cost_ctl của lịch bình thường;
  - `AF_excess_ctl_count` = số chuyến chậm hơn lịch bình thường.
- Lưu ý khi diễn giải (năng lực 12, β = 1): ở E2, E-MIT có AF_excess = 95/112, cao hơn Rate-based (92/112), dù chậm vượt tổng thấp hơn nhiều (2.553 so với 4.722 phút). E-MIT làm nhiều chuyến chậm thêm hơn nhưng mỗi chuyến chậm ít hơn.
- Đã kiểm tra độc lập (CSV và phân số) trong `tests/test_tsn_live.py` ở mọi năng lực 4–22.

### D4. Phạm vi độ nhạy
- Làm: mức năng lực kỳ suy giảm (4–22) và β.
- Để hướng phát triển: thời lượng thời tiết (3–4 kỳ). Lý do: mã chỉ được kiểm chứng cho đúng 2 kỳ suy giảm; với nhiều kỳ hơn, bộ ứng viên của paper và vét cạn khác nhau.
- Số liệu: `tsn_live/outputs/SENSITIVITY_CAPACITY_E1_E2.csv`, `SENSITIVITY_PROVENANCE.json` (kèm hash mã và dữ liệu).
- Kết quả chính cần nói thẳng trong báo cáo:
  - E-MIT giảm J so với Rate-based lớn nhất ở năng lực 16: 11,5% ở E1 và 71,5% ở E2.
  - E-MIT không phải lúc nào cũng có J thấp nhất. E1: kém Need-based\* ở năng lực 19–22 (0,3% đến 1,0%) và kém Rate-based ở năng lực 5 (0,3%). E2: kém Need-based\* ở năng lực 19 (1,2%).
  - Từ năng lực 18 trở lên, nhu cầu không vượt năng lực nên ba phương pháp gần như nhau.
  - Nguyên nhân: E-MIT chỉ tối ưu có điều kiện theo tổng slot ở Giai đoạn 1 (đúng phạm vi "restricted optimum" của phương pháp).

### D5. Sector áp dụng mô phỏng: ARR
- Sau khi tham khảo cả TMC và ARR, Tung chọn ARR làm sector áp dụng cho mô phỏng TSN (ngày 27/10/2026).
- Ghi chú trong báo cáo: kịch bản 144 chuyến, 5 nhóm luồng là tổng hợp (synthetic), không phải số liệu khai thác thật của sector ARR.
- Tài liệu cũ `code/research/TSN-SECTOR-01/SECTOR_DECISION.md` chưa ghi nhận lần chọn này; cần cập nhật khi tổng hợp hồ sơ.

### D6. Eq.(5) và khoảng cách slot Eq.(8): ghi chú trong báo cáo, bộ lập lịch không đổi
Chỉ là cách trình bày, không đổi mã hay kết quả. Đã sửa ngày 27/10/2026 sau khi xem lại ảnh PDF (xem `docs/TSN_FIDELITY_AUDIT_20261027.md`, mục 4 và 6).
- Eq.(5) (trang 4) tính MIT = max(⌈τ / (2q)⌉, t_sep), khoảng cách tối thiểu giữa hai chuyến liên tiếp. Ảnh trang 4 cho thấy dấu làm tròn **lên**.
- Chính paper không nhất quán về làm tròn này: Hình 2 khớp làm tròn xuống (8 chuyến/giờ cho 3 phút), Bảng 5 khớp làm tròn gần nhất (8 chuyến/giờ cho 4 phút), Bảng 6 in 8 chuyến/giờ cả 3 và 4 phút. Báo cáo nên ghi: MIT chỉ là đại lượng hiển thị, không là đầu vào của lịch.
- Eq.(8) (trang 5) chia kỳ thành q slot, mỗi slot dài τ / q. Bộ lập lịch dùng Eq.(8). Eq.(5) không đi vào lịch bay.
- Với τ = 60 phút, q = 1..5: độ dài slot theo Eq.(8) là 60, 30, 20, 15, 12 phút; MIT theo Eq.(5) (làm tròn lên) là 30, 15, 10, 8, 6 phút. Slot luôn dài hơn MIT, nên hai chuyến vào liên tiếp không bao giờ cách nhau ít hơn MIT.
- Chưa có bảng phân loại cặp tàu bay (Bảng 2) nên t_sep không được dùng; trong khoảng q = 1..5, thành phần đếm (ít nhất 6 phút) lớn hơn t_sep lớn nhất của Bảng 2 (109 giây).
- Lỗi cần ghi nhận: hồ sơ cũ `HUANG_STEP02_DISCREPANCIES.md` và hàm `mit_interval` trong `tsn_sim/scheduler.py` dùng làm tròn xuống (q = 4 cho 7 phút). Hàm này không được gọi trong lịch bay hay kết quả nào; file thuộc tập đóng băng nên không sửa.
- Đính chính các bản nháp trước của mục này: câu "làm tròn gần nhất khớp Bảng 5" là đúng một phần (Bảng 5 khớp), và lần sửa thành "sai" cũng không đúng. Mục này là bản chính xác.

### D7. Dữ liệu tác giả: đã xin, không phản hồi, dùng giả định có ghi rõ
- Tung đã gửi thư xin dữ liệu benchmark gốc của Huang (2019). Không có phản hồi (ghi nhận 28/10/2026).
- Quyết định: phần nào giả định được thì giả định, ghi rõ trong báo cáo. Không dùng cụm "tái lập định lượng Huang" cho phần Bắc Kinh; mô tả là "hiện thực theo phương trình của paper, kiểm chứng nội bộ, chưa khớp số Bảng 5 vì thiếu dữ liệu từng chuyến".
- Lý do: `beijing_emit/docs/DOI_CHIEU_HUANG_2026-10-21.md` ghi rõ chạy trên ca tổng hợp cho Cost 930.942 so với 1.069.118 của paper.

### D8. GVHD: báo cáo một lần khi hoàn thiện
- GVHD chưa xem phần nào (ghi nhận 28/10/2026). Tung sẽ hoàn thiện rồi báo cáo một lần.
- Mọi mục trong hồ sơ này, `acceptance_v1` và `TSN_FIDELITY_AUDIT_20261027.md` là quyết định của người nghiên cứu, chưa qua GVHD. C12 vẫn chỉ cho phép bản nháp trao đổi.

### D9. MIT (Eq.(5)) trong báo cáo: theo đúng paper
- Quyết định của Tung (28/10/2026): trung thực theo paper.
- Báo cáo trình bày MIT đúng công thức in trong paper, làm tròn lên: MIT = max{⌈τ/(2q)⌉, t_sep}. Với τ = 60 phút, q = 1..5 cho 30, 15, 10, 8, 6 phút (thành phần đếm; t_sep không dùng vì chưa có phân loại cặp tàu bay).
- Ghi rõ MIT là đại lượng hiển thị và không đi vào bộ lập lịch; lịch dùng độ dài slot Eq.(8) (60, 30, 20, 15, 12 phút).
- Nêu kèm mâu thuẫn làm tròn của paper (Hình 2, Bảng 5, Bảng 6) và đính chính hồ sơ cũ ghi làm tròn xuống.
- Giao diện web (mục 5) hiển thị MIT đúng như trên, kèm slot Eq.(8). Không đổi bộ lập lịch.

### D10. Chế độ ngoài mạng và mục 5 "Nguồn và chỗ khác paper"
- Ngày 28/10/2026. Mục đích: có đường dự phòng khi trình bày nếu máy chiếu không chạy được Python (kế hoạch 8 tuần, tuần 8).
- Mở `web/index.html` trực tiếp (hoặc máy chủ tắt) thì trang phát lại `web/snapshot.js`: 22 lần giải đầy đủ và 266 lần giải rút gọn, đều do cùng engine tính trước. Trang ghi rõ "số đã tính sẵn, không tính lại", không hiển thị thời gian chạy cũ như thể tính trực tiếp.
- Điều khiển chỉ chọn được mức có sẵn (năng lực 8–20 bước 2 ở β=1; β ∈ {1,10,100,300,1000} ở năng lực 12).
- Test `test_snapshot_is_current_and_equals_live` yêu cầu snapshot trùng tính trực tiếp và đúng `code_sha256` hiện tại; đổi engine thì phải chạy lại `export_snapshot`.
- Mục 5 liệt kê chỗ TSN khác paper, chỗ paper tự mâu thuẫn và phần chưa có. Số ô q=K, q=0 đếm trực tiếp từ kết quả đang xem.
- `code_sha256` định nghĩa lại: băm tên và nội dung 9 module `tsn_sim` mà engine import (liệt kê tường minh trong `HASHED_MODULES`, để cùng giá trị trên mọi bản sao của dự án) và `tsn_live/engine.py`. Mọi số liệu sinh ra phải mang hash này.
- Hai kết quả vét cạn ở năng lực 12 mang dấu băm cũ 8b855c39…: đã duyệt trước khi `engine.py` đổi (chỉ chữ và cách băm). Thay vì duyệt lại 334.084 kế hoạch ×2 (khoảng 45 phút), đã tính lại nghiệm tối ưu đã lưu bằng mã hiện tại (`outputs/ORACLE_RECHECK_20261028.json`, 12/12 khớp). Ghi trong báo cáo nếu dùng hai file này.

### D11. Độ nhạy theo thời lượng sự cố: hoãn
- Quyết định của Tung (28/10/2026): chưa cần. Ưu tiên hoàn thành mô phỏng E-MIT và phần áp dụng cho TSN cho chắc đúng, báo cáo GVHD, nếu còn thời gian thì thêm.
- Nội dung nếu làm: quét độ dài sự cố 1–6 kỳ (có thể thêm kỳ bắt đầu) ở năng lực 12, β = 1, cả E1 và E2; so Cost, L, J của E-MIT, Rate-based, Need-based*. Cần thêm tham số vào `engine.py` (đổi dấu băm, phải tạo lại snapshot và các file có dấu băm) và nên bỏ vét cạn ở số kỳ lớn.
- Trong báo cáo ghi là giới hạn: kết quả chỉ cho sự cố 2 kỳ (120 phút).

## Mã và dữ liệu đã thêm
`tsn_live/` (engine, server, web, make_sensitivity, check_global_optimum, outputs, README), `tests/test_tsn_live.py`, `MO_TSN_LIVE.cmd`. Không sửa `tsn_sim`, `data`, `config`, `results`, bộ benchmark đóng băng (346/346 file đúng hash).
Sinh lại bảng độ nhạy: `python -B -m tsn_live.make_sensitivity` (từ thư mục TSN_SIM). Kiểm tra vét cạn: `python -B -m tsn_live.check_global_optimum --scenario E1 --capacity 12`.

## D12 — Gộp hai web thành một (28/10/2026)

**Quyết định:** một máy chủ, một cổng, một file mở (`MO_WEB_E_MIT.cmd`), theo định hướng V3: khu A Bắc Kinh (kiểm tra mô hình Huang), khu B Tân Sơn Nhất (áp dụng ARR).

**Cách làm:** thư mục mới `emit_site/` chỉ chuyển yêu cầu cho hai handler có sẵn và chèn thanh điều hướng lúc phục vụ. Không sửa `tsn_sim`, `tsn_live/engine.py`, `beijing_emit/{model,solver,verifier,scenarios}.py`; `code_sha256` giữ `137d03e78f0e`; không phải chạy lại oracle.

**Khác trước:** `beijing_emit` được sao vào `TSN_SIM/beijing_emit/` (bỏ ảnh chụp trong `evidence/`, bỏ bản phát lại TSN cũ `web/story/tsn-sim/` vì `tsn_live` đã thay). Bản gốc ở `code/beijing_emit` giữ nguyên. Trong bản sao, ba liên kết "Bản kỹ thuật" đổi từ `/` sang `/lab` vì `/` là trang chủ chung.

**Giới hạn ghi rõ trên trang chủ:** khu A chưa tái lập được các số Bảng 5 của paper (thiếu dữ liệu từng chuyến của tác giả); ca 184 chuyến là dữ liệu tổng hợp dựng theo Bảng 4. Khu B dùng dữ liệu tổng hợp, kết quả mang tính khám phá.

**Cập nhật 28/10 (chặng 1 của giao diện kể chuyện):** theo góp ý của Tùng, trang chủ `/` đổi thành câu chuyện 6 màn bấm "Tiếp" (bài toán → 3 bước của E-MIT → lịch cất cánh → so sánh) trên ví dụ `recovery` 10 chuyến; số liệu lấy trực tiếp từ bộ giải Bắc Kinh qua `/api/run`. Nền sáng/tối chọn bằng nút (máy chiếu cũ), lưu trong trình duyệt. Trang cổng cũ (`portal.css`, `portal.js`) bỏ; báo cáo 3 chương và bản 6 tab chỉ còn là liên kết nhỏ "Hồ sơ kỹ thuật" (`/lab`). Chưa làm: chặng "Chứng minh" và đưa `/tsn/` về cùng giao diện.

**Chặng 2-3 (28/10):** câu chuyện có thêm chặng "Chứng minh" (4 màn): kiểm bằng tay trên ví dụ `hand` (mọi cách chia slot, tổng chi phí thay thế lấy từ bảng DP của pha 1, đối chiếu máy kiểm độc lập); ca biên Hình 6 (`baffle-empty`: E-MIT dừng ở pha 2); đối chiếu Bảng 5 của paper trên ca `huang` (dữ liệu tổng hợp 184 chuyến, hiển thị đúng là chưa khớp: chi phí lệch tới 19%, Rate/Need đổi chỗ so với paper); vét cạn 12 ca TSN từ `ORACLE_*.json` (E-MIT đúng tối ưu ở 5 ca, lệch tối đa 1,2%; có ca cách còn lại gần tối ưu hơn E-MIT). Thêm `/api/oracle` (chỉ đọc). Trang `/tsn/` dùng đúng bảng màu của câu chuyện (test kiểm hai khối màu giống hệt), có nút đổi nền và nút "Chú thích" (mặc định tắt các dòng giải thích), phần mã băm và giới hạn gom vào mục "Hồ sơ kiểm chứng và giới hạn" đóng sẵn; bản mở trực tiếp bằng file vẫn chạy. Ghi nhận: bộ giải Bắc Kinh chỉ cho một lần tính tại một thời điểm (429 khi bận) nên câu chuyện gọi tuần tự và tự thử lại.

**Rà soát của Codex (28/10) và xử lý:** ba lỗi nhãn là thật và đã sửa: hàng "Slot còn lại" ở báo cáo Bắc Kinh ghi "5 (thiếu 2)" nay ghi "3 slot, thiếu 2"; số oracle ở mục giới hạn là J (= chi phí + β·L) chứ không phải chi phí, nay ghi đúng J; nhãn "Đã kiểm chứng" nay là "Đã kiểm tra cho đầu vào này". Trang TSN luôn hiện dòng "kịch bản tổng hợp, không phải dữ liệu vận hành thực tế", ghi chú q ≤ K cạnh bảng hạn ngạch, câu phạm vi và dòng định nghĩa J/L/Need-based* cạnh kết luận (kể cả khi tắt chú thích), và dòng "hình minh hoạ, không phải bản đồ hay quỹ đạo thật" cạnh đồng hồ. Hai ý còn lại của Codex (hai thanh điều hướng chồng nhau; "Chứng minh: Sắp có") đã được xử lý ở các chặng trước. Chữ nhỏ trên biểu đồ chưa sửa hết.

**Chữ dễ đọc khi chiếu (28/10):** sau góp ý chữ nhỏ, trang TSN tăng cỡ chữ bảng lưu lượng, biểu đồ và đồng hồ, chỉnh tỉ lệ hai cột; các màn "Chứng minh" tăng chữ trục và nhãn. Chỉ đổi CSS và hình học vẽ, không đổi số liệu hay mã tính.

**Rà soát Codex vòng 2 (28/10):** thẻ chuyển sang TSN ghi "kịch bản tổng hợp mô phỏng sector ARR"; tiêu đề màn 7 thêm "theo chi phí pha 1"; màn 8 nói "tập ứng viên của thuật toán rỗng" và "không có nghĩa bài toán vô nghiệm"; màn 9 ghi "so sánh tham khảo giữa hai bộ dữ liệu khác nhau, chưa thể kết luận sai số tái lập" và nêu công thức độ lệch (lấy phương pháp lệch nhiều nhất) trong Chi tiết; màn 10 có nút "Xem bảng số 12 ca" (J tối ưu, J E-MIT, J cách còn lại, số kế hoạch, tiêu chí); nhãn "Đã kiểm tra cho đầu vào này" có nút sang tab Kiểm chứng; trang TSN giữ hai dòng chú giải ngắn (vạch đặc/rỗng, vạch đứt) kể cả khi chú thích tắt. Chưa làm: kiểm bằng máy chiếu thật, giải thích CTOT/slot ở lần đầu.

**Chặng "Tái lập Huang" (28/10):** theo yêu cầu của Tùng, S06 được đưa lên thành chuỗi mô phỏng trong câu chuyện: E-MIT → tái lập mô hình mô phỏng của Huang → áp dụng TSN. Câu chuyện nay có bìa + 12 màn, 6 chặng. Chặng mới gồm: (1) đầu vào Bảng 4 (số chuyến đến theo giờ và hành lang so với năng lực 24/28/48), (2) chạy ca 184 chuyến theo từng giờ cho ba phương pháp (nút Chạy/Dừng/Giờ tiếp; chi phí tích lũy cộng từ chi phí từng chuyến theo giờ cất cánh, test kiểm tổng khớp chi phí bộ giải), (3) đối chiếu Bảng 5 (chuyển từ chặng Chứng minh sang). Vét cạn 12 ca TSN chuyển sang chặng Tân Sơn Nhất. Màn 3 có nút mở S06 đầy đủ (`/lab#paper-run`, tự chạy). Không đổi mô hình hay bộ giải. Bỏ mọi câu nhắc việc xin dữ liệu tác giả khỏi web (theo ý Tùng); số liệu từng chuyến vẫn ghi là tổng hợp vì bài báo không công bố.

**Chặng Tân Sơn Nhất làm điểm nhấn của nhóm (28/10):** theo ý Tùng, phần áp dụng E-MIT cho TSN được kể cùng quy trình với Huang. Câu chuyện nay có bìa + 17 màn; chặng TSN gồm 6 màn: giữ/đổi so với Huang (5 chỗ đổi cho hợp thực tế đều lấy từ danh sách giới hạn của engine), kịch bản 144 chuyến, chạy theo kỳ cho ba phương pháp (nút Chạy/Dừng/Kỳ tiếp; tổng chi phí theo kỳ khớp Cost_ctl của engine, có test), kết quả và cái giá (cấu hình mặc định E1, năng lực 12: chi phí chờ −4,6%, L 25→57; các giới hạn luôn hiện trên màn), độ nhạy theo 19 mức năng lực × E1/E2 (38 cấu hình: E-MIT thấp hơn ở 30, bằng ở 2, cao hơn ở 6, tối đa +1,2%), vét cạn 12 ca. Mới: `/api/sensitivity` (chỉ đọc bảng đã lưu, không tính lại). Không sửa `engine.py` hay `tsn_sim`. Sửa lỗi nhỏ phát hiện khi viết: kỳ hết hàng chờ của engine đếm từ 0, hình ghi +1.

**Trang S06 cùng phong cách câu chuyện (28/10):** theo ý Tùng, báo cáo nộp là nơi để công thức, web chỉ cần trực quan; S06 đồng bộ với phần còn lại. Thêm trang `/s06` (`emit_site/web/s06.html`, `story/s06.js`, `story/s06.css`) dùng `theme.css` và khoá nền sáng/tối chung `emit-theme`, màu phương pháp như câu chuyện (E-MIT xanh dương, Rate cam, Need xanh lá; bản lab cũ dùng xanh ngọc/xanh/hổ phách). Tự chạy thí nghiệm chính khi mở; Hình 9 (11 ca) và Hình 10 (4 ca) chạy khi bấm. Chạy qua `/api/huang/*` có sẵn của Beijing, không đổi lõi. Mỗi nhóm có biểu đồ theo chỉ tiêu, biểu đồ chênh lệch % của E-MIT so với cách đối chứng tốt hơn, và luôn nói cả hai mặt: chi phí chờ thấp hơn khoảng 0,7–1,4% nhưng biến động quota L cao hơn nhiều. Ca E-MIT chạm giới hạn tài nguyên (4 và 5 kỳ) là khoảng trống có chú thích, không phải số 0; ca 3 kỳ ghi rõ chưa đủ chứng cứ kiểm chứng. Tính toán hiển thị nằm trong `derive.js` (`s06*`), có test với dữ liệu thật của bộ giải. Vét cạn S06 gốc: E-MIT lệch 252,4 trên J tối ưu 930.972 (0,027%), không đạt tối ưu toàn tập. Bản lab cũ `/lab#paper` giữ làm hồ sơ kỹ thuật, thêm liên kết sang trang mới. Nút trong câu chuyện (màn so sánh Bảng 5) trỏ tới `/s06`.

**Một giao diện thống nhất (28/10):** Tùng thấy web rối và chưa ăn khớp (4 kiểu giao diện cho cùng một web, `/tsn/` dày đặc, nhiều lối vào) và cho toàn quyền cải thiện. Đã làm: (1) một thanh trên chung gồm logo, 6 chặng và nút đổi nền cho câu chuyện, `/s06`, `/tsn/` (`emit_site/web/topbar.css`; trang `/tsn/` chép nguyên khối vì phải chạy khi mở file, test kiểm hai bản giống hệt); bấm một chặng ở trang khác về đúng chặng trong câu chuyện bằng `/#act-k`; `/lab` và `/story` cũ chỉ có nền tối nên dùng bản tối của cùng thanh (`nav.js`, `nav.css`) và bỏ phần thương hiệu trùng của chúng. (2) `/tsn/` gọn: radar và thanh thời gian là hình chính, bên phải 6 tab (Kết quả, Chi phí, Slot, Cách chia, Độ nhạy, Kiểm chứng) mỗi lúc chỉ hiện một tab; nút chọn phương pháp chuyển lên đầu thẻ radar; bảng chậm vượt gấp lại; nhãn cuối đường không còn chồng nhau. (3) Công thức suy dẫn bỏ khỏi web (để ở báo cáo và slide): dòng J = chi phí + β·L = … ở Giai đoạn 3, `Eq.(8)`, `q ≤ K` ở màn câu chuyện, đơn vị `α·Cost + β·L`; câu giới hạn `q ≤ K` ở tab Cách chia của `/tsn/` giữ lại vì là điều kiện đúng-sai của mô hình. Không đổi `engine.py`, `tsn_sim`, lõi Beijing; hash code vẫn 137d03e78f0e.

**Chế độ ngoài mạng:** chỉ trang TSN (mở file trực tiếp, số đã tính sẵn). Câu chuyện và khu Bắc Kinh cần máy chủ Python.

**Kiểm:** 12 test TSN, 12 test cổng chung (`tests/test_emit_site.py`), 11 test câu chuyện (`tests/test_emit_story.py`), 140 test Bắc Kinh ở vị trí mới. Bộ đóng băng: 345/346 file đúng hash; file còn lại là `README.md` gốc, chỉ khác ở dòng chỉ dẫn mở web ở đầu (đã kiểm: bỏ hai dòng đầu thì khớp hash).
