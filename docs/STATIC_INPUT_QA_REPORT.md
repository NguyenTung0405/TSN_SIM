# TSN_SIM — Báo cáo kiểm tra đầu vào Bước 1

**Trạng thái kiểm tra:** `PASS_STATIC_CORE_TIMING_REVIEW_PENDING`.

## Kiểm tra đã thực hiện

- Đủ **144 mã chuyến khác nhau**, chỉ đến VVTS, năm nhóm G1–G5.
- Mỗi kỳ 0–7 có đúng **18 chuyến mới**; mỗi nhóm lần lượt **4–4–4–3–3** chuyến; kỳ 8–11 không có chuyến mới.
- Tổng theo nhóm: **32–32–32–24–24**; không rơi khỏi cửa sổ [0,480) và không nhầm biên kỳ.
- Năng lực theo các kỳ **[23,23,12,12,23,23,23,23,23,23,23,23]**; đúng 60 phút/kỳ, liên tục 12 kỳ.
- Giới hạn G1–G5 **[5,5,5,4,4]**, B45=8, G4=G5=4, tỷ lệ rho=0.5.
- Kiểm tra lại 144 thời điểm bằng công thức tổng hợp đã công bố; không trùng timestamp và đúng period ID.
- Thư viện STAR tham khảo có 18 thủ tục và 5 STAR đại diện được chọn là thành viên hợp lệ của thư viện theo group; **không phê duyệt hoạt động đồng thời thực tế**.
- Các trường ETOT/CTOT/tau/cost/aircraft/wake **không nằm trong tập input**.
- Kiểm thử bộ validator: thành công với dữ liệu chuẩn, phát hiện được trường hợp mã trùng, sai kỳ, thiếu đồng nhất B45, sai nhu cầu và đổi giờ trái công thức.

## Kết luận giới hạn

**Đủ điều kiện chuyển sang Bước 2 ở mức kiểm thử kỹ thuật trên dữ liệu tổng hợp**; chưa thể tuyên bố đã hoàn chỉnh bộ dữ liệu học thuật để so sánh Cost/L/J. Cần duyệt quy tắc thời điểm `a_f` trước khi khóa thực nghiệm chính và cần khóa version scheduler/metric trong TSN_SIM. Đầu ra của E-MIT chưa được tính, không có kết luận hiệu quả.

## Các con số không được coi là kết quả mô phỏng

Nhu cầu vượt năng lực tổng theo số học **6 chuyến** ở mỗi kỳ suy giảm (`18 - 12`), tức **12 suất thiếu qua hai kỳ** nếu bỏ qua tồn đầu kỳ và lịch. Đây **không phải** backlog hay mức chậm tính từ một chương trình. Tồn đọng thực tế mô hình cần bộ lập lịch và số `n_(i,j)`.

## Độc lập dự án

Tệp và kiểm thử được tạo trong `TSN_SIM/` mới. Không đổi file gốc S06 hoặc `TSN_DATA_01_v0_2`; bản nguồn và SHA-256 ở `docs/INPUT_SOURCE_MANIFEST.json`.
