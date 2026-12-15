# Giải trình khoa học bổ sung C02,C04,C07,C08

**EXPLORATORY_NOT_FINAL — RATIONALE_SUBMITTED_PENDING_RESEARCHER_DECISION.**

Theo [quyết định mới](RESEARCHER_DECISION_RECORD_V1.md), người nghiên cứu
yêu cầu giải trình bốn mục này trước quyết định cuối. Tài liệu đã hoàn thiện
phần lập luận và câu chữ đề xuất; **không tự nghiệm thu bốn mục**. Không sửa
input,cohort,cost,weights,formula,scheduler,optimizer hoặc đối chứng.

Phân biệt ba lớp: điều có trong nguồn Huang; lựa chọn TSN được ghi trong
hồ sơ thiết kế; lập luận Codex bổ sung để giải thích tính phù hợp trong
phạm vi hẹp. Lớp thứ ba không được gọi là động cơ lịch sử đã được người
nghiên cứu xác nhận, hiệu chuẩn từ thực tế hoặc tiêu chí chọn kết quả sau
tối ưu. Không chạy thêm mô phỏng/thí nghiệm/tối ưu trong lượt này.

## C02 — Cơ sở kịch bản và dữ liệu

### 1. Điều đã có nguồn và điều thuộc thiết kế

Huang §2.1–2.3, trang in2–4, đặt bài toán sector có NCcorridors,capacity
và demand làm input; Eq3 dùng kỳ thời gian và paper chọn1giờ. §6.1 trang9
dùng benchmark Beijing sector06 có **bốn** corridor,normal48,reduced24/28.
Paper không cung cấp năm nhóm TSN,năng lực23/12,144request hoặc lịch
midpoint/stagger. Không dùng số thí nghiệm hoặc phần trăm cải thiện của
paper để biện minh trực tiếp cho các tham số TSN.

Nguồn TSN hiện có:

| Thành phần | Nguồn/loại căn cứ | Giới hạn |
| --- | --- | --- |
| Năm nhóm G1–G5 | `groups.csv` abstractgroups;localSTARlibrary và representativeSTARunapproved | Lineage tham chiếu tuyến/đoạn,không xác nhận topology sector hoặc STAR khai thác đồng thời. |
| K=(5,5,5,4,4),sector23/12,two reducedperiods | `config/provenance.csv` P02–P07 và scenario khóa: USER_APPROVED_SYNTHETIC lịch sử | Không là publishedATScapacity,không được Huang hoặc AIP hiệu chuẩn. |
| E1D=(4,4,4,3,3) và E2D=(5,5,5,2,1) | Hai đặc tả tổng hợp riêng,18request/kỳ×8=144 | Không mẫu quan trắc;E1/E2 khác thêm timing,roster vàcohort. |
| Midpoint/stagger,offset(-2,-1,0,1,2) | Rule MIDPOINT_STRATIFIED_STAGGER_V02,E1PROVISIONAL/E2frozen | Quy tắc xác định,tái lập,không mô tả phân phối thực hoặc kiểm định robustness grid. |

Nguồn: [scenario](../../config/scenario.json),[provenance](../../config/provenance.csv),
[E2 contract](../../config/E2_SKEW_EXPLORATORY.json),
[STARlibrary](../../references/star_library_18.csv),
[representativeSTAR](../../references/representative_STAR_five_unapproved.csv).
Mọi dòng coavailability trong thư viện ghi NOT_VERIFIED;representatives
UNVERIFIED/PROPOSED_NOT_APPROVED. Chưa có source sơ cấp trong bộ hiện tại
xác lập chính năm abstract gates như handoff points khai thác thực.

### 2. Lý do đề xuất dùng cấu hình đã khóa

Lập luận sau là **giải trình cấu trúc benchmark**, không thêm một nguồn
quan trắc hoặc kể lại một quyết định lịch sử chưa được ghi:

- 23bằng tổng caps đã chọn,giúp ràng buộc sector và nhóm nhất quán trong
  trạng thái normal.12là mức stress đã khóa;với18request/kỳ,có
  `12<18<23`. Vì vậy cấu hình tạo pha demand vượt capacity suy giảm và
  pha có dư capacity tổng ở normal. Đây là tính chất của bộ số đã có,
  không là chứng minh12là năng lực thực khi một nguyên nhân sự cố xảy ra.
- Năm nhóm cho phép xem đồng thời nhóm K5 và hai nhóm K4 trong budget
  cố định4+4;budget8không có borrowing động. Các số là thiết kế nghiên
  cứu, không suy từ sốSTAR sang năng lực hoặc tiêu chuẩn phân cách.
- E1 có nhu cầu tương đối cân đối;Rate/Need*Hamilton trùng vector.
  E2 giữ tổng18 nhưng lệch về G1–G3;Need*khácRate. Trong E2,D1–3=K1–3=5
  còn D4/5=2/1<K4/5=4,giúp giải thích dư phục hồi khác nhau giữa nhóm.
  Đây là ca cơ chế khác biệt,không phép thử nhân quả chỉ đổi một biến.
- Tám kỳ có demand và12kỳ đánh giá cho phép quan sát carryover/phục hồi
  trong horizon720phút;giữ xử lý censor nếu chưa hoàn tất. Không suy
  rằng horizon này bảo đảm mọi cấu hình khác đều hết backlog.

Quy tắc timing được đặc tả trước khi chạy từng benchmark:

```text
a(g,j,r)=60*j+(r+0.5)*60/D_g+offset_g
j=0..7; r=0..D_g-1; offset=(-2,-1,0,1,2) phút
sắp xếp scheduler=(request,flight_id)
```

Midpoint phân tán request theo strata trong kỳ và stagger tạo vị trí khác
nhau giữa nhóm,giúp dựng fixture xác định mà không cần seedngẫu nhiên.
Nó thuận lợi cho truy vết/oracle,tái lập và kiểm tra conservation,không
được gọi là mẫu giờ bay TSN thực. G5E2request152 lỡslot150 cho thấy phase
alignment có ảnh hưởng vật chất;không được bỏ qua chỉ vì chênh2phút.

### 3. Hai benchmark đủ cho câu hỏi nào?

Chúng đủ để dựng và đối chiếu **hai ví dụ xác định** về phản ứng của các
quy tắc phân bổ trên cùng input trong mỗi scenario:Cost/TD/L,quota/actual/
backlog,chi phí theo ID và gánh nặng nhóm. Một quan sát trên fixture có
thể được kiểm tra đến từng flight/slot và đối chiếu số học độc lập.

Chúng không đủ cho suy luận thống kê,robustnessmọitiming,mọi mức suy giảm,
đại diện nhiều ngày,nhu cầu ngẫu nhiên hoặc khai thác thực. E1→E2 đồng
thời đổiD,requestplacement,type-IDvàcohort;không gán riêng chênhCost/J cho
độ lệch demand. Không có confidenceinterval hoặc sample độc lập được
tạo bởi việc chạy lại cùng hai input xác định.

**Câu chữ đề xuất cho C02:** dùng E1/E2 như hai synthetic mechanism
benchmarks đã khai báo,giữ nguồn thiết kế và giới hạn grid/khái quát;
không coi23/12,timing hoặc nhóm là kết quả hiệu chuẩn TSN. Người nghiên
cứu còn quyết định có chấp nhận cách giới hạn đó hay yêu cầu căn cứ khác.

## C04 — Cơ cấu kinh tế,tham số và ý nghĩa Cost

### 1. Truy vết từng hệ số và giả định

Đơn vị coefficient trong bảng là paper cost units theo giờ;không có
căn cứ đổi thành VND/USD hoặc giá hiện hành. Nguồn phương pháp:
[HuangPDF](../../references/Huang_et_al_2019.pdf),Eqs9–11trang5,Table3trang6.

| Thành phần | Giá trị đang dùng | Có trong Huang hay giả định TSN? | Ý nghĩa và giới hạn |
| --- | --- | --- | --- |
| AircrafteconomicH |4167/giờ,không dùng trong referenceTSN | Table3 Huang | Chỉ để xác định bảng nguồn đầy đủ,không gán một typeTSN mới. |
| AircrafteconomicM |2916/giờ | Table3 Huang | Coefficient có nguồn;mappingA320→M là lựa chọn TSN. |
| AircrafteconomicL |208/giờ | Table3 Huang | Coefficient có nguồn;mappingATR72→L là lựa chọn TSN,không wakeLight. |
| Ordinarypassenger |50/(khách·giờ) | Eq11 Huang | ReferenceTSN chỉ dùng ordinary,không tái ước lượng valuation. |
| Importantpassenger |100/(khách·giờ),không dùng | Eq11 Huang | Không thêm passengerclass vào input. |
| Passenger countA320/ATR72 |150/30 | Giả định TSN | Không là observedoccupancy,loadfactor hoặc chứng nhận cấu hình cabin. |
| MixA320/ATR72 |128/16 mỗi scenario,16/2 mỗi kỳ nhu cầu | Thiết kế syntheticE1V2/E2 | Tạo dị biệt trọng số,không ước lượng fleetmixTSN. |
| Vị trí type theo group/period/ID |E1ATR(4,3,3,3,3);E2(5,4,4,2,1),pair/rotation cố định | Thiết kế TSN,đã được chấp nhận có điều kiện C03 | Tổngmixkhông đủ mô tả vị trí trọng số;mỗiIDvẫn có dữ liệu đầy đủ. |
| HourlytotalA320 |2916+150×50=10416/giờ | Đại số từ rates và assumptions | Trọng số kinh tế giả định cho delay,không costthực đã được đo. |
| HourlytotalATR72 |208+30×50=1708/giờ | Đại số từ rates và assumptions | Cùng đơn vị và giới hạn như trên. |
| Minute/hourconversion |Cost_f=hourlytotal_f×delay_min/60 | Đổi đơn vị | Không dùng rate/phút đã làm tròn để chọn nghiệm. |
| Event/scope |Abstractadmissiondelay;fixed113/112,Cost_all144 | Chuyển thể TSN;C05conditional | Không CTOTgrounddelay hoặc dynamicF_ctl của nguồn. |

Nguồn máy: [V2contract](../../config/research_contract_v2_BALANCED_REVIEW.json)
`/aircraft_proxy`,[E2contract](../../config/E2_SKEW_EXPLORATORY.json)
`/aircraft_proxy`,[E1V2CSV](../../data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv),
[E2CSV](../../data/e2/costs_E2_EXPLORATORY.csv),[costcode](../../tsn_sim/objectives.py).
E1V1cũ không thay E1balancedV2. Pair/rotation và exactATRIDs đầy đủ tại
[C03 của ma trận đã được viện dẫn](C01_C11_DECISION_MATRIX.md#c03--cơ-cấu-aircraft-và-vị-trí-proxy-theo-id).

Mix128/16 cùng150/30 cho một thí nghiệm weighted-delay có hai mức trọng số
được khai báo,tạo khả năng phân bổ khác với tối thiểu TDđồng nhất. Đây là
lý do mô hình hóa để **đề xuất** xem xét trong phạm vi hypothetical;
không phải căn cứ empiricalcho đúng tỷ lệ fleet,occupancy hoặc mapping.
Không tìm mixmới hoặc dùng sensitivity để chọn roster thuận lợi hậu nghiệm.

### 2. Độ nhạy hiện có nói được gì?

Sáu ca mỗi scenario là Reference,Aircraft-only,UniformA320proxy,
UniformATRproxy,Rotate+1,Rotate+2;chỉ hai ca là rotation. Chúng là shadow
economic attributes trên cùng request/ID/cohort/capacity,không sáu ngày
bay hoặc sáu scenario trafficmới. Aircraft-only cố ý bỏ thành phần khách
đã biết,không thay missingdata bằng0. Uniformkhông đổi loại tàu bay vật lý.

Bảng dưới **EXPLORATORY_NOT_FINAL**,copy từ
[scientificJSON](../../results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json)
`/cost_cases`,lọc E-MIT restricted,alpha=beta1. Cost_ctl:paper_cost_units;
TD_all:phút;L:quota². ΔJ so **referenceplan cùng phương pháp được định giá
lại ở chính bộ giá của dòng đó**,không so Jgiữa các bộ giá.

| Scenario/case | Tổng pha1 G1–G5 | Cost_ctl | TD_all,phút | L | ΔJ so repricedreference cùng giá |
| --- | --- | ---: | ---: | ---: | ---: |
| E1 Reference | (6,5,6,4,3) | 392955.97 | 2730 | 57 | 0.00 |
| E1 Aircraft-only | (6,5,6,4,3) | 108593.47 | 2730 | 57 | 0.00 |
| E1 Uniform A320 proxy | (6,6,6,3,3) | 437558.80 | 2724 | 27 | -1071.60 |
| E1 Uniform ATR proxy | (6,6,6,3,3) | 71750.23 | 2724 | 27 | -200.80 |
| E1 Rotate+1 | (6,6,6,3,3) | 387778.07 | 2724 | 53 | -3367.73 |
| E1 Rotate+2 | (6,5,6,4,3) | 386408.17 | 2760 | 63 | -1171.87 |
| E2 Reference | (8,8,8,0,0) | 547941.33 | 3721 | 45 | 0.00 |
| E2 Aircraft-only | (8,8,8,0,0) | 151741.33 | 3721 | 45 | 0.00 |
| E2 Uniform A320 proxy | (8,8,8,0,0) | 601350.40 | 3721 | 35 | -10.00 |
| E2 Uniform ATR proxy | (8,8,8,0,0) | 98608.53 | 3721 | 35 | -10.00 |
| E2 Rotate+1 | (8,8,8,0,0) | 545328.93 | 3721 | 45 | 0.00 |
| E2 Rotate+2 | (8,8,8,0,0) | 548376.73 | 3721 | 45 | 0.00 |

ReferenceCost_ctlE1 gồm aircraft108593.47 +passenger284362.50;
E2 gồm151741.33+396200.00. Passengerchiếm khoảng72%,nên150/30 và50/giờ
ảnh hưởng ý nghĩa objective. E1Aircraft-onlygiữplan trong hai fixture
không chứng minh passengerassumption luôn không quan trọng.

Rotations giữ128/16 và bucketcounts nhưng có thể đổi thành phần kinh tế
bên trong fixedcohort:ATRtrongcohortE1reference/rot+1/rot+2 là12/13/13;
E2 là12/12/13. E1Rotate+1 đổi tổng pha1;Rotate+2 cóTD2760 so2730reference,
dù giảmJ so repricedreference cùng giá. Cấu trúc trọng số và vị tríID
ảnh hưởng phân bổ,không chỉ tổngmix. E2giữ(8,8,8,0,0) trong sáu ca đã
xét không chứng minh điều đó đúng với mọi cấu trúc chi phí.

Nguồn: [componentsCSV](../../results/scientific_review/COST_COMPONENTS_EXPLORATORY.csv),
[caseoracle](../../results/scientific_review/verification/cost_case_oracle.json),
[scientificreport§4](../SCIENTIFIC_REVIEW_REPORT.md).

**Câu chữ đề xuất cho C04:** coi coefficients/mapping/mix/passenger đã
khai báo là economic proxies cho hypothetical weighted-delay;giữ
paper_cost_units và sensitivity;không gọi chênhCostlà số tiền tiết kiệm
thực. Người nghiên cứu còn quyết định rationale này có phù hợp mục tiêu
chuyên đề hay cần nguồn/cách diễn giải khác. Chưa có empiricalvalidation
để lấp các khoảng trống bằng một lời giải thích.

## C07 — Hai phương pháp đối chứng và phép số nguyên hóa

### 1. Lý do đề xuất bộ đối chứng chính

Rate-basedintegerized là đáp ứng theo **tỷ lệ capacity**,có nguồn từ
Huang§6.2(i). Need*TSN là đáp ứng theo **tỷ trọng newdemand**,cho phép
quan sát cách chia cùng resource12 theo nhu cầu thay vì caps. Đây là hai
góc quy tắc đơn giản để so sánh cơ chế với cách cost-awareoffline của
E-MIT,trên cùng constraints/scheduler/cost/cohort trong mỗi scenario.

Hai baselineđều phân bổ đủ sectorresource trong E1/E2,supportscomparison
không bị lẫn với underallocationcủaliteral. Điều đó **không tự bảo đảm
fairness phương pháp hoặc cùng mức thông tin**;lựa chọn primarycomparators
là quyết định C07 đang chờ. Không sửa baseline để tìm lợi thế mới.

| Phương pháp | Công thức raw khi suy giảm | Thông tin dùng để tạo quota | Integerization/vai trò |
| --- | --- | --- | --- |
| E-MIT restricted | DPproxy→candidates→searchtheofixedA | Toàn bộ thời điểm request,group,cost/type/passenger và capacity biết trước;cohort định sẵn | Tìm quota nguyên trong miền restricted;không Hamilton. |
| Rateintegerized |r_g=(Cw/Cn)K_g | Cw,Cn,K;không dùng demand/time/costđể ưu tiên quota | Hamilton/lex có cap;primaryđược đề xuất. |
| Need*TSN |r_g=Cw×d_gj/Σd_hj | Newrequestcounts theo group/kỳ vàCw,K;không dùng backlog,cost hoặc vị tría_f trong kỳ để chia quota | Hamilton/lex;**TSN adaptation**,primaryđược đề xuất. |
| Needpaper-literaldiagnostic |r_g=K_g×d_gj/Σd_hj | Newdemandshare vàK;capacity chỉ dùng kiểm bound | Independenthalf-up;diagnostic,không capacitymatched. |

Huangp9§6.2(ii) **in share×K_g**,không share×Cw. Need* thay hệ số nhân
K_g bằng Cw để phân bổ sector resource theo nhu cầu là
chuyển thể có tên,không sửa lặng lẽ hoặc tự kết luận paperin sai. Thuật
ngữ demandshare của baseline được tách khỏi beta trọng số objective.

Mọi144requestvẫn đi qua cùng scheduler,nhưng rawquotamakers dùng khác
thông tin. Kết quả E-MIT không được diễn giải là thắng một phương pháp
được cung cấp/khai thác lượng thông tin chi tiết tương đương.

### 2. Hamilton,tie và các vector thật

Trong dữ liệu hiện hành,targets nằm dưới groupcaps. Hamilton lấy floor
từng target rồi cấp phần còn lại theo fractionalremainder giảm dần,
tie tên nhóm tăng dần G1…G5. Group/sector/sharedbounds phải thỏa;không
chuyển sang backlogshare hoặc thay tie sau kết quả. Paper chưa chỉ định
đầy đủ Hamilton/half-up/tie nên chúng là quy tắc TSN công bố.

| VectorG1–G5 mỗi kỳ suy giảm | E1 | E2 |
| --- | --- | --- |
| Rate raw |(60/23,60/23,60/23,48/23,48/23) |nhưE1 |
| Need* raw |(8/3,8/3,8/3,2,2) |(10/3,10/3,10/3,4/3,2/3) |
| Rate Hamilton |(3,3,2,2,2),tổng12 |nhưE1 |
| Need* Hamilton |(3,3,2,2,2),tổng12 |(4,3,3,1,1),tổng12 |
| PrintedNeedhalf-up |(1,1,1,1,1),tổng5 |(1,1,1,0,0),tổng3 |

Nguồn: [baselinecode](../../tsn_sim/baselines.py),
[consistencyCSV](../../results/e1_e2_audit/BASELINE_CONSISTENCY_EXPLORATORY.csv),
[E2roundingCSV](../../results/e2_exploratory/E2_ROUNDING_EXPLORATORY.csv).
Đơn vị quota:chuyến/kỳ;toàn bộ bảng EXPLORATORY_NOT_FINAL.

RateE1floor(2,2,2,2,2) còn2suất,remaindertie của ba nhóm đầu cấpG1/G2;
Need*E1cũng ra cùngvector. **Cùng quota và schedule ở E1 là một kết quả
trùng,không hai đối chứng độc lập.** E2Need*floor(3,3,3,1,0) còn2suất:
G5 nhận trước do remainder2/3,sau đóG1 thắng tie1/3 gồm cảG4.

Độ nhạy đã có:E2Need*tieđảo ra(3,3,3,2,1),Cost_ctl778827.47 so697428.67
ởtiechuẩn. Rate tieđảo ra(2,3,3,2,2),Cost895453.07 so893130.93;
Rateindependenthalf-up cấp13/12 là INVALID,không chạy schedule và không
âm thầm repair. Literal chỉ cấp10/24E1 hoặc6/24E2 cả hai kỳ;việc dùng hết
quota ít ỏi của nó không làm nó thành đối chứng đủ capacity.

**Câu chữ đề xuất cho C07:** dùng Rateintegerized/Need*TSN làm hai góc
đối chứng chính theo capacityratio/newdemandshare,giữ literaldiagnostic;
công khai công thức nguồn và adaptation,Hamilton/tie,khác thông tin và
nhạy rounding. Chưa thể dùng phép tính đúng để chứng minh bộ đối chứng
đã phù hợp mọi câu hỏi khoa học;người nghiên cứu còn quyết định C07.

## C08 — L,trọng số và bất nhất nguồn

### 1. Nội dung in,suy luận đại số và conventionTSN

| Lớp chứng cứ | Nội dung | Điều chưa được suy ra |
| --- | --- | --- |
| Nguồn in:Eq12,p6 |L_g=Σ(j=1..T_imb)(q_g,j+1−q_g,j)² |Upperlimit in không tự giải thích nhất quán mọi bảng thí nghiệm. |
| Nguồn in:constraint(2),p4 |Quota trở lại normal sau suy giảm |Không giải quyết mâu thuẫn cách tính load trong Table7. |
| Nguồn in:Table6,p12 |SpecialDP tạiC31 có repeatedq=(8,8,12,3),normalK=(16,12,15,5) |Đây là sốpaper,không inputTSN. |
| Nguồn in:Table7,p13 và prose |DPLoad0,dòng31;prose giải thích do quota các kỳ giống nhau |Không cho biết chắc tác giả định nghĩa q_T+1 thế nào. |
| Suy luận đại số |Nếu q_T+1=firstnormal,64+16+9+4=93,khác0 |Không được coi93 là kết quả TSN mới hoặc khẳng định ý định tác giả. |
| Quy ước TSN đã chọn |IMBALANCE_PLUS_FIRST_RECOVERY,không onsettransition |Là lựa chọn công khai cần quyết định C08,không tái hiện không ambiguity mọi phần paper. |

Nguồn: [HuangPDF](../../references/Huang_et_al_2019.pdf),trang4/6/12/13;
[review C08](C01_C11_DECISION_MATRIX.md#c08--l-j-trọng-số-và-bất-nhất-nguồn).
Chưa xác định chắc chắn chủ ý tác giả. Không tự sửa Eq12,Table7,engine hoặc
endpointđể ép khớp. Special-caseDPSection5 chưa triển khai;TSN chỉ có
three-stageproceduređã khai báo ở đây.

Với zero-based j2/3 là suy giảm,j4khôi phục bình thường:

```text
L = Σ_g[(q[g,3]-q[g,2])²+(K[g]-q[g,3])²], q[g,4]=K[g]
J = alpha*Cost_ctl+beta*L; reference alpha=beta=1
```

L đo biến động quota theo thời gian,gồm bước lastdegraded→firstrecovery,
không cộng normal→onset. L không đo fairness hoặc thời gian dọn backlog.
MITEq5count-floor/max và slotspacingEq8tau/q vẫn là hai đại lượng riêng;
không thay slotgrid để xử lý vấn đề L.

### 2. Vì sao giữ alpha=beta=1 và đọc đơn vị thế nào?

Eq6p4có weights,Eq14p8viếtCost+L. Unitweights là cấu hình tham chiếu đã
khai báo,cho phép áp dụng chung một objective trong mỗi scenario và tách
rawCost/L. Nó thuận lợi để kiểm tra cách triển khai,cùng dạng cộng của
Eq14;**không là bằng chứng calibration hoặc hai mục tiêu quan trọng như
nhau về kinh tế/nhận thức controller**.

Cost_ctl mang paper_cost_units,L mang squaredquotachange;alpha/beta cần
một exchange-rate hoặc normalization rationale nếu muốn diễn giải J như
utility thực nghiệm. Các số1/1 hiện chỉ là coefficients mô hình.Jcó đơn
vị hỗn hợp,không tiền/fairness. Đổi thangcost sẽ đổi effective trade-off
với beta cố định. Không chuẩn hóa thêm hoặc điều chỉnh weights trong lượt
này;không so Jchéo scenario/cohort/prices/beta như một thang điểm duy nhất.

### 3. Nhạy beta đã có

EXPLORATORY_NOT_FINAL;copy từ[auditJSON](../../results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json)
`/sensitivity`,lọc E-MITrestricted,alpha1. Cost_ctl:proxyunits;L:quota²;
J:mixedscore. Chỉ so phương pháp trong cùngbeta/scenario/signature,
không xếp hạng các dòng Jkhácbeta như tiến bộ.

| Scenario | beta | Cost_ctl | L | J,tại beta của dòng |
| --- | ---: | ---: | ---: | ---: |
| E1 | 0 | 392955.97 | 57 | 392955.97 |
| E1 | 1 | 392955.97 | 57 | 393012.97 |
| E1 | 100 | 394697.57 | 37 | 398397.57 |
| E1 | 1000 | 397600.23 | 27 | 424600.23 |
| E2 | 0 | 547941.33 | 45 | 547941.33 |
| E2 | 1 | 547941.33 | 45 | 547986.33 |
| E2 | 100 | 547941.33 | 45 | 552441.33 |
| E2 | 1000 | 550118.33 | 35 | 585118.33 |

Pha1 không có beta nên aggregateAgiữ nguyên:E1(6,5,6,4,3),E2(8,8,8,0,0).
Beta chỉ thay lựa chọn trong selectedtotals. E1L57→37→27 đi cùngCostcao
hơn;E2beta1000L45→35 nhưngG4/G5vẫnq0. GiảmL không thêm fairness giữa
nhóm và không giải quyết zeroaggregate. Baselines giữ plan/cost/L,đổibeta
chỉ rescoreJ,không được gọi baselineđược tối ưu theo beta.

**Câu chữ đề xuất cho C08:** giữ namedrecovery-inclusiveconvention và
reference1:1 như cấu hình thăm dò,công bố Eq12/Table7ambiguity,unknown
authorintent,units/scaling và nhạy hiện có;không tuyên bố objectiveđã
calibrated.Người nghiên cứu còn quyết định convention/diễn giải này.

## Kết luận giải trình và phần còn mở

Đã cung cấp nguồn,lập luận cơ chế,đối chiếu công thức,sensitivity và câu
chữ đề xuất cho cả bốn mục. Chưa có nguồn để khẳng định đại diện TSN,
valuation thực,comparatorequivalence/equalinformation hoặc authorintent
về endpoint. Chấp nhận một benchmark hypothetical có giới hạn là lựa chọn
nghiên cứu có thể được xem xét,không thể thay bằng việc bịa các bằng chứng
còn thiếu. C02/C04/C07/C08 vẫn **PENDING_RESEARCHER_DECISION**.

[Bản ghi quyết định](RESEARCHER_DECISION_RECORD_V1.md) và
[việc còn chờ](REMAINING_SIGNOFF_ACTIONS.md) tách các phần đã được người
nghiên cứu đồng ý khỏi phần cần quyết định tiếp. DRAFT trình GVHD đã được
cho phép;quyền phát hành kết luận nghiên cứu chính thức chưa được cấp.
