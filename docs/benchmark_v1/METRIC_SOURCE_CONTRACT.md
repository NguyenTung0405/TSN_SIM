# Hợp đồng nguồn dữ liệu của web TSN frozen replay

**EXPLORATORY_NOT_FINAL — chỉ dùng DRAFT trao đổi GVHD.**

Benchmark: `TSN_SIM_BENCHMARK_V1_CONDITIONAL_20261027`. Web chỉ đọc sáu
trường hợp tham chiếu E1 balanced V2/E2 × ba phương pháp, alpha=beta=1.
Không chạy optimizer, scheduler, sinh request hoặc tính lại chỉ số khoa học.

## Nguồn và phép ánh xạ

Nguồn chính là [REPORT_DATA_EXPLORATORY.json](../../results/report_package_v1/REPORT_DATA_EXPLORATORY.json),
SHA256 `7ad116b58a246ff6ea7fb05cc9c9e3465a3c34cc41fbbce4b1d885e74822ae65`.
Exporter [export_frozen.py](../../presentation_v1/export_frozen.py) sao nguyên
các hàng nguồn, giữ `source_file`, `source_sha256`, `source_pointer` và
`objective_signature`. Đối chiếu toàn bộ hàng là một phần của 13 kiểm thử exporter.

| Nội dung hiển thị | Trường payload / bảng nguồn | Đơn vị, phạm vi và cách đọc |
| --- | --- | --- |
| Demand, quota, actual admitted, backlog | `group_periods` ← B02 GROUP_PERIODS | `new_demand`, `quota`, `admitted`, `backlog_begin`, `backlog_end`; chuyến/nhóm/kỳ; 60 hàng mỗi trường hợp. |
| Khoảng slot | B02 `slot_span_min` | Phút, Eq. (8); null khi q=0 được hiển thị N/A. Không phải MIT Eq. (5). |
| Tổng sector của kỳ | `sector_periods` ← reference case trong report JSON | Demand, q, n, backlog và capacity lấy nguyên nguồn; không cộng lại từ số đã làm tròn trên giao diện. |
| Cost_ctl / Cost_all | `metrics` ← B01 COMPARISON | `paper_cost_units`, không VND/USD. Cost_ctl trên fixed113 E1/fixed112 E2; Cost_all trên 144 chuyến. |
| TD, delay trung bình/lớn nhất, AF, unfinished | B01 | `TD_all_min`, `TD_ctl_min`, `mean_all_min`, `max_delay_all_min`, `AF_ctl_count`, `AF_all_count`, `unfinished_count`. Delay tính phút; AF là số chuyến delay>0, không số mới bị ảnh hưởng do suy giảm. |
| L | B01 `L` | quota²; biến động theo thời gian, gồm bước phục hồi đầu; không chỉ số công bằng giữa nhóm. |
| J | B01 `J`, `alpha`, `beta`, `objective_signature` | Điểm mô hình hỗn hợp theo Cost_ctl+L ở ca chính. Chỉ so khi cùng scenario/cohort/cost/weights/công thức. Không xếp hạng J xuyên E1/E2 hoặc các beta. |
| Chỉ số toàn bộ từng nhóm | `groups` ← B03 FAIRNESS_GROUPS | N_all/N_ctl, TD_all, Cost_all, mean/max delay, max end-period backlog, phút q=0, quota utilization degraded. Đây là mô tả, không chứng minh công bằng. |
| Hồi phục A | `recovery` ← B05 RECOVERY | `first_zero_backlog_end_boundary_min` và `first_zero_duration_from_restore_min`; biên thời gian và khoảng cách từ phút 240. |
| Hồi phục B | B05 | `sustained_excess_clear_boundary_min`, `excess_recovery_duration_min`; excess so cùng all-normal, bền vững tới horizon quan sát. Không thay A hoặc Eq. (4) của Huang. |
| Hồi phục nhóm | `group_recovery` ← B06 GROUP_RECOVERY | Giữ trong payload để truy vết; không giả định hai định nghĩa trùng nhau. |
| Mức sử dụng quota/sector | `utilization` ← B08 UTILIZATION_WINDOWS | FULL_HORIZON, DEGRADED, RECOVERY; tử số, mẫu số và tỷ lệ đều sao nguồn. Null không đổi thành 0%. |
| Cấu hình E1/E2 | `scenario_definitions` ← hợp đồng V2/E2 và hàng nguồn | D=(4,4,4,3,3)/(5,5,5,2,1), caps=(5,5,5,4,4), capacity 23/12, roster 128/16 và cohort 113/112. Không có ô sửa input. |
| G4/G5 quota=0 trong E2 | E2/E-MIT, B02/B03 | 120 phút q=0; max delay 134/88 phút; không đổi q=0 thành demand=0 hoặc cost=0. |
| Tổng pha 1 | `stage1_totals` ← reference case | Giữ bằng chứng nguồn; web không chạy lại DP hoặc diễn giải là global optimum. |

Các source hashes audit/scientific cùng đường dẫn được hiển thị ở mục
“Nguồn & tính toàn vẹn”. Source pointer của mỗi hàng vẫn có trong payload;
mục “Truy vết chỉ số” cho xem pointer của chỉ số toàn bộ trường hợp.

## Các phép tính chỉ phục vụ trình bày

Frontend chọn đúng trường hợp, lọc/sắp thứ tự nhóm và kỳ, định dạng số theo
`vi-VN`, nhân tỷ lệ nguồn với 100 để hiển thị phần trăm và đặt tọa độ SVG.
Không suy delay từ quota, không tính Cost/L/J từ lịch, không tái dựng admission.
Chỉ số toàn chân trời không đổi khi chọn kỳ; các card D/q/n/B đổi theo kỳ.
Đường nối biểu đồ nối quan sát rời rạc; từng nhóm có thang dọc riêng.

## Khóa và kiểm tra lỗi

`frozen-data.js` là UTF-8/LF với wrapper chính xác `export default <JSON>;`.
SHA256: `65a8f023d1eda3def237b15e47e5eaf736dbe75d708693236541f05075892715`.
`snapshot-info.js` chứa hash mong đợi và nguồn benchmark. Lý do dùng .js:
nhánh static hiện hữu hỗ trợ MIME JavaScript, không có MIME JSON.

Trình duyệt dùng WebCrypto kiểm tra bytes nhận được rồi JSON.parse wrapper;
không eval dữ liệu. Thiếu file, sai hash/schema hoặc thiếu WebCrypto thì ẩn
dashboard và báo lỗi. Hash xác nhận tính toàn vẹn theo manifest cục bộ,
không phải chữ ký phê duyệt hoặc chứng nhận đúng đắn khoa học.

Exporter kiểm tra đủ 346 hash trước/sau xuất; hai lần xuất cùng nguồn phải
giống bytes. [WEB_FROZEN_SMOKE.json](verification/WEB_FROZEN_SMOKE.json)
kiểm tra actual payload với sáu trường hợp, 360 hàng và 144 cách render.
Không có kết quả mô phỏng khoa học mới trong thao tác xuất/hiển thị này.
