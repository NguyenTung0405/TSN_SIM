# tsn_live: mô phỏng TSN tính trực tiếp

Màn hình web cho phần TSN của E-MIT. Mỗi lần bấm "Tính lại", đổi kịch bản, đổi năng lực hay đổi β,
máy chủ Python gọi lại đúng bộ giải đã kiểm chứng (`tsn_sim`) và trả số mới. Web chỉ vẽ.

## Chạy
- Windows: nhấp đúp `MO_TSN_LIVE.cmd` (ở thư mục TSN_SIM). Trình duyệt tự mở; giữ cửa sổ lệnh đang chạy.
- Thủ công: `python -B -m tsn_live.server --open` chạy từ thư mục TSN_SIM. Dừng bằng Ctrl+C.
- Kiểm tra nhanh không mở web: `python -B -m tsn_live.server --check`.
- Chế độ ngoài mạng (dự phòng khi trình bày): mở thẳng `web/index.html` (địa chỉ `file://`) hoặc khi máy chủ tắt.
  Trang phát lại `web/snapshot.js`, gồm các lần giải đã tính sẵn bằng cùng bộ giải. Không tính lại gì cả.
  Huy hiệu ghi "Ngoài mạng · số đã tính sẵn", chân trang ghi `SNAPSHOT_REPLAY`.
  Chỉ chọn được: năng lực 8–20 (bước 2) ở β = 1; β ∈ {1, 10, 100, 300, 1000} ở năng lực 12. Giá trị khác được kéo về mức gần nhất có sẵn.
- Tạo lại snapshot sau khi đổi engine: `python -B -m tsn_live.export_snapshot` (chạy lại cho cùng byte).

## Dùng khi trình bày
1. Mục 1: bấm Chạy, hoặc kéo thanh thời gian; bấm một vạch trên bảng slot để xem chuyến dùng slot đó.
2. Đổi "Năng lực kỳ 3-4" để thấy hàng chờ và kết luận ở mục 3 đổi theo (mỗi lần giải khoảng 0,2 giây).
3. Mục 4: "Quét năng lực" và "Quét β" chạy hàng chục lần giải thật, có bảng số và tải CSV cho báo cáo.
4. Mục 5: những chỗ TSN khác paper, những chỗ paper tự mâu thuẫn, những thứ chưa có. Số trong bảng đếm trực tiếp từ kết quả đang xem.

## Cái gì là thật, cái gì không
- Số trong web: tính lại ở lần gọi đó (trừ chế độ ngoài mạng, xem trên). Ô trạng thái ghi "cấu hình gốc" khi trùng bản đóng băng (12 slot, β = 1).
- Ca gốc khớp bản đóng băng ở cả 8 ô (E1/E2 x 4 phương pháp): xem `tests/test_tsn_live.py`.
- Bộ tính độc lập trong test (chỉ dùng CSV và phân số) khớp engine ở mọi năng lực 4-22.
- Duy nhất một đại lượng do trình duyệt tự tính: chi phí chờ tích lũy theo thời gian
  (đơn giá x số phút chờ của từng chuyến, lấy từ chính bản ghi máy chủ trả về). Tổng cuối bằng Cost của solver.
- MIT ở Eq.(5) chỉ để hiển thị, in đúng công thức của paper (làm tròn lên). Lịch bay dùng slot Eq.(8), không dùng MIT.
- Dữ liệu vẫn là tổng hợp (144 chuyến, 5 nhóm trừu tượng); chi phí theo Bảng 3 của bài báo; không phải CTOT hay năng lực công bố của TSN.
- Mã nguồn có `code_sha256` = băm 9 module `tsn_sim` mà engine import (danh sách `HASHED_MODULES` trong `engine.py`) và chính `engine.py` (tên file và nội dung).
  Đổi một trong các file đó thì mọi số liệu sinh ra trước đó cần tạo lại.

## Kiểm tra đáy tối ưu (vét cạn)
`python -B -m tsn_live.check_global_optimum --scenario E1 --capacity 12 --workers 2`
Duyệt mọi kế hoạch chia hợp lệ (ở năng lực 12 là 334.084 kế hoạch), chấm bằng chính bộ lập lịch và chỉ tiêu của `tsn_sim`.
Việc này kiểm cách TÌM kế hoạch của E-MIT, không kiểm cách TÍNH. Kết quả nằm ở `outputs/ORACLE_*.json`.
Ở năng lực 12 chạy khá lâu (khoảng 22 phút mỗi ca trên máy 2 nhân; cả bộ 12 ca khoảng 1,5 giờ); các năng lực lớn chạy trong vài giây.
Vì mỗi file ghi `code_sha256`, đổi `engine.py` dù chỉ một dòng chữ cũng làm các dấu băm lệch. `outputs/ORACLE_RECHECK_20261028.json` ghi lần tính lại (không duyệt lại) nghiệm tối ưu đã lưu bằng mã hiện tại: 12/12 khớp. Hai file năng lực 12 vẫn mang dấu băm cũ (8b855c39…) vì đã duyệt trước khi `engine.py` đổi chữ và cách băm; bộ lập lịch `tsn_sim` không đổi.

## Không sửa gì ở dự án cũ
Thư mục này chỉ thêm `tsn_live/`, `tests/test_tsn_live.py`, `MO_TSN_LIVE.cmd`.
`tsn_sim`, `data`, `config`, `results`, bộ benchmark đóng băng giữ nguyên.

## Kiểm thử
`python -B -m unittest tests.test_tsn_live -v` (khoảng 6 giây).

## API (chỉ 127.0.0.1)
- `GET /api/meta`
- `GET /api/solve?scenario=E1|E2&capacity=4..22&alpha=1&beta=1`

## Bảng độ nhạy cho báo cáo
`python -B -m tsn_live.make_sensitivity` sinh `outputs/SENSITIVITY_CAPACITY_E1_E2.csv`, `outputs/SENSITIVITY_BETA_E1_E2.csv` và `outputs/SENSITIVITY_PROVENANCE.json` (kèm hash mã và dữ liệu).
Mỗi dòng là một lần giải thật, không có dấu thời gian nên chạy lại cho cùng byte.
Chỉ tiêu "chậm vượt so với bình thường" thay AF: xem `docs/DECISIONS_20261027_TSN_LIVE.md` (D3).
