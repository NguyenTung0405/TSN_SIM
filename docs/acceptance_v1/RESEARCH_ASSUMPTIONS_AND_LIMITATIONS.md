# Giả định và giới hạn nghiên cứu TSN_SIM trong hồ sơ nghiệm thu v1

**EXPLORATORY_NOT_FINAL.** Tài liệu mô tả benchmark đã đóng băng và giới hạn
của bằng chứng hiện có. Đây là giải trình để người nghiên cứu quyết định,
không phải phê duyệt tham số hoặc kết luận nghiên cứu.

Nguồn thẩm quyền hiện tại là [yêu cầu người nghiên cứu](verification/REQUEST_USER_PROVIDED.txt)
và [bản ghi provenance](verification/REQUEST_PROVENANCE.json): C01 đã được
xác nhận **về nguyên tắc** cho mô hình phân khu tổng hợp tham chiếu TSN ARR;
C02–C12 vẫn **PENDING_RESEARCHER_REVIEW**. Không có chữ ký, ngày phê duyệt
chính thức hoặc chấp thuận của GVHD được suy ra. Các chuỗi USER_APPROVED
trong JSON/báo cáo cũ được giữ như lịch sử fixture, không là nghiệm thu cấp1
hiện tại. Đề xuất ACCEPT_WITH_CONDITIONS/REVISE trong hồ sơ này là của Codex.

[Hợp đồng đề xuất mới](RESEARCH_CONTRACT_V1_ACCEPTANCE_PROPOSAL.md) là lớp
bổ sung cho [DRAFT gốc, đủ chín mục](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md).
[Ma trận C01–C11](C01_C11_DECISION_MATRIX.md) giữ đánh giá đủ tám trường;
[phiếu quyết định](RESEARCHER_SIGNOFF_SHEET.md) để người nghiên cứu ghi nhận.

<a id="a01"></a>

## 1. Phạm vi, nguồn và tính đại diện — C01–C02

Phạm vi đã thống nhất nguyên tắc: nghiên cứu, mô phỏng và đánh giá E-MIT trên
mô hình phân khu **tổng hợp** có tham chiếu TSN ARR, không tái hiện chính xác
khai thác Tân Sơn Nhất. VVTS, RWY25L/R và vintage AIP01/10/2026 là bối cảnh;
VVLT RWY23L không được mô phỏng. Không suy ra mô hình ATS sector đã kiểm
chứng, STAR khai thác, real FPL, gate bàn giao ATS, CTOT/ETOT hoặc phân cách.

Năm nhóm là `ABSTRACT_FLOW_GROUP`; các gate M_G1…M_G5 là mốc nghiên cứu.
[groups.csv](../../data/groups.csv) và [scenario E1](../../config/scenario.json)
ghi lựa chọn thiết kế, không cung cấp phép hiệu chỉnh từ traffic quan trắc
hay chứng minh năm nhóm chính là cấu trúc điều hành TSN. Tham khảo STAR/AIP
không biến các nhóm đó thành đơn vị khai thác được xác nhận. Năng lực23/12,
caps5/5/5/4/4, budget8 và tỷ lệ0.5 là **tham số giả định**, không phải năng lực
ATS công bố hay kết quả đo thực nghiệm. C02 cần bổ sung lý do chọn benchmark
và chấp nhận giới hạn đó; tài liệu hiện có chưa cung cấp căn cứ thực nghiệm.

| Tham số, thứ tự G1–G5 | E1 balanced V2 | E2 frozen |
| --- | --- | --- |
| Nhu cầu mới mỗi kỳ hoạt động | (4,4,4,3,3) | (5,5,5,2,1) |
| Tổng nhu cầu |18 mỗi kỳ ×8 kỳ =144 |18 mỗi kỳ ×8 kỳ =144 |
| Tổng theo nhóm |(32,32,32,24,24) |(40,40,40,16,8) |
| Cap nhóm K |(5,5,5,4,4) |như E1 |
| Sector C_j, j=0…11 |(23,23,12,12,23,23,23,23,23,23,23,23) |như E1 |
| Gate |(M_G1,M_G2,M_G3,M_G4,M_G5) |như E1 |
| ID |TSNF001…TSNF144 |E2F001…E2F144 |
| G4/G5 |cap4+4, budget8, rho0.5 cố định, không vay |như E1 |

Thời gian là phút từ gốc0;12 kỳ `[60j,60(j+1))`, j=0…11; nhu cầu mới j=0…7,
dừng ở480; đánh giá `[0,720)`. Suy giảm `[120,240)` ở j2/3, phục hồi năng lực
từ240 ở j4. Với cap4+4, `q4+q5<=8` dư về toán học; không có borrowing động.
Không dùng cột nhu cầu E1 trong groups.csv để thay D của E2.

Generator xác định `MIDPOINT_STRATIFIED_STAGGER_V02`:

```text
a(g,j,r) = 60*j + (r+0.5)*60/D_g + offset_g
j=0..7; r=0..D_g-1; offset=(-2,-1,0,1,2) phút
```

| Nhóm | E1: thời điểm trong kỳ, phút | E2: thời điểm trong kỳ, phút |
| --- | --- | --- |
| G1 |5.5,20.5,35.5,50.5 |4,16,28,40,52 |
| G2 |6.5,21.5,36.5,51.5 |5,17,29,41,53 |
| G3 |7.5,22.5,37.5,52.5 |6,18,30,42,54 |
| G4 |11,31,51 |16,46 |
| G5 |12,32,52 |32 |

E1 giữ roster ID gốc. E2 cấp ID sau sort `(request,group,rank)`; scheduler
sort `(request,flight_id)`. Đây không phải mẫu ngẫu nhiên/quan trắc. Slot chỉ
sớm hơn request2 phút có thể hết hạn; lựa chọn pha grid có ảnh hưởng kết quả.
Chưa có nghiên cứu đại diện nhiều ngày hoặc nhạy timing/grid phase đầy đủ.

Nguồn: [DRAFT gốc Mục1–2, dòng20–116](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md),
[E1 request](../../data/flights_E1_timing_provisional_144.csv),
[capacity E1](../../data/capacity_by_period.csv), [E2 contract](../../config/E2_SKEW_EXPLORATORY.json)
`/scenario`, [E2 report Mục2](../E2_RESEARCH_REPORT.md).

<a id="a02"></a>

## 2. Type theo nhóm, kỳ và ID; chi phí/hành khách — C03–C04

Mỗi scenario có128 A320/16 ATR72, mỗi kỳ nhu cầu16/2. Đây là roster kinh tế
tổng hợp, không phải đội tàu hay tải khách TSN quan trắc. E1 hiện hành là
**balanced V2**; bảng V1 mỗi chuyến thứ9, dồn ATR ở G3/G4, chỉ là lịch sử.
Không dùng V1 hoặc sensitivity V1 để thay kết quả E1 V2.

| Scenario | ATR theo G1–G5 | A320 theo G1–G5 |
| --- | --- | --- |
| E1 V2 |(4,3,3,3,3) |(28,29,29,21,21) |
| E2 |(5,4,4,2,1) |(35,36,36,14,7) |

| Kỳ j | Hai nhóm đặt ATR của E1 V2 | Hai nhóm đặt ATR của E2 |
| --- | --- | --- |
|0 |G1,G2 |G1,G2 |
|1 |G3,G4 |G3,G1 |
|2 |G5,G1 |G2,G3 |
|3 |G2,G3 |G1,G4 |
|4 |G4,G5 |G2,G3 |
|5 |G1,G2 |G1,G5 |
|6 |G3,G4 |G2,G4 |
|7 |G5,G1 |G3,G1 |

Trong bucket `(group,kỳ)`, sort `(a_f,ID)` rồi chọn vị trí zero-based
`(số lần nhóm đã được chọn ở kỳ trước + chỉ số nhóm G1=0..G5=4) mod D_g`.
E2 tổng ATR theo nhóm dùng Hamilton tỷ lệ nhu cầu, tie tên nhóm tăng dần.
Cặp nhóm và rotation đã đóng băng, không được gọi là kết quả ước lượng.

Các ID ATR (các ID còn lại trong144 là A320):

- E1: TSNF001,TSNF007,TSNF022,TSNF031,TSNF042,TSNF046,TSNF066,TSNF072,
  TSNF081,TSNF089,TSNF101,TSNF106,TSNF111,TSNF123,TSNF131,TSNF140.
- E2: E2F001,E2F006,E2F022,E2F028,E2F045,E2F050,E2F062,E2F069,
  E2F085,E2F090,E2F101,E2F102,E2F113,E2F125,E2F129,E2F142.

| Proxy kinh tế | Aircraft/giờ | Khách thường giả định | Chi phí/khách/giờ (paper units) | Tổng/giờ |
| --- | ---: | ---: | ---: | ---: |
|A320→M |2916 |150 |50 |10416 |
|ATR72→L |208 |30 |50 |1708 |

Huang Table3, trang in6, cho H4167/M2916/L208 mỗi giờ; Eq11 trang5 cho
ordinary50 và important100 mỗi người/giờ. Việc chọn150/30 khách,128/16 và
gán A320→M/ATR72→L vẫn là giả định TSN; nguồn chưa cung cấp hiệu chỉnh kinh
tế thực nghiệm cho chúng. M/L ở đây **không là wake class**; không suy ra
separation từ roster này. Đơn vị paper không được tự gọi là VND/USD.

Sáu shadow cost cases/scenario: Reference, Aircraft-only, Uniform A320 proxy,
Uniform ATR proxy, Rotate+1, Rotate+2. Chúng giữ ID/request/cohort/capacity,
không là sáu ngày bay. Uniform là kinh tế giả định; aircraft-only chủ ý bỏ
thành phần hành khách đã biết, không đặt missing data=0. Rotation giữ tổng
128/16 và bucket counts nhưng có thể đổi composition kinh tế trong cohort.
E1 đổi kế hoạch/TD khi rotate: tổng128/16 không đủ xác định kết quả. Passenger
component khoảng72% reference Cost_ctl ở hai fixture; chưa thể coi150/30/rate50
là chi tiết không ảnh hưởng. Chỉ so kế hoạch với reference **được định giá
lại cùng bộ giá**; giảm giá làm Cost giảm không chứng minh schedule tốt hơn.

Nguồn: [DRAFT Mục3, dòng118–189](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md),
[E1 V2 cost](../../data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv),
[E2 cost](../../data/e2/costs_E2_EXPLORATORY.csv),
[V2 contract](../../config/research_contract_v2_BALANCED_REVIEW.json) `/aircraft_proxy`,
[scientific report Mục4](../SCIENTIFIC_REVIEW_REPORT.md).

<a id="a03"></a>

## 3. Cohort, Cost và event — C05

```text
d_f=s_f-a_f>=0 phút, tại abstract gate
w_f=aircraft_hourly_f + sum_p(passenger_count_f,p*passenger_hourly_f,p)
Cost(S)=sum_(f in S) w_f*d_f/60
F_ctl_proxy_TSN={f: a_f>=120 OR s_f^(same-scenario all-normal)>=120}
Cost_ctl=Cost(F_ctl_proxy_TSN); Cost_all=Cost(all144)
```

All-normal dùng cùng144 request của scenario, cap nhóm(5,5,5,4,4), sector23
trong12 kỳ và cùng scheduler. Cohort đóng băng trước tối ưu; không chọn lại
theo kết quả phương pháp, beta, giá hoặc recovery. Xếp lịch **đủ144 trước
khi lọc chi phí**: chuyến ngoài cohort vẫn chiếm slot.

| Scope | E1 V2 | E2 |
| --- | --- | --- |
|ID trong cohort |113 |112 |
|Post-onset |108 |108 |
|Carry-in |TSNF032…TSNF036,5 |E2F033…E2F036,4 |
|N_ctl theo G1–G5 |(25,25,25,19,19) |(31,31,31,13,6) |
|Ngoài cohort |31 |32 |

Huang Eq1 trang3 dùng `T_fc=T_imb+T_rec`; Eq10 trang5 xác định F_ctl theo
flow-control time. Fixed113/112 chưa được chứng minh tương đương dynamic
F_ctl khi T_rec thay đổi. Cost_ctl là proxy mục tiêu; Cost_all144 là chỉ tiêu
bổ sung, không thay trong J. `d_f` không là ground delay/CTOT thật. Cột thập
phân hiển thị không thay hourly coefficients exact trong tính toán.

Nếu bất kỳ chuyến chưa phục vụ trong720 phút, phải giữ ID/unfinished/censor;
không công bố Cost_ctl/Cost_all/TD_ctl/TD_all/J đầy đủ như tổng hữu hạn hoặc
coi delay thiếu bằng0. Lọc cohort không được che censor ngoài cohort.

Nguồn: [DRAFT Mục4, dòng191–245](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md),
[fixed113](../../data/control_cohort_TSNR3_FIXED113_REVIEW.csv),
[frozen112](../../data/e2/control_cohort_E2_EXPLORATORY.csv),
[objectives.py](../../tsn_sim/objectives.py) dòng119–186;
[audit Mục2](../E1_E2_AUDIT_REPORT.md).

<a id="a04"></a>

## 4. MIT, slot, caps và ba pha — C06/C11

Huang Eq5 trang4: `MIT=max(floor(tau/(2*q)),pair_separation)`; Table2 trang5
cho separation bằng giây, phải đổi sang phút. Eq8 trang5: `slot_span=tau/q`,
không floor. q4 cho countMIT7 phút, slot15 phút. q0 không có slot/admission,
MIT NA, không chia0. Prose trang5/Fig4 trang6 dùng60/8=7 trái exact7.5;
TSN chọn Eq8 exact. Slot `60j+k*60/q`, k=0…q−1; FSFS `(a_f,ID)` và slot>=a_f;
slot trống hết hạn, không carry/vay. Constraint(1) trang4 in `t_c>t_e`, bước(c)
trang5 cho at-or-later; đây là bất nhất nguồn, không phải Eq1 về T_fc.

Ràng buộc TSN: số nguyên `0<=n_gj<=q_gj<=K_g`, `sum_g q_gj<=C_j`,
`q4j+q5j<=8`. E-MIT dùng equality `sum q=C_j` trong kỳ suy giảm. Eq7 in
`q<K`, Algorithm1 aggregate guard cho equality; TSN `<=K` là lựa chọn công
khai. Validator cho underallocation ở diagnostic không làm literal trở
thành đối chứng capacity-matched. Admission có thể thấp hơn quota.

Pha1 theo §4.1/Eq13/Fig5 trang6, Algorithm1 trang7:

```text
SC=C_2+C_3=24
min sum_g v_g(A_g), A nguyên, 0<=A_g<=2*K_g, sum A=24
aggregate slots:120+k*120/A_g trên một cửa sổ[120,240), khiA_g>0
V_0(0)=0; V_0(s>0)=infinity; V_i(0)=sum_(g<=i) v_g(0)
V_i(s)=min_a [V_(i-1)(s-a)+v_i(a)] trên bounds khả thi
```

Prefix trước120 và recovery240…720 dùng grid60/K từng kỳ. `v(0)` là chi phí
recovery-only thật, không zero giả. Missing/nonfinite/censored là NOT_READY.
Khởi tạo này làm rõ phần Algorithm1 không cho mọi giá trị số. Pha1 không
chứa L/beta và không tối ưu ngầm mọi per-period split; proxy grid khác grid
cuối. Ties giữ một vector A nhỏ nhất lex, thứ tự G1…G5.

Pha2 theo Algorithm2/Fig6 trang7–8; với đúngT2, các cặp `(k,A-k)` có
`max(0,A-K)<=k<=min(K,A)` trùng tập một separator. VớiT>2, distinct separators
khác full weak compositions; Fig6 có6 thay vì10 choN3/T3. Không im lặng
mở rộng sang weak compositions hoặc literal-copy pseudocode có lỗi chỉ số.

Pha3 §4.3/Fig7/Eq14 trang8–9 chỉ xét candidate giữ selectedA, caps và sector
equality, tie lex tuple. Không có tổ hợp thì INFEASIBLE, không retry tổng
khác. E1 có hai min proxy `(6,5,6,4,3)/(6,6,5,4,3)`, engine giữ vector đầu;
E2 unique `(8,8,8,0,0)`. Oracle đúng min proxy và conditional J **không** suy
ra global optimum Eq6. Counterexample TEST_ONLY trong source audit cho J25
so với kế hoạch khả thi bị loại J7; đây không phải kết quả mới của TSN.

Eq5 helper và Eq8 scheduler không giải quyết continuous pair separation qua
ranh giới kỳ, wake, quỹ đạo, bàn giao hay safety. Không dùng schedule này làm
chứng minh an toàn ATC. Không triển khai Section5 constant-per-period DP variant.

Nguồn: [DRAFT Mục5.1–5.3, dòng247–345](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md),
[PDF Huang](../../references/Huang_et_al_2019.pdf),
[source audit Mục1–8](../HUANG_STEP02_DISCREPANCIES.md),
[emit.py](../../tsn_sim/emit.py) dòng172–257,274–401;
[objectives.py](../../tsn_sim/objectives.py) dòng89–116,169–217;
[phase1 oracle](../../results/scientific_review/verification/phase1_oracle.json)
`/scenarios`, `/paper_scope`, `/TEST_ONLY_manual_checks`.

<a id="a05"></a>

## 5. L/J và bất nhất mới của nguồn — C08

Huang Eq12 trang6 in `L_g=sum_(j=1..T_imb)(q_g,j+1-q_g,j)^2`. Khi endpoint
q_g,T+1 được hiểu là quota đầu phục hồi theo constraint(2) trang4, TSN dùng:

```text
L=sum_g[(q_g,3-q_g,2)^2+(K_g-q_g,3)^2] # zero-based; q_g,4=K_g
J=alpha*Cost_ctl+beta*L; ca chínhalpha=beta=1
```

Không cộng normal→first degraded. L đo biến động quota, không đo phút hồi
phục, fairness hay tải công việc controller đã hiệu chỉnh. Eq6 trang4 có
weights; Eq14 trang8 viếtCost+L. Unit weights phù hợp biểu thức Eq14 nhưng
không tự tạo exchange rate kinh tế được kiểm chứng. J có đơn vị hỗn hợp,
không là tiền. Beta0/1/100/1000 là sensitivity đã khai báo, không so J khác
beta/giá/cohort/scope/scenario như cùng một thang. Stage1 bỏ beta, do đó tăng
beta không mở lại tổng quota giữa nhóm hoặc tự chữa zero allocation.

**Bất nhất nguồn cần bổ sung công khai:** Table7 trang12–13 báo Load0 cho
special-case DP; đoạn §6.5 tiếp ở trang13 giải thích vì các kỳ suy giảm dùng
cùng quota. Với first-recovery endpoint, cùng quota suy giảm chỉ triệt tiêu
biến động **bên trong** suy giảm, không triệt tiêu bước về normal.

Đối chiếu đại số từ **số in trong paper**, không chạy TSN: Table6 trang12,
C1=C2=31, special DP dùng q=(8,8,12,3) ở hai kỳ; normal=(16,12,15,5) từT2.
Nếu tính Eq12 recovery-inclusive thì:

```text
L=(16-8)^2+(12-8)^2+(15-12)^2+(5-3)^2=64+16+9+4=93
Table7 trang13, dòng31/31: DP Load=0
```

Load0 phù hợp biến động chỉ trong suy giảm hoặc endpoint khác chưa giải
thích; **không khẳng định chủ ý tác giả**. Lựa chọn TSN recovery-inclusive là
một diễn giải có tên, cần researcher quyết định; không gọi nó là tái hiện
đồng nhất mọi thí nghiệm Huang. Tài liệu nguồn cũ chưa nêu rõ mâu thuẫn
Table7; ghi mới này giữ nguyên engine và source audit. Không tạo kết quả mới,
không thêm variant Section5 hay đổi boundary âm thầm.

Nguồn: [PDF trang4,6,8,9,12–13](../../references/Huang_et_al_2019.pdf),
[DRAFT dòng319–332](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md),
[objectives.py](../../tsn_sim/objectives.py) dòng70–86 (có cả hai convention),
[scientific report dòng181–184,228](../SCIENTIFIC_REVIEW_REPORT.md),
[beta audit](../E1_E2_AUDIT_REPORT.md) Mục7.

<a id="a06"></a>

## 6. Đối chứng và thông tin sử dụng — C07

| Phương pháp | Raw ở kỳ suy giảm | Quy tắc nguyên hiện hành | E1/E2 quota |
| --- | --- | --- | --- |
|Rate Huang integerized |(C_j/23)*K_g |Hamilton có cap, tie G1…G5 |cả hai(3,3,2,2,2) |
|Need* TSN adaptation |share_gj*C_j |Hamilton có cap, tie G1…G5 |E1(3,3,2,2,2);E2(4,3,3,1,1) |
|Need literal diagnostic |share_gj*K_g |independent nearest half-up |E1(1,1,1,1,1);E2(1,1,1,0,0) |

Huang §6.2 trang9 in Rate và **Need=share*K_g**. Need*=share*C_j là chuyển
thể TSN, không sửa lặng lẽ công thức in. Share TSN là new requests trong kỳ
chia tổng18, không cộng backlog. Hamilton floor trước, phần còn lại theo dư
giảm dần và tie tên nhóm tăng; paper không quy định đủ integerization/tie.

Rate raw=(60/23,60/23,60/23,48/23,48/23); E2 Need* raw=
(10/3,10/3,10/3,4/3,2/3). E1 Rate/Need* trùng một plan/schedule, không là hai
bằng chứng đối chứng độc lập. Literal cấp10/24 E1 và6/24 E2; thiếu cấp có thể
làm tăng Cost. Rate half-up E2 tổng13/12 là INVALID, không được ngầm repair.
Need* reverse tie E2 đổi Cost_ctl697428.67→778827.47 ở cùngfixture; tie choice
có ảnh hưởng vật chất. Bộ đối chứng chính cần lý do trước kết luận chính thức.

Cùng scenario giữ request/attrs/cohort/scheduler/horizon/caps/signature;
E-MIT dùng thông tin request/type/cost chi tiết offline, Rate dùng cap ratio,
Need* dùng demand share. Cùng input không bảo đảm thông tin khai thác ngang
nhau hay tính phù hợp đối chứng. Chưa chấp nhận khoa học chỉ vì số học khớp.

Nguồn: [DRAFT Mục6, dòng347–387](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md),
[baselines.py](../../tsn_sim/baselines.py) dòng18–111,
[E2 report Mục5–6](../E2_RESEARCH_REPORT.md),
[baseline consistency](../../results/e1_e2_audit/BASELINE_CONSISTENCY_EXPLORATORY.csv).

<a id="a07"></a>

## 7. Chỉ tiêu, hai recovery, nhóm và capacity — C09–C10

TD=Σd_f; AF=Σ1(d_f>0); mean=TD/N gồm zero delay; affected mean=TD/AF riêng;
sector mean=ΣTD/ΣN. **Huang AD ở trang10 là TD/AF**, không được gán AD của
paper cho main meanTD/N. Khi AF=0 hoặc scope rỗng, ratio không xác định là
null. AF_all=144 ngay ở all-normal trong cả hai fixture, nên không phân biệt
tác động suy giảm. All-normal TD_all E1=984/E2=1168; không quy toàn bộ delay
của kế hoạch suy giảm cho cú sốc capacity.

Với B_gj backlog cuối kỳ, quan sát t_j=60(j+1), từ j4:

1. First-zero: biên đầu B=0; ở sector tổngB=0. Không đòi zero mãi về sau.
2. Sustained-excess: biên đầu mà mọi k>=j còn trong horizon và mọi nhóm có
   B_gk<=B_normal_gk; không chỉ so sector-total để che excess của nhóm khác.

Hai duration lấy biên−240; báo last admission riêng. E1 E-MIT excess420,
first-zero540; E2 G4 excess360,zero540; G5zero300 nhưng last admission465.
“Sustained” chỉ xét đến720; biên60 phút không là timestamp chuyến cuối. Đây
là **scheduler observations**, chưa tương đương recovery Eq4 trang3 hoặc
T_fc/CTOT thật. Phải báo cả hai, không chọn định nghĩa cho ranking thuận lợi.

E2 E-MIT G4/G5 quota0 trong cả120 phút suy giảm; max delay134/88, end-period
max backlog5/2. G4 E2F033:106→240,134 phút gồm carry-in trước onset;
G5 E2F047:152→240,88 phút. Tất cả144 hoàn tất; điều đó không chứng minh công
bằng hoặc mức chậm nghiệp vụ chấp nhận được. Chưa có tiêu chí researcher về
minimum service, max wait hoặc fairness. Chỉ chấp nhận mô tả burden có điều
kiện; nếu yêu cầu thêm ràng buộc thì phải là tác vụ/phiên bản riêng.

```text
C-sum(q) = chưa phân bổ
sum(q)-n = đã phân bổ nhưng slot không dùng
C-n = [C-sum(q)]+[sum(q)-n]
usage_allocated=n/sum(q); usage_capacity=n/C; mẫu số0 trảnull
```

Trong hai kỳ E2: E-MIT dùng24/24 quota, Rate21/24, Need*23/24; literal cấp/dùng
6/24. Bốn idle slots của Rate/Need* đều có next request chưa đến, không có
flight ready bị bỏ: Rate120/150 trước152,210 trước212; Need*120 trước152.
Không tự dời slot150 sang152 hay cho nhóm khác dùng. Toàn horizon, ba phương
án chính cấp254 và nhận144; utilization56.69% không tự phản ánh chất lượng
trong suy giảm. Literal n/q cao hơn do mẫu số thấp, không chứng minh tốt hơn.
G4/G5 suy giảm0/0 không phải0% hay100%, phải null. Phútq0 đếm kỳ nguyên60,
max end-period backlog không là queue peak liên tục.

Nguồn: [DRAFT Mục7, dòng389–452](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md),
[audit Mục2,4–6](../E1_E2_AUDIT_REPORT.md),
[group metrics](../../results/scientific_review/REFERENCE_GROUP_METRICS_EXPLORATORY.csv)
dòng48–51,
[sector metrics](../../results/e1_e2_audit/SECTOR_METRICS_EXPLORATORY.csv)
dòng2/6,
[idle slots](../../results/scientific_review/UNUSED_DEGRADED_SLOTS_EXPLORATORY.csv),
[recovery code](../../tsn_sim/research_audit.py) dòng95–117.

<a id="a08"></a>

## 8. Globality, khái quát và nguyên nhân suy giảm — C11

Chỉ hai fixture xác định, biết trước request/capacity/type-cost; sáu bộ giá
không thay thế nhiều ngày hoặc uncertainty. Chưa có inference thống kê,
external validation, operational validation hay causal validation. E1/E2
đồng thời khác demand, timing, ID/type placement và cohort; chênh Cost/J giữa
chúng không cô lập tác động của skew demand. Oracle chứng minh phép tính và
min trong miền đã định nghĩa, không global Eq6 hoặc ưu thế thực tế.

Có thể nghiên cứu nguyên nhân khác thời tiết **ở mức trừu tượng capacity
ngoại sinh**: §2.3 trang3/Eq7 trang4 nhận C_j suy giảm làm input, không ước
lượng cơ chế thời tiết→capacity. Nếu cùng input, đổi tên nguyên nhân không
đổi phép tính. Đây không là chứng minh hai nguyên nhân có cơ chế nghiệp vụ
tương đương. Sự cố thiết bị, nhân lực hay đóng đường băng có thể đổi caps,
luồng khả thi và restoration; mô hình hiện tại chưa xác minh chúng. Cần nêu
rõ giả định capacity cho từng ca, không gọi mô hình hiện tại là causal model
của disruption hoặc khuyến nghị điều hành TSN.

Nguồn: [DRAFT Mục8, dòng454–500](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md),
[scientific report Mục7](../SCIENTIFIC_REVIEW_REPORT.md),
[audit dòng315–331](../E1_E2_AUDIT_REPORT.md),
[PDF Huang trang3–4,9](../../references/Huang_et_al_2019.pdf).

<a id="a09"></a>

## 9. Điều kiện công bố và trạng thái hiện tại — C12

Đề xuất Codex: C01/03/05/06/09/10/11 ACCEPT_WITH_CONDITIONS;
C02/04/07/08 REVISE ở lý do, định nghĩa và cách diễn giải tài liệu. Các REVISE
không ra lệnh sửa data/engine/cohort/weights. C02 cần lý do benchmark và
giới hạn đại diện; C04 cần lý do economic mapping/passengers/scaling; C07
cần chọn comparator và lý do rounding/information; C08 cần giải trình
endpoint/Table7 và mixed units. Các thiếu căn cứ chưa tự được lấp bằng test.

C01 thực tế chỉ xác nhận nguyên tắc phạm vi theo yêu cầu. C02–C12 thực tế
vẫn PENDING; không dòng đề xuất nào được tự ghi APPROVED. Hồ sơ cấp2 tối đa
READY_FOR_RESEARCHER_SIGNOFF khi hoàn tất review, không FINAL_RESEARCH_CONCLUSIONS.
Phát hành kết luận chính thức cần quyết định riêng C12, chỉ rõ câu chữ/scope,
các điều kiện C02–C11 và phiên bản tài liệu. Không có phê duyệt GVHD được suy ra.

Các số tests223/185 protected của scientific review và233/243 của reporting
là bằng chứng lịch sử theo phạm vi riêng, không phê duyệt giả định. Lượt
nghiệm thu hiện tại có [manifest305 tệp](verification/PRE_ACCEPTANCE_MANIFEST.json);
logs/verification mới được báo riêng bởi review cấp1/cấp2. Tài liệu này không
chạy lại tối ưu để chọn kết quả, không sửa source/report cũ, không thao tácS06.

Điều kiện tối thiểu khi dùng số thăm dò: nêu synthetic scope; đúngV2/E2;
giữ provenance/units; Cost_ctl/Cost_all và cohort; MIT/slot; Eq12/Table7;
Need* chuyển thể; restricted/ties; quota0/max134/88; C/q/n, hai recovery,
affectedmean/mean và cost-ID/beta sensitivities. Không được viết global
optimum, statistical/operational superiority hoặc safety từ các bằng chứng này.

Nguồn: [DRAFT Mục8–9, dòng454–557](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md),
[pending khoa học](../SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md),
[yêu cầu hiện tại](verification/REQUEST_USER_PROVIDED.txt),
[phiếu quyết định để trống](RESEARCHER_SIGNOFF_SHEET.md).
