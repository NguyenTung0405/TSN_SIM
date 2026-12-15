# Chốt hợp đồng đầu vào TSN_SIM trước khi lập trình E-MIT

## Mục tiêu Bước 1

Xác nhận số chuyến, nhóm, năng lực, nhu cầu, mốc thời gian và quy tắc tạo yêu cầu đầu vào. Không suy diễn thành kết quả nghiên cứu. `scenario.json` là nguồn tham số số; các bảng CSV là hồ sơ đầu vào được kiểm tra. Chỉ các tham số gắn `USER_APPROVED_SYNTHETIC` mới được coi là đã chốt khoa học.

## Các ràng buộc bắt buộc cho bước 2

- `j` từ 0 đến 11; kỳ `[60j,60(j+1))` phút. Nhu cầu mới chỉ có `j=0..7`. Tàu bay đúng biên kỳ nằm ở kỳ sau.
- Mọi chuyến có yêu cầu đến tại `a_f`; phương pháp trả về quota `q_(i,j)` và lịch `s_f >= a_f`; `n_(i,j)` là số thực sự được tiếp nhận trong kỳ, không phải quota.
- `0 <= n_(i,j) <= q_(i,j) <= K_i` và `sum_i q_(i,j) <= C_j`; riêng G4/G5 `q_(4,j)+q_(5,j)<=8`. Giới hạn nhóm danh nghĩa không giảm khi C_j giảm; không tự chuyển suất thừa G4/G5 ở ca đầu.
- Bảo toàn hàng chờ theo nhóm `B_(i,j) = B_(i,j-1) + D_(i,j) - n_(i,j)`, `B_(i,-1)=0`. Chuyến chưa được phục vụ sau `t=720` phải báo `CENSORED`, không được tự động xóa.
- Sử dụng **một** bộ input và lịch yêu cầu cho mọi phương pháp, không tạo ngẫu nhiên lại khác nhau giữa thuật toán.
- Nếu không có mô hình Cost/L/J đủ căn cứ, chỉ báo TD/AF/backlog có tên và đơn vị; không tự điền Cost hoặc J bằng số 0. Phiên bản đầu cần ưu tiên kiểm thử tính đúng đắn n/q và lịch.
- Không được tự đặt MIT bằng `60/q` nếu bộ quy tắc lịch của Huang/S06 không quy định như vậy. Cần ghi rõ cách đặt slot, biên kỳ, và ổn định L để so sánh công bằng trước khi báo cáo kết quả.

## Những việc cần quyết định/kiểm chứng trước khi tuyên bố kết quả nghiên cứu

- Kiểm tra/tuyên bố rõ quy tắc sinh `a_f` của 144 chuyến (đang PROVISIONAL), và tạo E0 test riêng đã thỏa MIT để kiểm tra lịch không tạo chậm không cần thiết.
- Xác nhận phiên bản quy tắc E-MIT ba pha từ Huang, thuật toán đối chứng Rate-based và Need-based*; sử dụng chung điều kiện đầu vào và cùng bộ lập lịch.
- Chốt cách tính Cost, L (gồm/không gồm pha hồi phục) và J trước khi báo cáo so sánh; không kết luận phương pháp tốt hơn bằng một hàm tự tạo không truy vết.
- Bộ đo phụ thuộc CTOT (sân bay khởi hành, thời gian bay, thông báo) chỉ triển khai sau khi mô hình phân bổ chạy ổn định.
- Các file `references/` chỉ chứa dữ liệu AIP và tuyến ứng viên tham chiếu; không phải điểm chuyển giao ATS hoặc slot được phê duyệt.

## Khoanh vùng mã nguồn

Thiết kế độc lập `TSN_SIM/src/` và `TSN_SIM/results/` trong giai đoạn sau. Không tạo import từ S06, không đụng `S06`, không ghi file vào chương trình tham chiếu. Bước 1 chưa chứa mã thuật toán E-MIT hoặc dữ liệu kết quả.
