# TSN_SIM — kiểm tra tiếp nối R1–R6, ngày 26/10/2026

**Trạng thái:** PASS về thực thi và kiểm chứng kỹ thuật.
**Phân loại:** EXPLORATORY_MODEL_DIAGNOSTIC_NOT_FINAL_RESEARCH_RESULT.
**Chưa nghiệm thu kết quả nghiên cứu chính thức.**

Thư mục được kiểm tra là TSN_SIM_Codex_FULL/TSN_SIM trong /code.
Đã đọc hồ sơ được yêu cầu, hợp đồng JSON, mã nguồn và PDF Huang gốc,
đặc biệt trang in 3–9, Eqs. (1)–(14), Algorithms 1–2, Figures 4 và 7.
Không truy cập/import/sao chép mã S06; không bổ sung baseline, GUI,
ETOT/CTOT hoặc đường bay. Scheduler và bộ giải ba pha đã đúng được giữ lại.

## 1. Lệnh và kết quả kiểm chứng

Chạy từ TSN_SIM_Codex_FULL/TSN_SIM:

```powershell
python -B tests/validate_inputs.py --root .
python -B -m unittest discover -s tests -p 'test_*.py' -v
python -B -m tsn_sim.research_trial --root .
python -B -m tsn_sim.research_sensitivity --root .
```

| Hạng mục | Kết quả |
| --- | --- |
| Validator đầu phiên và sau sửa | PASS_STATIC_CORE_TIMING_REVIEW_PENDING, 25/25 |
| Bộ tests nhận bàn giao | 86/86 PASS |
| Bộ tests sau bổ sung hồi quy/oracle | 95/95 PASS; 0 lỗi, 0 thất bại |
| Bản sao nguồn sạch, không có tmp/results cũ | 95/95 PASS; trial/sensitivity exit 0; 5 đầu ra cùng SHA256 |
| Hai lần chạy lại trial và sensitivity sau sửa | 5/5 tệp giống từng byte |
| Đối chiếu nguồn khóa Step 01 | 4/4 SHA256 khớp |
| Toàn bộ tài sản config/data có sẵn đầu phiên | 8/8 giữ nguyên SHA256 |
| Oracle tổ hợp E1 giữ nguyên tổng quota pha 1 | 3.000 tổ hợp, 362 khả thi; nghiệm tối thiểu khớp stage 3 |

Năm đầu ra có sẵn đã được tái tạo đúng SHA256 trước sửa mã. Sau sửa, JSON
E1 và ba CSV vẫn khớp từng byte với bản bàn giao. JSON sensitivity chỉ thay
mô tả đơn vị: tổng Cost có đơn vị chi phí paper sau khi nhân giờ chậm,
không phải đơn vị chi phí/giờ của hệ số đầu vào; mảng kết quả không đổi.
So sánh hai lần chạy sau sửa cũng kiểm tra toàn bộ JSON sensitivity.

Hồ sơ máy, log đầy đủ từng lần chạy và SHA256 nằm tại
[verification/R1_R6_VERIFICATION.json](../results/research_trial/verification/R1_R6_VERIFICATION.json).
initial_snapshot.json lưu hash trước sửa; run1_sha256.json/run2_sha256.json
lưu hash hai lần chạy. Source code, test code, contract, cohort và cost inputs
đều có hash để truy vết. Các log không được dùng làm tệp kết quả tất định.
clean_source.log lưu lệnh/kết quả chạy từ bản sao sạch nằm trong tmp nội bộ.

Lưu ý nguồn gốc: entry tests/test_validator.py trong manifest Step 01 không
còn khớp vì harness đã được sửa ở phiên bản trước để dùng thư mục tạm nội bộ.
Tệp này không được sửa trong đợt audit hiện tại. Cả bốn dữ liệu khóa và
tests/validate_inputs.py vẫn khớp; không sửa manifest lịch sử để che sai khác.

## 2. E1 tái lập

Pha 1 chọn tổng quota G1..G5 = **(6,6,5,3,4)**, tổng 24.

| Nhóm | Kỳ zero-based 2 | Kỳ zero-based 3 | Quota phục hồi từ kỳ 4 | L nhóm |
| --- | ---: | ---: | ---: | ---: |
| G1 | 4 | 2 | 5 | 13 |
| G2 | 4 | 2 | 5 | 13 |
| G3 | 0 | 5 | 5 | 25 |
| G4 | 1 | 2 | 4 | 5 |
| G5 | 3 | 1 | 4 | 13 |
| Tổng | 12 | 12 | 23 | 69 |

Các kỳ còn lại dùng quota nhóm (5,5,5,4,4). Không chuyển suất G4/G5;
với hai cap 4+4, budget 8 là ràng buộc dư, không phải borrowing động.
q_G3=0 ở kỳ 2 được xử lý thành không có slot, chuyến được giữ trong backlog.
Không thêm quota tối thiểu hay sửa dữ liệu để loại bỏ nghiệm này.

**144/144 chuyến hoàn tất; không mất/trùng ID; không CENSORED.**
Backlog cuối kỳ 3 là 17; bảng backlog_end lần đầu bằng 0 tại kỳ 8
(kỳ thứ 9, [480,540)). Đây là số đo hàng chờ theo lịch, không tự được
diễn giải thành L hoặc T_rec literal của Eq. (4).

| Đại lượng | E1 quota E-MIT thăm dò | Cùng E1 a_f, luôn năng lực bình thường | E1 trừ normal |
| --- | ---: | ---: | ---: |
| Cost_ctl, 113 ID | 378.280,70 | 115.684,10 | 262.596,60 |
| Cost_all, 144 ID | 408.456,066666… | 145.859,466666… | 262.596,60 |
| TD_ctl, phút | 2.556,5 | 780,5 | 1.776 |
| TD_all, phút | 2.760 | 984 | 1.776 |
| AF_ctl | 113 | 113 | 0 |
| AF_all | 144 | 144 | 0 |
| L | 69 | không báo so sánh phương pháp | — |
| J, alpha=beta=1 | 378.349,70 | không báo so sánh phương pháp | — |

Tính độc lập bằng phân số cho Cost_ctl=3782807/10,
Cost_all=6126841/15, TD_ctl=5113/2 và TD_all=2760.
Chỉ làm tròn khi hiển thị. All-normal dùng đúng bundle.flights với cùng
144 ID/a_f, không dùng fixture E0 có lịch yêu cầu khác.
Delta E1−normal là chẩn đoán ảnh hưởng năng lực trong mô hình hiện tại,
không phải lợi ích E-MIT so với Rate-based hoặc Need-based*.

## 3. Hai phạm vi chi phí và R2

Tập điều tiết được kiểm tra trước tối ưu, không chọn lại theo nghiệm:

- 108 ID có a_f>=120.
- 5 carry-in TSNF032..TSNF036 có a_f<120 nhưng lịch all-normal nhận tại 120.
- Tổng 113 ID = TSNF032..TSNF144; 31 ID TSNF001..TSNF031 nằm ngoài cohort.

Mọi chuyến vẫn tiêu thụ slot và tham gia scheduler. Adapter chỉ lọc bản ghi
tính tiền sau khi xếp lịch. Cost_ctl dùng đúng 113 ID trong cả pha 1 và 3;
Cost_all dùng đủ 144 ID để báo cáo bổ sung. Ba mươi mốt ID ngoài cohort
đều hoàn tất trước onset trong cả hai lịch và tạo phần Cost/TD chênh giữa
hai phạm vi. Cohort không phụ thuộc việc một chuyến có delay dương hay không.

Theo Eqs. (9)–(11), Cost_f=(aircraft_hourly + passengers*pax_hourly)*delay_min/60:

| Proxy kinh tế tổng hợp | Hệ số tàu bay/giờ | Khách thường | Hệ số người/giờ | Tổng/giờ |
| --- | ---: | ---: | ---: | ---: |
| A320 → M-proxy | 2.916 | 150 | 50 | 10.416 |
| ATR72 → L-proxy | 208 | 30 | 50 | 1.708 |

Code dùng hệ số theo giờ và chia 60, không dùng hệ số/phút đã làm tròn.
Ví dụ 10 phút: A320=1.736; ATR72=1708/6. Đây là đơn vị giả định của paper,
không phải VND/USD hay chi phí khai thác quan sát. M/L là proxy kinh tế,
không phải phân loại wake.

| Nhóm | A320 | ATR72 |
| --- | ---: | ---: |
| G1 | 32 | 0 |
| G2 | 32 | 0 |
| G3 | 24 | 8 |
| G4 | 16 | 8 |
| G5 | 24 | 0 |
| Tổng | 128 | 16 |

Quy tắc hiện tại gán ATR72 cho ID số chia hết cho 9: 009,018,…,144.
Phân bố này tái lập được nhưng chưa chứng minh tính đại diện hoặc công bằng
giữa các luồng. Kiểm thử mới khóa hành vi bản REVIEW để phát hiện drift,
không chuyển giả định thành một quyết định nghiên cứu đã phê duyệt.

Khi bất kỳ chuyến nào bị censor, dual_metrics để null cho cả Cost_ctl,
Cost_all, TD_ctl, TD_all và báo ID chưa phục vụ. Đã kiểm tra censor toàn bộ
và một phần. Adapter cũng không cho phép che chuyến ngoài cohort bị censor
rồi trả chi phí đầy đủ như trường hợp đã hoàn tất.

## 4. L, J và độ nhạy

R4 giữ nguyên Eq. (12):

L=sum_g[(q_g,3-q_g,2)^2+(K_g-q_g,3)^2] với chỉ số zero-based.

Phần giữa hai kỳ suy giảm =38, phần sang kỳ phục hồi đầu =31, tổng=69.
Không cộng bước onset bình thường→suy giảm đầu; nếu cộng thêm sẽ là một
chỉ số khác. L là bình phương biến động quota, không phải phút delay.

J=alpha*Cost_ctl+beta*L theo Eq. (6); với 1:1 trùng cách Eq. (14) viết
Cost+L. Cost_all không tham gia chọn nghiệm. Không tự chuẩn hóa Cost/L;
J là điểm tổng hợp khác đơn vị, không gọi là tiền hay lợi ích tài chính.

| beta (alpha=1) | Cost_ctl | L | J |
| --- | ---: | ---: | ---: |
| 0 | 378.280,70 | 69 | 378.280,70 |
| 1, ca chính | 378.280,70 | 69 | 378.349,70 |
| 100 | 378.280,70 | 69 | 385.180,70 |
| 1000 | 384.393,10 | 27 | 411.393,10 |

Các beta ngoài 1 là ca nhạy TSN được khai báo, không phải hiệu chuẩn Huang.
Beta=1 không tự chứng minh hai mục tiêu đã cân bằng về thang đo.

## 5. Đối chiếu paper và giới hạn khoa học

| Nội dung nguồn | Triển khai / giới hạn đã ghi rõ |
| --- | --- |
| Eqs. (1)–(4), T_fc gồm imbalance và recovery | Fixed113 không triển khai F_ctl động theo T_rec; chưa được gọi literal Huang |
| Eq. (5) | max(floor(tau/(2q)), pair separation); giữ khác Eq. (8), không suy pair/wake từ proxy chi phí |
| Eq. (8) | Slot exact tau/q; không theo lỗi 60/8=7 trong ví dụ/Figure 4 |
| Không cất cánh sớm | Theo thuật toán p5: slot >= request; p4 in dấu > không nhất quán với ví dụ |
| Eqs. (6)/(14) | Trọng số tường minh; ca chính 1:1, Cost_ctl là proxy được mô tả |
| Eq. (7) | Sector equality ở từng kỳ suy giảm; dùng q<=K theo hợp đồng TSN dù bản in < |
| Eqs. (9)–(11) | Chi phí chậm abstract gate; không phải CTOT delay; cost category mapping là giả định |
| Eq. (12) | Có bước phục hồi đầu; không cộng onset |
| Algorithm 1 / Eq. (13) | Lưới gộp T_imb*tau/A, khởi tạo đầy đủ, giữ tổng quota pha 1 |
| Algorithm 2 | Distinct separators tương đương mọi bounded pair khi T=2; T>2 có khác biệt |
| Section 4.3 / Figure 7 | Tìm J nhỏ nhất trong candidate giữ nguyên tổng pha 1; không phải chứng minh tối ưu toàn cục Eq. (6) |

Giới hạn bổ sung: abstract gate, 12 kỳ và censor ở 720, tie ổn định theo
request/ID, một sector năm nhóm và budget cố định là các quy ước TSN.
Chưa chứng minh pair separation tại biên kỳ, wake safety hay CTOT/ETOT.
Chi tiết nguồn giữ tại HUANG_STEP02_DISCREPANCIES.md; các đoạn phê duyệt
Step 02 cũ đã được đánh dấu lịch sử để không phủ nhận lớp quyết định R1–R6.

## 6. Sửa mã có mục tiêu

- tsn_sim/research_trial.py: dùng cùng alpha/beta khi tối ưu, kiểm tra và
  xuất J; dùng cùng L convention; thêm loader hợp đồng dùng chung.
- tsn_sim/research_sensitivity.py: cùng kiểm tra trạng thái phê duyệt; đọc
  alpha, kỳ/capacity suy giảm và L từ hợp đồng/scenario thay vì ghi cứng;
  sửa mô tả đơn vị. Không sửa giá trị cấu hình.
- tsn_sim/objectives.py: chặn chi phí đầy đủ nếu có chuyến nhóm bị censor
  trước khi lọc tập tính tiền; cập nhật docstring về scope mới.
- tests/test_research_audit.py: 9 tests hồi quy/oracle. Các hợp đồng thay
  alpha hoặc L trong unit test chỉ là TEST_ONLY bản sao dưới tmp nội bộ.
- docs/IMPLEMENTATION_BLOCKERS.md, HUANG_STEP02_DISCREPANCIES.md và
  TSN_R3_TRIAL_AUDIT.md: bổ sung trạng thái R1–R6, giữ lịch sử nguồn.
- README.md: thêm đường dẫn báo cáo và lệnh thăm dò hiện tại.
- Thêm báo cáo này và hồ sơ xác minh dưới results/research_trial/verification.

Đã thấy các ca hồi quy trọng số, L, approval và censor thất bại trước sửa,
sau đó PASS; hai lượt audit độc lập và một lượt review sửa mã không còn
phát hiện lỗi quan trọng trong phạm vi hiện tại. Không viết lại
scheduler.py/emit.py, không thay dữ liệu khóa hoặc hai CSV giả định REVIEW.

## 7. Quyết định cần nghiệm thu và Bước 3

1. Chấp nhận hoặc thay bằng một bản dữ liệu mới có version: tỷ trọng
   128/16 và quy tắc gán ID/nhóm cho 16 ATR72. Nếu đổi phân bố, phải chạy
   lại toàn bộ kiểm tra và kết quả; không suy đại diện khai thác từ bản này.
2. Chấp nhận rõ fixed113 như một proxy TSN đóng băng trước tối ưu, hoặc
   định nghĩa một biến thể F_ctl/T_fc động và phép nhạy riêng. Không đổi
   cohort theo phương pháp/kết quả rồi dùng cùng tên Cost để so sánh.

R1 đã phê duyệt cùng a_f ở lớp hợp đồng, dù tên/nhãn dữ liệu gốc vẫn
PROVISIONAL để bảo toàn SHA256. R4/R5 đã chốt nguyên tắc phục hồi và 1:1;
không yêu cầu phê duyệt lại các nguyên tắc đó chỉ vì tài liệu Step 02 cũ.

**Bước 3:** sẵn giao diện kỹ thuật và kiểm chứng mô hình thăm dò, nhưng
chưa sẵn nghiệm thu so sánh nghiên cứu chính thức. Cần chốt hai quyết định
trên và đặc tả Rate-based/Need-based* từ nguồn, quy tắc làm tròn/khả thi
quota, chung 144 a_f, cùng cohort/cost/L, scheduler và horizon trước khi
triển khai. Không có baseline nào được tạo trong đợt này.
