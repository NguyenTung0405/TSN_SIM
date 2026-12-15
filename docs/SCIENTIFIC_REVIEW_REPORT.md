# Kiểm chứng khoa học trước khi khóa kết quả E1–E2

Ngày26/10/2026. **EXPLORATORY_NOT_FINAL**.

Kết quả kiểm chứng kỹ thuật và số học: **PASS**. Chưa đủ căn cứ khóa kết luận
nghiên cứu chính thức hoặc khẳng định E-MIT tốt hơn các phương pháp khác.
Các quyết định cần nghiệm thu được tách tại
[SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md](SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md).

## 1. Nguồn, phạm vi và bảo toàn

Đã đọc báo cáo kiểm toán E1–E2, báo cáo E2, hợp đồng R1–R6 và contract V2,
đồng thời đọc lại PDF Huang2019 bằng text và ảnh trang4–9: Eqs.(5)–(14),
Algorithms1/2, Figures4/5/6/7 và Table3. Không lấy sensitivity V1 thay E1 V2.

Không sửa S06, E-MIT, scheduler, baseline, E1/E2 hoặc cohort. Không thêm
fairness/minimum-service/max-wait constraint. Không E3, GUI, CTOT hoặc đường bay.
Giữ144 request mỗi scenario, C=(23,23,12,12,23,...), K=(5,5,5,4,4), G4/G5
4+4 không vay chéo,12 kỳ; E1 dùng balancedV2/cohort113, E2 dùng frozen112.

Manifest đầu phiên bảo vệ185 tệp. Tất cả185 giữ nguyên SHA256. Chỉ thêm các
mô-đun/tracer/case helpers/tests, bảng phân tích, oracle, tài liệu và hình mới
trong TSN_SIM. Runner cũ chỉ được gọi trong bộ nhớ rồi so byte với frozen
reports; không gọi writer cũ. Không chuyển một giả định kỹ thuật thành trạng
thái researcher-approved. Sáu shadow-price cases được khai báo trước khi chạy.

## 2. Pha1: công thức proxy và nghiệm được chọn

Theo Section4.1 trang6, sector resource là SC=C2+C3=24; A_i nguyên,
0<=A_i<=2K_i, ΣA_i=24. Pha1 tối thiểu hóa Σv_i(A_i), **không có L**.

Với A_i>0, grid suy giảm là một cửa sổ duy nhất[120,240):
`s_k=120+k*120/A_i`, k=0..A_i−1. Trước120 và từ240 tới720 dùng grid từng kỳ
60/K_i. FSFS theo(request,ID), slot phải >=request. Xếp lịch mọi chuyến trước,
sau đó chỉ cộng chi phí các ID thuộc cohort cố định:

`v_i(A)=Σ_f∈cohort_i [(aircraft_hourly_f+Σ passenger_count*passenger_hourly)*(s_f−a_f)/60]`.

Đó là Eqs.(8)–(11) áp dụng theo aggregate grid của Section4.1, **không phải**
chi phí tối ưu ngầm qua mọi cách chia quota từng kỳ. A_i=0 không có slot trong
suy giảm; chuyến chờ phục hồi vẫn tạo chi phí thật. Không đặt v_i(0)=0.
Horizon/cohort/event và tie là quy ước TSN đã công bố.

Oracle stdlib/raw CSV/Fraction không import engine đã xét107811 vectors bị
chặn cho mỗi scenario, trong đó6258 có tổng24; so cả102 giá trị v_i(A) exact:

| Scenario | Minimum proxy Cost_ctl | Các tổng pha1 đồng tối ưu (G1..G5) | Đại diện dùng hiện tại |
| --- | ---: | --- | --- |
| E1 V2 | 11971547/30 =399051.5667 | (6,5,6,4,3), (6,6,5,4,3) | (6,5,6,4,3), lex |
| E2 | 1650355/3 =550118.3333 | (8,8,8,0,0), duy nhất | (8,8,8,0,0) |

Final per-period Cost_ctl tham chiếu là392955.9667 ở E1 và547941.3333 ở E2;
không yêu cầu chúng bằng proxy. Oracle xác nhận đúng min của **proxy đã định
nghĩa**, không chứng minh optimum toàn cục của Cost+L theo Eq.(6).

### Vì sao E2 cấp0 cho G4/G5

- G1..G3 có nhu cầu5=K5: backlog do suy giảm kéo dài trong lúc nhu cầu vẫn
  đến đến480. G4/G5 có nhu cầu2/1<K4 nên có dư phục hồi.
- v_G4(0)=1688512/15=112567.4667; v_G5(0)=448231/15=29882.0667. Hai nhóm
  không bị loại khỏi Cost hoặc bị xem như không có nhu cầu.
- Cho G4 đơn vị đầu tiết kiệm36883, nhưng lấy một đơn vị từ G1/G2/G3 tại8
  tốn53104.8/53913.4/53602.4. Ví dụ chuyển G1→G4 làm proxy tăng16221.8.
- G5 A1 chỉ tạo slot120, trước request152, nên v(1)=v(0). A2 tạo120/180,
  v(2)=16862.0667. Không được giả định mỗi đơn vị resource đem lợi ích tuyến tính.

E1 có hai min aggregate nhưng engine chỉ giữ một đại diện tie; phase3 không
xét lại đại diện còn lại. Tính xác định đã được kiểm chứng, nhưng chưa thể
đồng nhất với việc giữ mọi aggregate optimum hoặc với bảo đảm global J.

### Ví dụ số nhỏ và giới hạn lập luận

Oracle có fixture **TEST_ONLY**: một request ở1, hai kỳ độ dài1, recovery K2
bắt đầu2. Aggregate A1 chỉ có slot0, chuyến đợi2, cost30; chia quota(0,1)
nhận ở1, cost0. A0 cũng cost30. Một fixture khác cho thấy lọc cohort trước
khi xếp lịch làm cost sai5 thay15 vì chuyến ngoài cohort vẫn chiếm slot.
Các số này là ví dụ kiểm chứng, không phải giả định chi phí TSN.

Counterexample TEST_ONLY đã lưu trong HUANG_STEP02_DISCREPANCIES vẫn áp dụng:
hai nhóm,K=(2,2),C=(1,1),request G1=0/G2=1,cost10/30 mỗi đơn vị thời gian.
Pha1 chọn tổng(0,2), final Cost20,L5,J25; một kế hoạch khả thi bị loại bởi
tổng pha1 có Cost0,L7,J7. Chỉ cần7<25 đã bác bỏ bảo đảm toàn cục tổng quát;
không dùng ví dụ đó làm kết quả E1/E2 hoặc thuật toán mới.

## 3. Truy vết từng slot không sử dụng

Tracer độc lập dựng lại exact Eq.(8), không gọi scheduler helper để sinh slot
hay phân lịch. Sau đó so mọi ID/time/delay và admission từng group/kỳ với
scheduler giữ nguyên. **2000 slot,1152 lượt nhận đều khớp**.

848 slot không dùng gồm208 `NEXT_REQUEST_AFTER_SLOT` và640
`NO_REMAINING_REQUESTS`; không có slot trống nào có chuyến ready.
Chỉ có4 slot trống trong hai kỳ suy giảm, đều E2/G5:

| Phương pháp | Kỳ zero-based | Slot phút | Request kế tiếp | Ready tại slot | Kết quả |
| --- | ---: | ---: | ---: | ---: | --- |
| Rate | 2 | 120 | 152 | 0 | hết hạn |
| Rate | 2 | 150 | 152 | 0 | hết hạn |
| Rate | 3 | 210 | 212 | 0 | hết hạn |
| Need* TSN | 2 | 120 | 152 | 0 | hết hạn |

Request152 nhận ở180; request212 nhận ở240, slot240 thuộc phục hồi. Không
chuyển slot150 tới152 hoặc210 tới212, không vay qua nhóm. E2 hai kỳ: E-MIT
dùng24/24 quota, Rate21/24, Need*23/24; literal chỉ cấp6/24 rồi dùng đủ6.
E1 ba phương án chính dùng đủ24; literal cấp/dùng10 trong năng lực24.

**Kết luận kiểm toán triển khai:** phù hợp chính sách slot/no-early hiện tại,
chưa có bằng chứng scheduler bỏ chuyến ready hoặc làm mất quota sai quy tắc.
**Giới hạn mô hình:** slot chỉ sớm hơn request2 phút cũng có thể hết hạn.
Timing midpoint/stagger tổng hợp và grid phase ảnh hưởng so sánh. E-MIT dùng
chi tiết request/type/cost offline, Rate dùng cap ratio, Need* dùng new-demand
share; cùng input không có nghĩa mọi phương pháp khai thác cùng chi tiết.
Đây cần trình bày khi đánh giá tính phù hợp, chưa được gọi là ưu thế thực tế.

## 4. Nhạy cơ cấu kinh tế A320/ATR72

Không tạo flight scenario mới. Sáu bộ **shadow economic attributes** cho mỗi
scenario, chỉ lưu ở output mới;144 ID/request/cohort/capacity giữ nguyên.

| Case | Quy tắc |
| --- | --- |
| Reference | Nguyên bảng V2/E2: A320=2916+150*50=10416/h, ATR72=208+30*50=1708/h |
| Aircraft-only | Giữ type/rate2916/208; cố ý bỏ thành phần hành khách đã biết, không phải thay missing data bằng0 |
| Uniform A320 proxy | Mọi ID nhận cùng hypothetical economic proxy10416/h; không nói144 aircraft vật lý là A320 |
| Uniform ATR proxy | Mọi ID nhận hypothetical proxy1708/h; không nói144 aircraft vật lý là ATR72 |
| Rotate+1 | Dịch vị trí ATR kinh tế một bước trong từng bucket(group,kỳ), thứ tự(request,ID) |
| Rotate+2 | Tương tự hai bước, modulo kích thước bucket |

Rotations giữ128/16, số type từng group/kỳ và tổng hourly cost từng bucket;
bucket E2 G5 chỉ có1 chuyến thì wrap nguyên trạng. Tuy nhiên thành phần
economic proxy trong cohort có thể đổi dù **ID cohort giữ nguyên**:

| Scenario | ATR trong cohort Reference | Rotate+1 | Rotate+2 |
| --- | ---: | ---: | ---: |
| E1,113 ID | 12 | 13 | 13 |
| E2,112 ID | 12 | 12 | 13 |

Alpha=beta=1 cho mọi ca. E-MIT gọi lại nguyên ba pha. Baseline giữ quota và
chỉ định giá lại. Đồng thời định giá lại **kế hoạch tham chiếu của cùng phương
pháp tại đúng giá của ca mới** để tách thay đổi giá khỏi thay đổi phân bổ.
J chỉ so trong cùng scenario/case/cohort/signature; không xếp hạng các bộ giá.

### Kết quả E-MIT trong các ca nhạy

Cost dưới đây dùng giá của từng ca, không có ý nghĩa so trực tiếp giữa các dòng.
TD_all dùng cùng144 request. ΔJ là so với reference plan được định giá lại
ở **cùng ca**, không phải J tham chiếu ở giá cũ.

| Scenario/case | Tổng pha1 | Cost_ctl | TD_all | L | ΔJ so reference plan cùng giá |
| --- | --- | ---: | ---: | ---: | ---: |
| E1 Ref | (6,5,6,4,3) | 392955.97 | 2730 | 57 | 0 |
| E1 Aircraft-only | (6,5,6,4,3) | 108593.47 | 2730 | 57 | 0 |
| E1 Uniform A320 | (6,6,6,3,3) | 437558.80 | 2724 | 27 | −1071.60 |
| E1 Uniform ATR | (6,6,6,3,3) | 71750.23 | 2724 | 27 | −200.80 |
| E1 Rotate+1 | (6,6,6,3,3) | 387778.07 | 2724 | 53 | −3367.73 |
| E1 Rotate+2 | (6,5,6,4,3) | 386408.17 | **2760** | 63 | −1171.87 |
| E2 Ref | (8,8,8,0,0) | 547941.33 | 3721 | 45 | 0 |
| E2 Aircraft-only | (8,8,8,0,0) | 151741.33 | 3721 | 45 | 0 |
| E2 Uniform A320 | (8,8,8,0,0) | 601350.40 | 3721 | 35 | −10 |
| E2 Uniform ATR | (8,8,8,0,0) | 98608.53 | 3721 | 35 | −10 |
| E2 Rotate+1 | (8,8,8,0,0) | 545328.93 | 3721 | 45 | 0 |
| E2 Rotate+2 | (8,8,8,0,0) | 548376.73 | 3721 | 45 | 0 |

E1 Rotate+2 tăng TD30 phút nhưng giảm J tại cùng giá: mục tiêu cost-weighted
có thể chấp nhận chậm tổng lớn hơn nếu chậm rơi vào chuyến có proxy rẻ hơn.
G4 có một kỳ q0=60 phút, max delay69; không thể coi tổng128/16 đã đủ xác định
kết quả hoặc chứng minh tính công bằng. E1 còn nhạy vị trí cost theo ID.

E2 giữ G4/G5 zero totals trong sáu ca; không được suy ra zero allocation đúng
với mọi tỷ lệ chi phí hoặc hợp lý nghiệp vụ. Hai ca uniform đổi G1..G3 thành
(4,4) mỗi nhóm: TD không đổi nhưng L45→35. Tính đồng nhất của giá làm thay
đổi tie/trade-off cuối, không phải scheduler đột nhiên phục vụ thêm chuyến.

Reference E-MIT Cost_ctl được phân rã:

| Scenario | Aircraft component | Passenger component | Tổng |
| --- | ---: | ---: | ---: |
| E1 | 108593.47 | 284362.50 | 392955.97 |
| E2 | 151741.33 | 396200.00 | 547941.33 |

Passenger component chiếm khoảng72%; do đó số khách150/30 và hệ số50/h cần
có lý do nghiên cứu rõ. Aircraft-only không đổi plan trong hai fixture này
không có nghĩa passenger assumption không quan trọng nói chung. Uniform
prices còn đổi thang Cost so với L trong khi beta1 không chuẩn hóa.

## 5. Chỉ tiêu nhóm và hai định nghĩa hồi phục

Bảng mới có80 hàng reference group/scope và480 hàng cost-case group/scope:
TD,AF,Cost,mean,max delay,max **end-period** backlog; tổng thời gian quota0,
chuỗi quota0 dài nhất, số phút kỳ quota0 có backlog_begin+new_demand>0;
quota/admission/usage toàn horizon và hai kỳ giảm; cả hai recovery.

Ví dụ E2 E-MIT reference, scope all (Cost_ctl riêng cũng có trong CSV):

| Group | TD | AF | Cost_all | Max delay | Max backlog cuối kỳ | Phút q0 suy giảm | n/q suy giảm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| G1 | 896 | 40 | 139290.67 | 32 | 3 | 0 | 8/8 |
| G2 | 976 | 40 | 154920.27 | 31 | 3 | 0 | 8/8 |
| G3 | 876 | 40 | 139882.40 | 30 | 3 | 0 | 8/8 |
| G4 | 764 | 16 | 119858.67 | **134** | **5** | **120** | 0/0→null |
| G5 | 209 | 8 | 34395.67 | **88** | **2** | **120** | 0/0→null |

Quota0 minutes đếm nguyên kỳ60 phút, không phải số phút một chuyến thực tế
chờ. Max backlog không phải peak queue liên tục trong kỳ. G4 max134 có thể
lớn hơn120 phút quota0 vì request106 đã có delay do grid trước onset.

First-zero recovery và sustained-excess recovery phải báo song song:
E2 G4 hết excess ở biên360 nhưng backlog0 ở540; phần backlog1 kỳ5..7 giống
all-normal. G5 backlog0 ở300 nhưng vẫn còn request tương lai, chuyến cuối465.
E1 E-MIT hết excess420, Rate/Need*480, nhưng cả hai absolute-zero540.
Không dùng một định nghĩa thay định nghĩa khác để tạo kết luận thuận lợi;
cả hai là quan sát scheduler, không tự nhận Eq.(4) hoặc thời gian CTOT.

Cost_ctl và Cost_all được tính từ cùng schedule, cùng attrs; Cost_all không
thay Cost_ctl trong J. AF=delay>0; mean=TD/N gồm delay0, TD/AF là cột khác.
AF_all=144 ngay cả all-normal nên không phân biệt ảnh hưởng suy giảm ở đây.
Cohort vẫn113/112 khi thay giá/plan/recovery. Mọi48 ca hoàn tất144 chuyến,
không vi phạm scheduler/cap/shared/conservation. Các policy censor/null vẫn giữ.

## 6. Huang gốc và chuyển thể TSN: không được nhập nhằng

| Thành phần | Đối chiếu nguồn | Giới hạn/quy ước TSN |
| --- | --- | --- |
| MIT/slot | Eq5 floor(tau/(2q)) khác Eq8 tau/q | Exact Eq8; ví dụ60/8=7 trong prose khác7.5; no-early>= khác dấu> in Eq1; q0 không chia0 |
| Chi phí | Eqs9–11, Table3 M2916/L208, ordinary passenger50/h | Mapping A320→M,ATR72→L là proxy kinh tế, không wake;150/30 khách tổng hợp; gate delay không ground/CTOT thực |
| Pha1 | Sect4.1, Eq13/Alg1, gridT_imb*tau/A | Cố định113/112, horizon720, v(0) recovery-only và complete DP initialization là cách TSN làm rõ phần paper thiếu; cần mô tả/duyệt |
| Pha2/3 | Alg2,Fig6;Sect4.3,Fig7,Eq14 | Với T2 bounded pairs phù hợp; giữ đúng tổng pha1; lex ties xác định, không giữ mọi tied vector |
| L/J | Eq12 gồm j=T_imb→first recovery; Eq6 có weights, Eq14 viếtCost+L | Alpha=beta1 trong ca chính; J mixed units, không tiền và không fairness |
| Caps | Eq7 in q<K, sector equality | TSN q<=K theo cap contract/Alg1 guard; G4+G5<=8 không vay là constraint TSN dư khi4+4 |
| Rate/Need | Sect6.2 trang9: Rate=(Cw/Cn)K; Need=share*K_i | Need*=share*Cw là chuyển thể; Hamilton/half-up/tie chưa chỉ định đầy đủ; new-demand share không backlog |
| Affected flights/recovery | F_ctl,T_fc,T_rec của Huang | Cohort fixed-onset/carry-in, hai recovery và abstract gate chưa chứng minh tương đương định nghĩa động của paper |

Không sửa công thức/engine để che các ambiguity. Oracle xác nhận cách triển
khai đã khai báo, không tự giải quyết phê duyệt các diễn giải của paper.

## 7. Giới hạn E-MIT ba pha và điều kiện khóa kết luận

Đúng min của phase1 proxy và đúng min phase3 trong selected totals là hai
kết quả kỹ thuật mạnh, nhưng không hợp thành định lý global optimum Eq6:
proxy thay grid; phase1 bỏ L; phase3 không quay lại aggregate allocation khác;
paper/TSN tie selection chỉ giữ một đại diện. Kế hoạch tốt hơn có thể nằm
ngoài miền này, như counterexample TEST_ONLY ở trên.

Không triển khai global optimizer cho E1/E2 trong lần này, không đổi algorithm
hoặc thêm fairness constraint. Các ca giá là sensitivity của engine nguyên
trạng. Giá giảm làm Cost giảm theo định nghĩa không chứng minh scheduling tốt
hơn; việc cả12 reoptimizations không thua repriced reference trong bộ ca này
không tạo bảo đảm đó cho mọi input.

Chỉ có hai fixture xác định, biết trước request/capacity/type-cost, không có
bất định. Không đủ suy luận thống kê hoặc kết luận khai thác thực. Cần nghiệm
thu tính đại diện timing, cost/type-ID/passenger, frozen cohort, đối chứng/
integerization, đơn vị/trọng số và cách diễn giải max wait/fairness/recovery.
Hiện có thể khóa **mã và benchmark thăm dò đã định nghĩa**; chưa nên khóa
**kết luận nghiên cứu so sánh chính thức**.

## 8. Bằng chứng, tệp mới và tái lập

**223/223 tests PASS**=189 cũ+14 tracer+10 cost cases+10 integration; không skip.
Validator E1 25/25, E2 frozen validation PASS. Hai lần chạy và bản sao sạch
cho14 JSON/CSV cùng SHA256;223 tests PASS trong bản sao sạch. Bản sao giữ
frozen reports cũ làm đầu vào, loại tmp và scientific output mới.

- Oracle pha1:1146 checks,0 failure;102 exact v_i(A), mỗi scenario6258 vectors;
  hai ví dụ TEST_ONLY và185 hashes.
- Oracle chi phí:100180 checks,0 failure;1728 attribute rows;612 proxy values;
  75096 vectors tổng24,12 conditional winners trong1920 feasible pair vectors;
  48 schedules,6912 flight rows,480 group metrics,96 component decompositions.
  Không import/execute engine, không kiểm toán global Eq6 optimum.
- 8 hình PNG/SVG tái lập; mỗi PNG2400×1560, mọi hình có nhãn thăm dò và đã
  kiểm tra trực quan. Không cài hoặc sửa dependency.
- 185 tệp trước phiên giữ nguyên SHA256; snapshot chỉ185 tệp được lưu riêng
  trong `verification/PRE_SCIENTIFIC_SNAPSHOT.zip`, so từng nội dung với manifest.

Mô-đun mới: `scientific_slots.py`, `scientific_cost_cases.py`,
`research_scientific.py`; tests `test_scientific_slots.py`,
`test_scientific_cost_cases.py`, `test_scientific_review.py`; script vẽ mới. Một lỗi trong
nhánh báo mismatch của lớp kiểm chứng mới đã được tái hiện RED rồi sửa GREEN;
nó không ảnh hưởng scheduler hoặc kết quả đã khớp.

Các bảng nằm tại `results/scientific_review/`:

| Tệp | Nội dung/số hàng |
| --- | --- |
| SCIENTIFIC_RESULTS_EXPLORATORY.json | Mọi ca, định nghĩa, primary/groups và consistency |
| REFERENCE_GROUP_METRICS_EXPLORATORY.csv |80 group/scope có zero-quota, backlog, usage và recovery |
| SLOT_TRACE_EXPLORATORY.csv |2000 generated slots và request/ready/assignment |
| UNUSED_SLOTS_EXPLORATORY.csv |848 slot trống, từng nguyên nhân |
| UNUSED_DEGRADED_SLOTS_EXPLORATORY.csv |4 slot trống trong suy giảm |
| SLOT_COMPARISON_EXPLORATORY.csv |8 đối chiếu tracer↔scheduler |
| STAGE1_REFERENCE_COSTS_EXPLORATORY.csv |102 exact v_i(A) và selected/marginal |
| COST_CASE_DEFINITIONS_EXPLORATORY.csv |12 khai báo scenario/case, hypothetical status |
| COST_CASE_ATTRIBUTES_EXPLORATORY.csv |1728 economic attributes theo ID/cohort |
| COST_CASE_RESULTS_EXPLORATORY.csv |48 global results, repriced-reference deltas, signatures |
| COST_CASE_GROUP_METRICS_EXPLORATORY.csv |480 group/scope results |
| COST_CASE_GROUP_PERIODS_EXPLORATORY.csv |2880 group/kỳ quota/admission/backlog |
| COST_COMPONENTS_EXPLORATORY.csv |96 aircraft/passenger decompositions, exact fractions |
| CONSISTENCY_CHECKS_EXPLORATORY.csv |48 tập checksCost/TD/AF/J/L/recovery/cohort/scheduler |

Biểu đồ: [proxy curves](../results/scientific_review/figures/01_reference_aggregate_proxy_cost_curves.png),
[slot timeline](../results/scientific_review/figures/02_e2_g5_unused_slot_timeline.png),
[phase1 theo giá](../results/scientific_review/figures/03_phase1_totals_by_cost_case.png),
[TD response](../results/scientific_review/figures/04_all_flight_delay_by_cost_case.png).
SVG tương ứng nằm cạnh PNG.

Lệnh từ TSN_SIM:

```powershell
python -B -m tsn_sim.research_scientific --root .
python -B -m unittest discover -s tests -p 'test_*.py' -v
python -B results/scientific_review/verification/reproduce_scientific.py
python -B results/scientific_review/verification/phase1_oracle.py
python -B results/scientific_review/verification/cost_case_oracle.py
& 'C:/Users/Tung Nguyen/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -B scripts/plot_scientific_review.py
```

Hồ sơ máy cuối: `verification/FINAL_SCIENTIFIC_VERIFICATION.json`;
logs, oracles, input manifest, reproducibility và figure hashes cùng thư mục.
