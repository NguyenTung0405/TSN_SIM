# Hợp đồng nghiên cứu TSN_SIM, phiên bản 1.0 - DRAFT chờ người nghiên cứu duyệt

| Trường | Giá trị |
| --- | --- |
| Phiên bản tài liệu trình duyệt | **1.0** |
| Ngày lập dự thảo | 26/10/2026 |
| Trạng thái tài liệu | **DRAFT - PENDING_RESEARCHER_REVIEW** |
| Trạng thái kết quả kế thừa | **EXPLORATORY_NOT_FINAL** |
| Người nghiên cứu phê duyệt | ____________________ |
| Chữ ký / ngày phê duyệt | ____________________ / ____________________ |

**Tài liệu này chưa được phê duyệt.** Đây là đề xuất hợp đồng bằng văn bản để
người nghiên cứu quyết định từng mục C01-C12 ở Mục 9. Việc lập bản 1.0 không
đổi trạng thái của contract JSON, input, thuật toán, cohort hoặc kết quả đã
đóng băng. Không có dòng quyết định nào được suy ra là đã đồng ý từ việc kiểm
thử đạt, từ kết quả có J thấp hơn, hoặc từ phê duyệt nguyên tắc trong lịch sử.
Các công thức dưới đây mô tả và đề xuất nghiệm thu cách làm hiện có; bản dự
thảo không sửa cách triển khai.

## 1. Mục tiêu, phạm vi và câu hỏi nghiên cứu đề xuất (C01)

Mục tiêu là nghiên cứu hành vi phân bổ quota của E-MIT ba pha định hướng
Huang et al. (2019) và các đối chứng được định nghĩa rõ trên hai benchmark
tổng hợp E1/E2. Đánh giá đồng thời chi phí chậm, tổng chậm, ổn định quota,
phân bố phục vụ theo nhóm, hồi phục và khả năng sử dụng năng lực. Mục tiêu
không mặc định rằng E-MIT phải thắng trên mọi chỉ tiêu.

TSN ARR/VVTS, tham chiếu đường cất hạ cánh 25L/R và AIP có vintage
01/10/2026 chỉ cung cấp bối cảnh. Mô hình gồm năm nhóm luồng G1-G5 và các
**abstract research gate** M_G1-M_G5. Chúng không tự xác nhận một điểm bàn
giao ATS, STAR đã kiểm chứng, năng lực khai thác công bố, phương án phân cách
an toàn hoặc dữ liệu traffic thực tế. Bối cảnh VVLT RWY 23L không được mô phỏng.

Phạm vi chỉ là phân bổ luồng tổng hợp và xếp lịch tiếp nhận tại gate. Không
nghiên cứu quỹ đạo, mô phỏng đường bay, GUI, ETOT/CTOT thực tế hoặc quy trình
ra thông báo khai thác. Không đọc, mở, import, sao chép hoặc sửa S06. Không
thêm minimum-service, maximum-wait hoặc fairness constraint trong hợp đồng
hiện tại; nếu cần, phải có đặc tả và tác vụ biến thể riêng.

Các câu hỏi được đề xuất để duyệt:

1. Trên cùng input của từng scenario, các phương pháp phân bổ quota, tạo
   admission/backlog và tạo Cost_ctl, TD_all, L như thế nào?
2. Kết quả đổi ra sao khi nhu cầu theo nhóm chuyển từ E1 cân đối sang E2 lệch,
   với cùng tổng 144 request và cùng năng lực? E1/E2 không phải một phép thử
   chỉ đổi duy nhất một biến: roster ID, type placement và cohort cũng khác.
3. Giảm tổng chi phí đi kèm đánh đổi nào về mean/max delay, quota0, phục hồi
   và phục vụ G4/G5? Mức đánh đổi có chấp nhận về nghiên cứu không?
4. Timing/grid phase, vị trí proxy kinh tế theo ID, rounding/tie, cohort và
   thang Cost/L giới hạn diễn giải kết quả đến đâu?
5. Bằng chứng hiện có xác nhận đúng thuật toán trong miền nào, và còn thiếu
   gì để khái quát ra dữ liệu thực hoặc khẳng định nghiệm toàn cục?

Nguồn: [scenario E1](config/scenario.json), [groups](data/groups.csv),
[frozen E2](config/E2_SKEW_EXPLORATORY.json),
[kiểm chứng khoa học, Mục 6-7](docs/SCIENTIFIC_REVIEW_REPORT.md).

## 2. Benchmark, thời gian và tính bất biến của request (C02)

Quy ước đề xuất giữ nguyên: thời gian tính bằng phút từ gốc nghiên cứu 0;
12 kỳ zero-based j=0..11, kỳ j là [60j,60(j+1)); nhu cầu mới chỉ trong
j=0..7, dừng ở phút 480; horizon đánh giá [0,720). Cửa sổ suy giảm là
[120,240), j=2,3; năng lực phục hồi từ phút 240, j=4. Phục hồi năng lực không
đồng nghĩa backlog đã hết.

| Tham số, thứ tự G1-G5 | E1 balanced V2 | E2 frozen |
| --- | --- | --- |
| Request mới mỗi kỳ có nhu cầu D | (4,4,4,3,3) | (5,5,5,2,1) |
| Tổng mỗi kỳ / số kỳ nhu cầu | 18 / 8 | 18 / 8 |
| Tổng request | **18 x 8 = 144** | **18 x 8 = 144** |
| Tổng theo nhóm | (32,32,32,24,24) | (40,40,40,16,8) |
| Cap nhóm bình thường K | (5,5,5,4,4) | (5,5,5,4,4) |
| Sector capacity C_j | 23,23,12,12,23,23,23,23,23,23,23,23 | như E1 |
| G4/G5 | cap riêng 4+4; budget B45=8; rho=0.5; không vay chéo | như E1 |
| Gate | M_G1, M_G2, M_G3, M_G4, M_G5 | như E1 |
| Flight ID | TSNF001..TSNF144 | E2F001..E2F144 |

Với K4=K5=4, điều kiện q4+q5<=8 là ràng buộc dư; không được mô tả thành cơ
chế borrowing động. Không dùng `new_demand_per_active_period` của
`data/groups.csv` để thay nhu cầu E2: cột đó thuộc E1; E2 dùng D trong
contract riêng và CSV E2.

Giữ chính xác generator xác định `MIDPOINT_STRATIFIED_STAGGER_V02`:

```text
a(g,j,r) = 60*j + (r+0.5)*60/D_g + offset_g
j = 0..7; r = 0..D_g-1
(offset_G1,...,offset_G5) = (-2,-1,0,1,2) phút
```

Trong một kỳ, các thời điểm tương đối theo nhóm là:

| Nhóm | E1: a-60j, phút | E2: a-60j, phút |
| --- | --- | --- |
| G1 | 5.5,20.5,35.5,50.5 | 4,16,28,40,52 |
| G2 | 6.5,21.5,36.5,51.5 | 5,17,29,41,53 |
| G3 | 7.5,22.5,37.5,52.5 | 6,18,30,42,54 |
| G4 | 11,31,51 | 16,46 |
| G5 | 12,32,52 | 32 |

ID E1 là roster đã khóa; không cấp lại ID. Với E2, ID được cấp sau khi sắp
theo `(request,group,rank)` rồi đánh số 001..144; có timestamp bằng nhau
giữa nhóm, chẳng hạn G1/G4 ở phút 16. Scheduler dùng `(request,flight_id)`.
Mọi phương pháp trong cùng scenario phải giữ nguyên 144 ID, group, gate và
`a_f`; E0 slot-aligned TEST_ONLY không thay lịch all-normal tham chiếu.
Không điều chỉnh offset hoặc grid để làm một đối chứng có kết quả đẹp hơn.

Đây là mẫu midpoint/stagger tổng hợp, không phải mẫu quan trắc/ngẫu nhiên.
Tính đại diện và độ nhạy theo pha grid vẫn là quyết định C02 đang chờ duyệt.
Không sửa nhãn `PROVISIONAL` của E1 hoặc nhãn thăm dò của E2 trong tệp gốc.

Nguồn: [E1 request](data/flights_E1_timing_provisional_144.csv),
[E1 capacity](data/capacity_by_period.csv), [groups](data/groups.csv),
[scenario](config/scenario.json), [E2 request](data/e2/flights_E2_EXPLORATORY.csv),
[E2 report, Mục 2](docs/E2_RESEARCH_REPORT.md),
[E2 input manifest](data/e2/INPUT_MANIFEST.json).

## 3. Aircraft proxy, vị trí type theo ID và hành khách (C03-C04)

Benchmark hiện hành dùng **128 A320 + 16 ATR72** cho mỗi scenario, mỗi kỳ
nhu cầu có 16 A320 + 2 ATR72. Đây là thuộc tính kinh tế tổng hợp. Duyệt tổng
128/16 không tự duyệt vị trí type theo ID hoặc chứng minh tính đại diện.

| Scenario | ATR72 theo G1-G5 | A320 theo G1-G5 | Bảng hiện hành |
| --- | --- | --- | --- |
| E1 balanced V2 | **(4,3,3,3,3)** | (28,29,29,21,21) | `data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv` |
| E2 frozen | **(5,4,4,2,1)** | (35,36,36,14,7) | `data/e2/costs_E2_EXPLORATORY.csv` |

**Không lấy bảng V1 cũ làm E1 hiện hành.** Quy tắc mỗi chuyến thứ 9 của V1
tạo ATR G3=8/G4=8 là lịch sử đã được V2 balanced thay thế trong so sánh hiện
tại. Tên bản dự thảo hợp đồng nghiên cứu “1.0” này không khôi phục bảng
chi phí V1 và không đổi phiên bản contract V2 máy đang dùng.

Hai nhóm được chọn đặt ATR ở mỗi kỳ là:

| Kỳ j | E1 V2 | E2 |
| --- | --- | --- |
| 0 | G1,G2 | G1,G2 |
| 1 | G3,G4 | G3,G1 |
| 2 | G5,G1 | G2,G3 |
| 3 | G2,G3 | G1,G4 |
| 4 | G4,G5 | G2,G3 |
| 5 | G1,G2 | G1,G5 |
| 6 | G3,G4 | G2,G4 |
| 7 | G5,G1 | G3,G1 |

Trong bucket `(group,kỳ)`, sắp `(a_f,flight_id)`, chọn chỉ số zero-based
`(số lần nhóm đã được chọn ở các kỳ trước + chỉ số nhóm G1=0..G5=4) mod D_g`.
Mọi ID còn lại là A320. E2 phân bổ tổng 16 ATR theo Hamilton tỷ lệ nhu cầu,
tie tên nhóm tăng dần, thu được (5,4,4,2,1); cặp theo kỳ và rotation là thiết
kế cụ thể đã đóng băng, không phải phương án tìm sau khi thấy kết quả.

Các ID ATR để kiểm tra trực tiếp:

- E1: TSNF001, TSNF007, TSNF022, TSNF031, TSNF042, TSNF046, TSNF066,
  TSNF072, TSNF081, TSNF089, TSNF101, TSNF106, TSNF111, TSNF123, TSNF131,
  TSNF140.
- E2: E2F001, E2F006, E2F022, E2F028, E2F045, E2F050, E2F062, E2F069,
  E2F085, E2F090, E2F101, E2F102, E2F113, E2F125, E2F129, E2F142.

| Proxy kinh tế | Aircraft hourly rate | Hành khách thường giả định | Rate/khách/giờ | Tổng rate/giờ |
| --- | ---: | ---: | ---: | ---: |
| A320 -> M | 2916 | 150 | 50 | **2916+150*50=10416** |
| ATR72 -> L | 208 | 30 | 50 | **208+30*50=1708** |

Table 3 của Huang ở **trang in 6** cho H=4167, M=2916, L=208 theo giờ;
Eq.(11), trang in 5, cho ordinary passenger=50/giờ, important passenger=100/giờ.
Benchmark chỉ dùng ordinary với số khách 150/30 là **giả định TSN**. Mapping
A320->M và ATR72->L là **proxy chi phí kinh tế**, không phải phân loại wake
H/M/L. Không suy ra separation hoặc an toàn thực tế từ tên type này. Không
gọi đơn vị paper là VND hoặc USD khi chưa có căn cứ chuyển đổi.

Người nghiên cứu cần duyệt lý do chọn 150/30, rate50, tổng 128/16, phân bổ
nhóm/kỳ và vị trí ID, hoặc quy định cách báo độ nhạy. Sáu shadow cost cases
đã có là Reference, Aircraft-only, Uniform A320 proxy, Uniform ATR proxy,
Rotate+1, Rotate+2. Chúng thay economic attributes, giữ request/cohort/capacity;
không phải sáu flight scenario quan trắc. E1 đổi plan khi rotate dù tổng
128/16 giữ nguyên. Các proxy uniform không khẳng định mọi aircraft vật lý
đều cùng loại; Aircraft-only cố ý bỏ thành phần hành khách đã biết, không
thay missing value bằng 0. Khi đổi giá phải định giá lại reference plan ở
chính bộ giá đó trước khi diễn giải thay đổi phân bổ.

Nguồn: [V2 balanced contract](config/research_contract_v2_BALANCED_REVIEW.json),
[E1 V2 CSV](data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv),
[E2 cost CSV](data/e2/costs_E2_EXPLORATORY.csv),
[quy tắc E1](scripts/generate_balanced_cost.py),
[quy tắc E2](tsn_sim/e2_data.py),
[scientific review, Mục 4](docs/SCIENTIFIC_REVIEW_REPORT.md),
[Huang, trang in 5-6, Eqs.(9)-(11), Table 3](references/Huang_et_al_2019.pdf).

## 4. Chi phí, cohort cố định và lịch tham chiếu (C05)

Ký hiệu `a_f` là requested admission tại gate, `s_f` là scheduled admission,
`d_f=s_f-a_f>=0` phút. Đây là admission delay tổng hợp. Theo cấu trúc
Eqs.(9)-(11), sau khi đổi phút sang giờ:

```text
w_f = aircraft_hourly_f + sum_p(passenger_count_f,p * passenger_hourly_f,p)
Cost(S) = sum_(f in S) w_f * d_f/60
Cost_ctl = Cost(F_ctl_proxy_TSN)
Cost_all = Cost(toàn bộ 144 ID)
```

Rate gốc đầy đủ được dùng để tính; cột rate/phút hoặc Cost đã làm tròn chỉ để
hiển thị. `Cost_all` và `Cost_ctl` được tính từ **cùng schedule và attributes**.
Cost_all không thay Cost_ctl trong J.

Huang định nghĩa `T_fc=T_imb+T_rec` ở Eq.(1), trang in 3, và F_ctl theo flow
control time trong Section 3.1/Eq.(10), trang in 5. TSN đề xuất một **proxy
cohort ID cố định**, đóng băng trước tối ưu:

```text
F_ctl_proxy_TSN = {f: a_f>=120 OR s_f^(same-scenario all-normal)>=120}
```

Lịch all-normal giữ chính 144 request của scenario đó, cùng caps nhóm
(5,5,5,4,4), sector23 ở đủ 12 kỳ và cùng scheduler. Phần điều kiện thứ hai
thêm carry-in trước onset. Không lấy schedule của một phương pháp suy giảm
để định lại cohort, không lấy cohort E1 gán cho E2, không thay bằng AF.

| Scope | E1 V2 | E2 |
| --- | --- | --- |
| Cohort dùng Cost_ctl/J | 113 ID | 112 ID |
| Post-onset request | 108 | 108 |
| Carry-in theo all-normal | TSNF032..TSNF036, 5 ID | E2F033..E2F036, 4 ID |
| N_ctl theo G1-G5 | (25,25,25,19,19) | (31,31,31,13,6) |
| ID ngoài cohort | 31 | 32 |

**Xếp lịch đủ 144 chuyến trước, chỉ lọc khi cộng chi phí cohort.** Các chuyến
ngoài cohort vẫn chiếm slot. ID cohort giữ nguyên khi đổi phương pháp,
quota, beta hoặc shadow price; type kinh tế bên trong cohort có thể đổi khi
rotate. Tập này bao gồm mọi post-onset request đến cutoff480, chưa được
chứng minh bằng dynamic F_ctl của Huang theo T_rec thay đổi theo chiến lược.
Phê duyệt proxy không được viết thành phê duyệt tính tương đương lý thuyết.

Nếu có bất kỳ chuyến chưa hoàn tất trong horizon, giữ ID/số unfinished và
trạng thái censor; không công bố tổng Cost_ctl, Cost_all, TD_ctl, TD_all hoặc
J đầy đủ như số hữu hạn, không cộng như delay0. Metric theo scope/nhóm phải
ghi N, unfinished và chính sách null, không để lọc cohort che mất censor.

Nguồn: [fixed113 E1](data/control_cohort_TSNR3_FIXED113_REVIEW.csv),
[frozen112 E2](data/e2/control_cohort_E2_EXPLORATORY.csv),
[audit, Mục 1-2](docs/E1_E2_AUDIT_REPORT.md),
[R3 lịch sử](docs/TSN_RESEARCH_CONTRACT_R1_R6_v1_REVIEW.md),
[Huang, trang in 3 và 5](references/Huang_et_al_2019.pdf).

## 5. Công thức, ba pha, DP và giới hạn miền tìm kiếm (C06, C08, C11)

### 5.1. MIT và slot là hai đại lượng khác nhau

Huang **Eq.(5), trang in 4**:
`MIT(g,j)=max(floor(tau/(2*q_gj)), separation_time)` khi q>0.
Nếu tham chiếu Table 2, trang in 5, phải đổi giây sang phút trước khi lấy max.
Không dùng mapping chi phí M/L để tự suy wake/separation.

Huang **Eq.(8), trang in 5**, là `slot_span=tau/q`, không có floor.
Với q>0, TSN dùng exact starts:
`slot(g,j,k)=60*j+k*60/q_gj`, k=0..q_gj-1. FSFS theo `(a_f,ID)`, chọn slot
đầu tiên còn trống thỏa `slot>=a_f`. Khi q=0 không có slot/admission, MIT là
NA; không chia 0. Slot thuộc [60j,60(j+1)); slot trống hết hạn, không chuyển
sang kỳ sau và không vay giữa nhóm. Ví dụ q4: count MIT7 phút, slot15 phút.

Prose trang 5 và Figure 4 trang 6 in `60/8=7`, trong khi Eq.(8) exact là7.5.
Đây là bất nhất nguồn phải công bố. TSN theo công thức exact. Quy tắc no-early
`>=` theo bước(c) trang 5; **constraint(1)** trang 4 lại in `t_c>t_e`.
Constraint(1) này không phải Eq.(1) về T_fc. Phân cách qua ranh giới kỳ chưa
được mô hình hóa thành quy tắc liên tục; schedule không phải chứng minh an
toàn ATC hoặc tái tạo CTOT.

Ràng buộc TSN là số nguyên `0<=n_gj<=q_gj<=K_g`, `sum_g q_gj<=C_j` và
q4j+q5j<=8. E-MIT giữ `sum q=C_j` trong hai kỳ suy giảm; admission thực tế có
thể thấp hơn quota. Eq.(7), trang in 4, in cap riêng strict `<K_g`, trong khi
Algorithm 1 guard cho phép aggregate đạt `T_imb*K_g`; TSN `<=` là diễn giải
công khai, không xóa sai khác nguồn. Validator chấp nhận underallocation
để báo diagnostic, không tự làm literal comparator thành capacity-matched.

### 5.2. Pha 1: aggregate cost proxy và zero resource

Theo Section 4.1, Eq.(13), trang in 6 và Algorithm 1 trang in 7:

```text
SC = C_2+C_3 = 24
min sum_g v_g(A_g), với A_g nguyên, 0<=A_g<=2*K_g, sum_g A_g=24
```

Với A_g>0, tính v_g(A_g) bằng **một grid gộp** [120,240):
`s_k=120+k*120/A_g`, k=0..A_g-1. Trước120 và từ240 đến720 dùng grid normal
60/K_g từng kỳ. Xếp lịch toàn bộ request của nhóm rồi cộng chi phí các ID
cohort cố định. v_g(A) không phải nghiệm tối ưu ngầm qua mọi cách chia A
cho hai kỳ. Pha 1 không chứa L hoặc beta.

**v_g(0) là chi phí thật với không slot trong suy giảm và phục vụ khi hồi
phục; không đặt v_g(0)=0.** Đề xuất ghi đầy đủ phần khởi tạo DP mà paper
không cho mọi giá trị số: `V_0(0)=0`, `V_0(s>0)=infinity`,
`V_i(0)=sum_(g<=i) v_g(0)`; trạng thái không tới được là infinity, trạng thái
thiếu/censor trả NOT_READY. Recurrence tương đương:
`V_i(s)=min_a[V_(i-1)(s-a)+v_i(a)]` trên bounds khả thi.

Hiện tại tie pha1 chọn **vector A nhỏ nhất theo lexicographic, thứ tự G1-G5**,
chỉ giữ một đại diện. Theo oracle hiện có, E1 có hai minimum proxy
(6,5,6,4,3) và (6,6,5,4,3), giữ (6,5,6,4,3); E2 minimum duy nhất
(8,8,8,0,0). Ở E2, v_G4(0)=112567.4667 và v_G5(0)=29882.0667, nên quota0
không có nghĩa hai nhóm bị loại khỏi objective. Các số này là bằng chứng
đã ghi, không phải việc bản dự thảo chạy lại mô phỏng.

### 5.3. Pha 2-3 và objective

Pha2 dùng candidate của Algorithm 2/Figure 6, trang in 7-8. Với đúng hai
kỳ, các cặp bị chặn `(k,A_g-k)` có
`max(0,A_g-K_g)<=k<=min(K_g,A_g)` tương đương tập một separator. Không suy
ra tương đương full weak compositions khi T>2; ambiguity/pseudocode của
paper được giữ trong source audit.

Pha3 theo Section 4.3, Eq.(14), trang in 8-9, chọn tổ hợp thỏa caps và sector
equality, **giữ đúng A đã chọn ở pha1**. Ties chọn tuple các cặp quota nhỏ
nhất theo lexicographic, theo G1-G5. Nếu không có tổ hợp khả thi, báo
INFEASIBLE cùng chẩn đoán; không tự đổi A, cap hoặc equality.

Huang **Eq.(12), trang in 6** chứa j=T_imb, nên gồm bước phục hồi đầu:

```text
L = sum_g [(q_g,3-q_g,2)^2 + (K_g-q_g,3)^2]   # chỉ số kỳ zero-based
q_g,4 = K_g
J = alpha*Cost_ctl + beta*L; ca chính alpha=beta=1
```

Không cộng bước normal->first degraded; không bỏ bước last degraded->first
recovery. L là biến động quota theo thời gian, không phải phút hồi phục hoặc
công bằng giữa nhóm. Eq.(6), trang in 4, có trọng số; Eq.(14) viết Cost+L.
Đề xuất giữ alpha=beta1, báo riêng Cost và L, công bố **J có đơn vị hỗn hợp**,
không gọi J là tiền hoặc fairness score. Beta0/100/1000 chỉ là sensitivity;
không xếp hạng J giữa các beta, bộ giá, cohort/scope hoặc scenario khác nhau.

Phạm vi tuyên bố được đề xuất: **minimum của proxy pha1 đã định nghĩa và
minimum J có điều kiện trong candidate giữ selected A**, không phải global
optimum Eq.(6). Pha1 đổi grid, bỏ L; pha3 không quay lại các aggregate totals
khác và không xét lại mọi tie. Counterexample TEST_ONLY đã lưu trong source
audit bác bỏ bảo đảm global tổng quát ngay cả khi proxy winner duy nhất.
Không gọi oracle restricted hoặc passing tests là chứng minh global E1/E2.
Mở rộng optimizer/global oracle là tác vụ riêng, chưa được bản này thực hiện.

Nguồn: [Huang, trang in 4-9, Eqs.(5)-(14), Algorithms 1-2, Figs.4-7](references/Huang_et_al_2019.pdf),
[source discrepancies, Mục 1-8](docs/HUANG_STEP02_DISCREPANCIES.md),
[DP/search hiện hành](tsn_sim/emit.py), [objective adapter](tsn_sim/objectives.py),
[scientific review, Mục 2 và 7](docs/SCIENTIFIC_REVIEW_REPORT.md).

## 6. Đối chứng, rounding và phạm vi so sánh (C07)

Huang Section 6.2, **trang in 9**, cho Rate và Need bằng biểu thức khác nhau.
Đề xuất giữ tên và vai trò rõ như sau; việc chọn bộ đối chứng báo cáo chính
vẫn chờ C07, không được tự coi nhãn hiện hành là phê duyệt nghiên cứu.

| Phương pháp | Công thức raw trong kỳ suy giảm | Integerization TSN | Vai trò đề xuất |
| --- | --- | --- | --- |
| Rate, Huang integerized | `(C_j/23)*K_g` | Hamilton có cap, tie tên nhóm tăng dần | đối chứng chính có tổng quota12 |
| Need* TSN adaptation | `share_gj*C_j`, share=new demand_gj/18 | Hamilton có cap, tie tên nhóm tăng dần | đối chứng chính; **khác công thức in** |
| Need paper-literal diagnostic | `share_gj*K_g` | nearest-integer half-up độc lập | chẩn đoán biểu thức in; không capacity-matched |

Hamilton dùng floor rồi cấp phần còn lại theo fractional remainder giảm dần,
tie G1 trước G2...; tôn trọng caps nhóm/sector/shared. Không thay new-demand
share bằng backlog share sau khi xem kết quả. Paper không quy định đầy đủ
Hamilton, half-up hoặc tie; các quy tắc này phải được nhận là chuyển thể.

| Vector quota mỗi kỳ suy giảm, G1-G5 | E1 | E2 |
| --- | --- | --- |
| Rate | (3,3,2,2,2), tổng12 | (3,3,2,2,2), tổng12 |
| Need* | (3,3,2,2,2), tổng12 | (4,3,3,1,1), tổng12 |
| Literal diagnostic | (1,1,1,1,1), tổng5 | (1,1,1,0,0), tổng3 |

Rate raw=(60/23,60/23,60/23,48/23,48/23). E2 Need* raw=
(10/3,10/3,10/3,4/3,2/3). E1 Rate và Need* cho cùng plan/schedule, không
được tính là hai bằng chứng độc lập. Literal chỉ cấp 10/24 ở E1, 6/24 ở E2
trong cả cửa sổ suy giảm; Cost lớn hơn có thể phản ánh thiếu cấp năng lực.
Không dùng nó để tuyên bố ưu thế so với một đối chứng đã cân bằng capacity.

Cùng scenario phải dùng cùng 144 request, cost attrs, cohort, scheduler,
horizon, caps và objective signature. E-MIT dùng chi tiết request/type/cost
offline; Rate dùng cap ratio; Need* dùng new-demand share. Cùng input không
đồng nghĩa cùng mức thông tin được khai thác. Tie rounding đã có sensitivity
trong E2 report; không đổi rounding sau kết quả hoặc âm thầm sửa vector
overcapacity. Lịch all-normal là tham chiếu tác động suy giảm, không phải
phương pháp tối ưu đối thủ và không thay bằng E0 TEST_ONLY.

Nguồn: [Huang, trang in 9, Section 6.2](references/Huang_et_al_2019.pdf),
[quyết định Step03](docs/STEP03_METHOD_DECISIONS.md),
[E2 report, Mục 5-6](docs/E2_RESEARCH_REPORT.md),
[audit, Mục 5 và 8](docs/E1_E2_AUDIT_REPORT.md).

## 7. Chỉ tiêu, hồi phục, phục vụ nhóm và sử dụng năng lực (C09-C10)

Cho group và sector, báo cả scope `all` và `ctl`: N, unfinished, TD=Σd_f,
AF=Σ1(d_f>0), Cost, mean=TD/N gồm delay0, max delay, và TD/AF ở cột riêng.
Mean sector là ΣTD/ΣN, không phải trung bình đều các group means. Scope rỗng
hoặc mẫu số0 trả null. AF không phải số chuyến có delay tăng do suy giảm:
AF_all=144 ngay trong all-normal ở hai fixture, do mismatch request/slot.
Các delta với all-normal phải dùng cùng roster/giá/scope và được ghi đúng tên.

Gọi `B_gj` là backlog **cuối kỳ** j, đo tại t_j=60(j+1), và `B^N_gj` là
backlog cuối kỳ của lịch same-scenario all-normal. Đề xuất báo song song:

1. **First-zero backlog sau phục hồi năng lực:** biên đầu t_j với j>=4 có
   B_gj=0; sector cần Σ_g B_gj=0. Độ dài = biên đó-240. Không đòi các kỳ sau
   luôn0; không đồng nghĩa mọi request tương lai đã đến hoặc đã phục vụ.
2. **Sustained-excess recovery so all-normal:** biên đầu t_j với j>=4 sao cho
   với mọi kỳ k>=j còn trong horizon, B_gk<=B^N_gk. Ở sector phải kiểm tra
   **mọi nhóm**, không chỉ tổng để tránh nhóm này che nhóm khác. Độ dài cũng
   tính từ240. Horizon hữu hạn và censor phải được ghi rõ.

Báo riêng thời điểm chuyến cuối được nhận; không thay timestamp đó cho biên
quan sát 60 phút. Hai recovery là quan sát scheduler, chưa chứng minh đồng
nhất T_rec theo inequality Eq.(4), trang in 3, hoặc thời gian điều tiết CTOT.
Ví dụ bằng chứng hiện có: E1 E-MIT hết excess420 nhưng first-zero540; E2 G4
E-MIT hết excess360 nhưng first-zero540; E2 G5 first-zero300 nhưng chuyến
cuối465. Không chọn một recovery có lợi rồi ẩn chỉ tiêu kia.

Phục vụ/fairness đề xuất chỉ là **mô tả phân bố**: mean/max delay theo nhóm,
TD/Cost theo nhóm/scope, max backlog cuối kỳ, quota/admission theo kỳ; tổng
phút quota0, chuỗi quota0 dài nhất, số phút kỳ quota0 có
`backlog_begin+new_demand>0`. Không gọi các đại lượng đó là fairness score
đã duyệt. L và J cũng không là fairness score. Phút quota0 đếm nguyên kỳ60,
không phải phút một chuyến thực tế chờ; max end-period backlog không phải
peak queue liên tục trong kỳ.

Ví dụ bắt buộc công bố nếu dùng kết quả E2 E-MIT: G4/G5 có quota0 cả120 phút
suy giảm, max delay134/88 phút; tất cả144 chuyến vẫn hoàn tất. G4 max134 có
carry-in trước onset, không được rút gọn thành “chỉ chậm120”. Đây không phải
bằng chứng công bằng hoặc mức chậm chấp nhận về nghiệp vụ. C10 cần nêu rõ
có chấp nhận đánh đổi trong benchmark nghiên cứu hay cần biến thể riêng.

Về capacity, phân biệt `C` có sẵn, `q` được cấp và `n` admission thực dùng:

```text
C - sum(q) : chưa phân bổ
sum(q) - n : đã phân bổ nhưng slot không dùng
C - n = [C - sum(q)] + [sum(q) - n]
usage_allocated = n/sum(q); nếu q=0 thì null
usage_capacity = n/C; nếu C=0 thì null
```

Báo theo nhóm/kỳ, cả cửa sổ suy giảm và toàn horizon, kèm mẫu số và số lượng.
Tỷ lệ n/q cao không tự chứng minh hiệu quả hơn: literal cấp rất ít vẫn có
100% n/q; cuối horizon còn slot do nhu cầu dừng. Trong E2 hai kỳ suy giảm,
E-MIT dùng24/24 quota, Rate21/24, Need*23/24; bốn slot trống là do next request
chưa đến. Tracer hiện có xác nhận không có unused slot với flight ready.
Request G5=152 có thể lỡ slot150; không tự dời slot sang152 hoặc vay sang
nhóm khác. Độ nhạy timing/grid này phải đi cùng mọi diễn giải capacity usage.

Nguồn: [audit, Mục 2 và 4-7](docs/E1_E2_AUDIT_REPORT.md),
[scientific review, Mục 3 và 5](docs/SCIENTIFIC_REVIEW_REPORT.md),
[reference group metrics](results/scientific_review/REFERENCE_GROUP_METRICS_EXPLORATORY.csv),
[unused degraded slots](results/scientific_review/UNUSED_DEGRADED_SLOTS_EXPLORATORY.csv),
[Huang, trang in 3, Eqs.(1)-(4)](references/Huang_et_al_2019.pdf).

## 8. Tiêu chí nghiệm thu đề xuất và nội dung bắt buộc công bố (C11-C12)

Các tiêu chí dưới đây là **đề xuất**, không phải biên bản nghiệm thu đã ký.
Đủ kiểm chứng kỹ thuật không thay thế nghiệm thu ý nghĩa nghiên cứu.

| Lớp nghiệm thu | Tiêu chí đề xuất | Bằng chứng/việc cần đối chiếu |
| --- | --- | --- |
| Bảo toàn | Tệp bảo vệ cũ giữ SHA256; không đổi input/engine/status/cohort/output cũ | `results/report_package_v1/verification/PRE_REPORT_MANIFEST.json` bảo vệ243 tệp |
| Dữ liệu | 144 unique ID/scenario; D/timing/offset/cap/type-ID/cohort đúng nguồn hiện hành | CSV, V2 contract, E2 frozen manifest; không dùng V1 sensitivity thay V2 |
| Số học | Đổi phút/giờ; Cost_ctl/Cost_all; Eq12 boundary; J/signature; null/censor đúng | oracle và bảng kiểm đã có; test PASS chỉ xác nhận phạm vi khai báo |
| Scheduler | No-early, conservation, cap/shared; giữ mọi chuyến; phân biệt slot hết hạn và chưa cấp | slot trace và group/period metrics hiện có |
| Search | v(0) thật; DP reachable states/ties; pha1 proxy; pha3 restricted; no-feasible status | source audit/oracle; không suy thành global Eq6 |
| So sánh | Cùng scenario/scope/giá/beta; đối chứng nêu raw, rounding, tie và thông tin sử dụng | Rate/Need*/literal được tách; E1 hai baseline trùng được công bố |
| Diễn giải | Báo cả Cost, TD, L, nhóm, quota0/max, hai recovery, C/q/n và nhạy cost-ID | không che trade-off khi J thấp hơn |
| Nghiên cứu | Người nghiên cứu quyết định C01-C12 bằng văn bản, nêu điều kiện hoặc từ chối | mọi quyết định hiện vẫn PENDING; chữ ký/ngày để trống |
| Phát hành | Phạm vi kết luận khớp quyết định; có limitation/source/version và review cuối | giữ exploratory cho tới khi có quyết định phát hành riêng |

Đề xuất mọi báo cáo sử dụng benchmark này phải nêu tối thiểu:

- Đây là hai fixture tổng hợp xác định, biết trước request/capacity/type-cost;
  chưa có dữ liệu nhiều ngày, ngẫu nhiên, bất định, inference thống kê hoặc
  xác nhận nghiệp vụ. E2 không phải tái lập traffic TSN thực.
- Type M/L là kinh tế; số khách150/30/rate50, vị trí ID, timing/grid và fixed
  cohort113/112 là giả định/chuyển thể cần duyệt. Kết quả nhạy type placement
  không bị che bởi việc tổng128/16 giữ nguyên.
- Cost_ctl là proxy mục tiêu; Cost_all bổ sung; không đồng nhất dynamic F_ctl,
  AF, CTOT hoặc mọi delay với tác động của suy giảm. J có đơn vị hỗn hợp.
- Eq5 có floor, Eq8 exact; bất nhất60/8, dấu no-early, cap< so<=, zero-resource
  initialization, separator T>2 và cross-period spacing được dẫn nguồn.
- Need* thay K_g bằng C_j là TSN adaptation; rounding/tie chưa do paper quy
  định đầy đủ; literal underallocates; Rate=Need* ở E1.
- E-MIT là restricted three-stage, giữ selected aggregate totals và một tie
  representative. Không viết “tối ưu toàn cục Eq6”, “E-MIT luôn tốt hơn” hoặc
  kết luận thực tế chỉ từ hai fixture và sáu bộ giá.
- G4/G5 E2 quota0/max delay và mọi đánh đổi phục vụ nhóm; L/J không đo công
  bằng. Capacity usage có C/q/n, cửa sổ và mẫu số; hai recovery báo song song.

Kết quả223 tests PASS và oracle được **kế thừa từ** scientific review; bản
dự thảo không tuyên bố chạy lại chúng. Công việc soạn hợp đồng chỉ đọc nguồn
và tạo tài liệu mới; không gọi mô phỏng, generator hoặc writer báo cáo cũ.
Nếu còn quyết định C01-C12 chưa duyệt, có thể lưu mã/input/output như benchmark
thăm dò nhưng chưa phát hành kết luận so sánh nghiên cứu chính thức.

Nguồn: [scientific acceptance pending](docs/SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md),
[scientific review, Mục 7-8](docs/SCIENTIFIC_REVIEW_REPORT.md),
[audit report](docs/E1_E2_AUDIT_REPORT.md),
[manifest243 tệp](results/report_package_v1/verification/PRE_REPORT_MANIFEST.json).

## 9. Sổ quyết định C01-C12 và điều kiện phát hành

Mỗi dòng cần quyết định cụ thể của người nghiên cứu: chấp nhận phạm vi đề
xuất, chấp nhận có điều kiện, hoặc yêu cầu thay đổi/từ chối. Ô ghi nhận,
chữ ký và ngày bên dưới cố ý để trống. Không có checkbox được đánh sẵn.

| ID | Nội dung cần quyết định | Đề xuất trình duyệt | Trạng thái hiện tại |
| --- | --- | --- | --- |
| C01 | Mục tiêu/phạm vi | TSN ARR reference, năm abstract groups/gates; câu hỏi Mục1; không claim khai thác thực | **PENDING_RESEARCHER_REVIEW** |
| C02 | Scenario/timing | E1 D(4,4,4,3,3), E2 D(5,5,5,2,1),144;12 kỳ; exact midpoint/stagger/offset; giới hạn đại diện | **PENDING_RESEARCHER_REVIEW** |
| C03 | Type theo ID | E1 V2 ATR(4,3,3,3,3), E2(5,4,4,2,1); pair/rotation/ID và báo nhạy; V1 chỉ lịch sử | **PENDING_RESEARCHER_REVIEW** |
| C04 | Cost/passenger | Economic M/L,2916/208;150/30 khách;50/giờ;10416/1708; đơn vị paper và đổi phút/60 | **PENDING_RESEARCHER_REVIEW** |
| C05 | Cohort và Cost scope | Fixed113/112 từ same-scenario normal; xếp144 trước lọc; Cost_ctl cho J, Cost_all bổ sung; không dynamic F_ctl | **PENDING_RESEARCHER_REVIEW** |
| C06 | DP, v(0), tie và restricted stages | Aggregate grid120/A; zero thật; complete DP states; lex một representative; pha3 giữA; no-feasible được báo | **PENDING_RESEARCHER_REVIEW** |
| C07 | Baseline/rounding | Rate và Need* TSN cho so sánh chính; literal diagnostic; Hamilton/lex vs half-up; new-demand share | **PENDING_RESEARCHER_REVIEW** |
| C08 | L/J | Eq12 có first recovery, không onset; alpha=beta1; raw Cost/L; mixed units; beta nhạy riêng | **PENDING_RESEARCHER_REVIEW** |
| C09 | Recovery | Báo first-zero và sustained-excess theo cuối kỳ, mốc240, last admission riêng; không tự gán Eq4/CTOT | **PENDING_RESEARCHER_REVIEW** |
| C10 | Fairness/phục vụ/capacity | Chấp nhận hoặc ghi điều kiện về quota0/max134/88; mô tả nhóm, C/q/n; chưa có fairness score hay constraint mới | **PENDING_RESEARCHER_REVIEW** |
| C11 | Globality/khái quát | Restricted optimum; chỉ hai deterministic fixtures/sáu bộ giá; không global theorem, thống kê hoặc ưu thế thực tế | **PENDING_RESEARCHER_REVIEW** |
| C12 | Nghiệm thu/phát hành báo cáo | Tiêu chí/disclosures Mục8; quyết định riêng về kết luận được phép phát hành và nhãn trạng thái | **PENDING_RESEARCHER_REVIEW** |

| ID | Quyết định và điều kiện của người nghiên cứu | Chữ ký người nghiên cứu | Ngày |
| --- | --- | --- | --- |
| C01 | ____________________ | ____________________ | ____________________ |
| C02 | ____________________ | ____________________ | ____________________ |
| C03 | ____________________ | ____________________ | ____________________ |
| C04 | ____________________ | ____________________ | ____________________ |
| C05 | ____________________ | ____________________ | ____________________ |
| C06 | ____________________ | ____________________ | ____________________ |
| C07 | ____________________ | ____________________ | ____________________ |
| C08 | ____________________ | ____________________ | ____________________ |
| C09 | ____________________ | ____________________ | ____________________ |
| C10 | ____________________ | ____________________ | ____________________ |
| C11 | ____________________ | ____________________ | ____________________ |
| C12 | ____________________ | ____________________ | ____________________ |

Lớp phê duyệt lịch sử cần được giữ đúng phạm vi: tài liệu R1-R6 cũ ghi phê
duyệt nguyên tắc và còn chi tiết chờ xem; JSON V2 ghi
`USER_APPROVED_BALANCED_R2_FIXED113_TSN_PROVISIONAL_BASELINE_RULES` và các
quyết định cụ thể của benchmark E1 hiện hành. E2 tiếp tục có trạng thái
`EXPLORATORY_NOT_FINAL`. Scientific acceptance pending giải thích vì sao các
phê duyệt đó chưa nghiệm thu tính tương đương Huang, tính đại diện thực tế
hoặc kết luận nghiên cứu chính thức. Bản dự thảo không thu hồi lịch sử,
không mở rộng thành blanket approval và không viết lại status cũ.

Trước phát hành kết luận nghiên cứu, đề xuất người nghiên cứu ghi quyết định
theo từng C01-C12 và phạm vi câu chữ được phép dùng. Nếu yêu cầu đổi data,
cohort, comparator, fairness hoặc search space, phải lập phiên bản/tác vụ
riêng, giữ benchmark hiện tại nguyên vẹn và kiểm chứng biến thể; chữ ký trên
tài liệu không tự thực thi thay đổi. C12 chưa ký thì tài liệu vẫn **DRAFT**,
kết quả vẫn **EXPLORATORY_NOT_FINAL**.

Nguồn trạng thái: [R1-R6 lịch sử](docs/TSN_RESEARCH_CONTRACT_R1_R6_v1_REVIEW.md),
[V2 contract hiện hành](config/research_contract_v2_BALANCED_REVIEW.json),
[E2 contract](config/E2_SKEW_EXPLORATORY.json),
[acceptance pending](docs/SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md).
