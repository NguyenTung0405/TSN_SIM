# TSN_SIM — KẾT QUẢ TÍCH HỢP COST KÉP, THỬ NGHIỆM E1

**Kiểm tra tiếp nối:** xem
[TSN_R1_R6_VERIFICATION_REPORT.md](TSN_R1_R6_VERIFICATION_REPORT.md) và
results/research_trial/verification/R1_R6_VERIFICATION.json. Ca chính 1:1
được kiểm tra lại; phần sửa mã chỉ đồng bộ cấu hình J/L, kiểm tra trạng thái
hợp đồng ở ca nhạy và chặn chi phí đầy đủ khi có chuyến ngoài cohort bị
censor. Không thay đổi dữ liệu, hệ số hay trọng số của hợp đồng hiện hành.

Ngày: 26/10/2026. **Mọi con số dưới đây là `EXPLORATORY_MODEL_DIAGNOSTIC_NOT_FINAL_RESEARCH_RESULT`**, không phải kết quả đánh giá hiệu quả cuối cùng của E-MIT; chưa có Rate-based hay Need-based* để đối chứng, cũng chưa chốt chi tiết R2/R3 proxy.

## 1. Kiểm tra mã nguồn và input

- **Bản sao TSN_SIM** độc lập, **S06 không chỉnh sửa hoặc import**.
- 4 nguồn bất biến: `config/scenario.json`, `data/groups.csv`, `data/capacity_by_period.csv`, `data/flights_E1_timing_provisional_144.csv`. Chương trình `load_inputs` đối chiếu SHA256 như Step 01.
- Chính sách R1: 144 yêu cầu `a_f` hiện có; dữ liệu tổng hợp, không lấy từ lịch bay thực tế.
- Chi phí B của R2: 128 A320 kinh tế M-proxy và 16 ATR72 kinh tế L-proxy; 150/30 khách thường; tuyệt đối không nhầm kinh tế với wake category.
- Cohort R3: 113 ID cố định, gồm 108 chuyến có `a_f>=120` và 5 chuyến pre-onset chờ slot tới 120; 31 ID khác chỉ tính vào Cost_all. `Cost_ctl_proxy` được dùng tối ưu; `Cost_all` chỉ được báo bổ sung. Danh sách ID đã lưu trước khi chạy tối ưu.
- L theo Eq.12 có 2 hiệu ứng: suy giảm (kỳ 3→4) và phục hồi (kỳ 4→5), không cộng onset (kỳ 2→3). Trọng số chính alpha=1, beta=1.

## 2. Một lần chạy E1 với tổng quota pha 1 được giữ nguyên

**Pha 1 (tổng quota hai kỳ suy giảm):** G1=6, G2=6, G3=5, G4=3, G5=4; tổng 24.

**Pha 3 (quota từng kỳ; dùng đúng candidate pha 2):**

| Nhóm | Kỳ 3 — quota | Kỳ 4 — quota | K thông thường | L từng nhóm |
|---|---:|---:|---:|---:|
| G1 | 4 | 2 | 5 | 13 |
| G2 | 4 | 2 | 5 | 13 |
| G3 | 0 | 5 | 5 | 25 |
| G4 | 1 | 2 | 4 | 5 |
| G5 | 3 | 1 | 4 | 13 |
| **Tổng** | **12** | **12** | **23** | **69** |

*L theo Eq.12, dùng quota kỳ đầu phục hồi trở lại K thông thường.*

**Cảnh báo thực tiễn:** q_G3=0 trong kỳ 3. Đây là hệ quả có thể kiểm tra từ dữ liệu và trọng số giả định, **không chứng minh một phương án điều tiết khai thác thực tế là phù hợp**. Không âm thầm thêm quota tối thiểu hoặc sửa công thức để loại bỏ trường hợp này; nếu cần ràng buộc công bằng, phải đưa thành ca mở rộng có ghi rõ.

## 3. R3 — so sánh hai lớp Cost và ca all-normal cùng E1

| Chỉ số | E1 quota E-MIT thăm dò | Cùng 144 a_f, năng lực luôn 23 | Chênh E1 − normal |
|---|---:|---:|---:|
| `Cost_ctl_proxy` (113 chuyến) | 378280.70 | 115684.10 | +262596.60 |
| `Cost_all_144` | 408456.07 | 145859.47 | +262596.60 |
| `TD_ctl` (phút) | 2556.5 | 780.5 | +1776.0 |
| `TD_all` (phút) | 2760.0 | 984.0 | +1776.0 |
| `AF_ctl` | 113/113 | 113/113 | 0 |
| `AF_all` | 144/144 | 144/144 | 0 |
| `L` (quota bình ổn có phục hồi) | 69 | không so sánh | — |
| `J=Cost_ctl+L` | **378349.7** | không so sánh | — |

Các số được làm tròn khi **hiển thị**, file JSON giữ biểu diễn nguồn. **Không suy từ chênh lệch E1−normal rằng E-MIT tốt hơn/ kém hơn đối chứng**: điều này chỉ cho thấy ảnh hưởng năng lực giảm trên một phương án quota do E-MIT sinh ra. All-normal là ca chẩn đoán, không phải Rate-based / Need-based*. Tất cả 144 chuyến hoàn tất trong horizon; nếu có `CENSORED`, cả hai Cost đầy đủ đều không khả dụng.

Tồn đọng cuối kỳ 4 (hết suy giảm): 17 chuyến (bao gồm tồn đọng do slot có từ trước), và về 0 ở cuối kỳ 9 (đếm từ 1). Chỉ số L KHÔNG đồng nghĩa thời gian xóa backlog.

## 4. R5 — thử độ nhạy β (đề xuất TSN, không gán cho paper)

| α | β | Cost_ctl_proxy | L | J | G3 kỳ 3 → kỳ 4 |
|---:|---:|---:|---:|---:|---|
| 1 | 0 | 378280.70 | 69 | 378280.70 | 0 → 5 |
| **1** | **1** | **378280.70** | **69** | **378349.70** | **0 → 5** |
| 1 | 100 | 378280.70 | 69 | 385180.70 | 0 → 5 |
| 1 | 1000 | 384393.10 | 27 | 411393.10 | 3 → 2 |

Sự khác biệt ở β=1000 cho thấy **thang chi phí lớn hơn L nhiều**, không có bằng chứng β=1 cân bằng hai mục tiêu; ca chính vẫn phải bám mô tả Eq.14 của Huang, còn trọng số khác là phép thử bổ sung.

## 5. Những gì mã đã kiểm tra được — và chưa

**Đã kiểm tra:** lịch yêu cầu bất biến 144; frozen cohort=113; Cost ctl/all cùng Eq.9–11; kiểm thử censored; L Eq.12 gồm bước phục hồi; `J=Cost_ctl+L`; ràng buộc sector 12/kỳ, cap nhóm, ngân sách G4+G5; các chuyến không mất/đếm trùng; đối chiếu Cost trong stage3 và Cost tính lại từ toàn bộ scheduler; chương trình có cùng dữ liệu a_f trong all-normal và E1.

**Chưa thể kết luận:** lợi ích E-MIT so với Rate-based/Need-based* (chưa triển khai Bước 3); tính đúng của bộ `F_ctl_proxy=113` nếu cần tái hiện chính xác động T_fc của Huang; tỷ trọng/cách rải 16 ATR72 có đại diện khai thác hay không; độ chính xác của chi phí H/M/L khi ánh xạ sang loại vật lý; phân cách MIT theo cặp và CTOT/ETOT thực tế; tối ưu toàn cục của hàm (6).

## 6. Điều kiện để chuyển sang nghiên cứu so sánh

1. Người nghiên cứu xác nhận cách rải 16 ATR72 và tỷ trọng 128/16; hoặc chọn quy tắc phân tầng cân bằng theo nhóm/kỳ để tránh thiên lệch giữa G3/G4.
2. Người nghiên cứu xác nhận tập Cost điều tiết cố định `TSN_FIXED_ONSET_CARRY_IN_V1` là **proxy có chú thích** hoặc chọn cách xác định F_ctl theo dynamic T_fc rồi kiểm tra độ nhạy.
3. Xây dựng Rate-based và Need-based* đúng định nghĩa nguồn / phương pháp đối chứng, dùng chung 144 `a_f`, chi phí, tập cố định, cap, scheduler và cùng khoảng quan sát. Không so sánh với E0 có lịch yêu cầu khác.
4. Trình bày Cost_ctl, Cost_all, TD, L, backlog, hồi phục, censored, dữ liệu giả định, giới hạn Eq5 và Eq8 và sự khác biệt q<=K so với bản in Eq7.

Tệp kết quả máy: `results/research_trial/TSN_R3_E1_DIAGNOSTIC.json`, `TSN_BETA_SENSITIVITY_DIAGNOSTIC.json`, `E1_cost_scope_comparison_exploratory.csv`, `E1_flight_costs_exploratory.csv`, `E1_group_period_quotas_exploratory.csv`.
