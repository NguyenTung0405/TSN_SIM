# Đối chiếu phương pháp Huang (2019) và TSN_SIM

**EXPLORATORY_NOT_FINAL.** TSN_SIM là mô hình phân bổ luồng tổng hợp có tham chiếu TSN ARR. Tài liệu này đối chiếu nguồn với cách triển khai hiện hành; không chứng nhận mô hình tái hiện hoạt động khai thác Tân Sơn Nhất.

Theo [bản ghi chấp nhận có điều kiện hiện hành](acceptance_v1/RESEARCHER_FINAL_CONDITIONAL_ACCEPTANCE_RECORD_V1.md), C01 được xác nhận phạm vi về nguyên tắc; C02-C11 là **RESEARCHER_ACCEPTED_WITH_CONDITIONS**. C02/C04/C07/C08 dẫn nhập đúng [giải trình bổ sung](acceptance_v1/C02_C04_C07_C08_RATIONALE_ADDENDUM.md); sáu mục C03/C05/C06/C09/C10/C11 giữ toàn bộ điều kiện trong [ma trận C01-C11](acceptance_v1/C01_C11_DECISION_MATRIX.md). C12 chỉ cho phép **DRAFT trao đổi GVHD**, chưa cho phép kết luận nghiên cứu chính thức. Trạng thái cũ trong JSON, mã, kết quả và hồ sơ đóng băng là lịch sử, không thay bản ghi quyết định hiện hành và không được sửa để tạo trạng thái FINAL.

## 1. Nguồn và bốn loại mệnh đề

Nguồn sơ cấp: [Huang et al. (2019), *Generalized Method of Modeling Minute-in-Trail Strategy for Air Traffic Flow Management*](../references/Huang_et_al_2019.pdf), DOI 10.1155/2019/6059608. Mọi số trang dưới đây là **trang in của PDF**, trùng thứ tự trang PDF trong bản cục bộ 14 trang. Eq. (5), Eq. (12), Table 6 và Table 7 đã được kiểm tra cả trang hiển thị; không chỉ dựa vào văn bản trích xuất bị mất ký hiệu.

| Mã | Loại | Tiêu chí sử dụng |
| --- | --- | --- |
| H | Trực tiếp từ Huang | Công thức, phát biểu hoặc cấu trúc phương pháp có vị trí nguồn cụ thể. Mâu thuẫn in trong nguồn vẫn được giữ như bằng chứng nguồn. |
| T | Hiện thực hóa kỹ thuật | Cách tính, biểu diễn, khởi tạo, biên hoặc tie được công bố để thực thi phương pháp; không tự được gọi là chi tiết tác giả đã quy định. |
| A | Chuyển thể TSN | Thay đổi sự kiện, population, ràng buộc, công thức hoặc cách diễn giải để áp dụng vào mô hình TSN tổng hợp. |
| B | Giả định benchmark | Giá trị, roster, timing hoặc trọng số định trước cho các fixture tổng hợp; không suy ra từ dữ liệu khai thác hoặc tự từ Huang. |

Mỗi dòng đối chiếu dưới đây là một mệnh đề thuộc một loại. Cùng một thành phần có thể cần nhiều dòng: công thức nguồn là H, quy tắc số học là T, population áp dụng là A và tham số cụ thể là B. Các đoạn đại số được ghi riêng, không tạo thêm một loại bằng chứng.

## 2. Đối tượng, thời gian và cấu hình TSN

| Loại | Nội dung đối chiếu | Vị trí Huang / căn cứ | TSN hiện hành và con trỏ kiểm tra |
| --- | --- | --- | --- |
| H | E-MIT kết hợp giới hạn số chuyến/corridor/kỳ với khoảng cách thời gian tối thiểu. | §2.1, trang 2-3; mô tả trước Eq. (5), trang 4. | Kiến trúc quota/slot và hàm MIT riêng: [scheduler.py](../tsn_sim/scheduler.py), `schedule`, dòng 213-257; `mit_interval`, dòng 260-273. |
| H | Số corridor, capacity sector, normal caps và traffic là đầu vào; paper chọn kỳ một giờ. | §2.2-2.3, trang 3, Eq. (3); §6.1, trang 9. | Đây là cấu trúc đầu vào, không nguồn xác nhận các số TSN. |
| A | Sự kiện đánh giá là nhận qua abstract research gate, thay cho việc tái tạo CTOT/takeoff của nguồn. | §3.1, trang 4-5, dùng estimated/calculated takeoff và CDM/CTOT. | [scenario.json](../config/scenario.json), `/admission_event`, `/model_level`; [research_step03.py](../tsn_sim/research_step03.py), dòng 234-241. Không có flight-plan/trajectory hoặc ground-delay validation. |
| A | Năm nhóm G1-G5 là abstraction nghiên cứu có tham chiếu tuyến, không sector topology hoặc năm handoff points đã được xác minh. | Benchmark nguồn có bốn corridor Beijing sector 06, normal 48, trang 9 §6.1. | [groups.csv](../data/groups.csv); [STAR library](../references/star_library_18.csv), `operational_coavailability=NOT_VERIFIED`; [representative STAR](../references/representative_STAR_five_unapproved.csv). Không biến số STAR thành capacity. |
| B | K=(5,5,5,4,4), normal sector 23, reduced sector 12; G4/G5 cố định 4+4, budget 8, không borrowing. | Huang không cung cấp các số này; paper dùng normal 48, reduced 24/28 trong thí nghiệm chính, trang 9. | [scenario.json](../config/scenario.json), `/normal_group_caps`, `/normal_sector_capacity_per_period`, `/reduced_sector_capacity_per_period`, `/shared_budget_g4_g5_per_period`, `/rho_policy`; [provenance.csv](../config/provenance.csv), P02-P07. Đây là synthetic design, không published ATS capacity. |
| B | Mỗi scenario có 18 request/kỳ trong 8 kỳ, 144 chuyến; E1 D=(4,4,4,3,3), E2 D=(5,5,5,2,1). | Không có các vector TSN trong paper. | E1 [scenario.json](../config/scenario.json), `/demand_per_active_period_by_group`; E2 [contract](../config/E2_SKEW_EXPLORATORY.json), `/scenario/demand_per_active_period_by_group`; hai CSV request riêng. |
| B | Đánh giá 12 kỳ 60 phút, horizon 720; demand cutoff 480; suy giảm j=2,3, tức [120,240); restore 240. | Paper đánh số từ onset; §2.2, trang 3; §6.2, trang 9, có hai kỳ suy giảm trong ví dụ. | [scenario.json](../config/scenario.json), `/period_length_min`, `/active_demand_periods`, `/total_evaluation_periods`, `/reduced_periods_zero_based`, `/capacity_restore_min`, `/evaluation_limit_min`. |
| B | Midpoint/stagger xác định, offset=(-2,-1,0,1,2) phút, không mẫu ngẫu nhiên. | Paper xem thời điểm traffic là input, §6.1 trang 9; không sinh lịch TSN này. | [scenario.json](../config/scenario.json), `/demand_timing`; [e2_data.py](../tsn_sim/e2_data.py), `_construct`, dòng 108-126. `a(g,j,r)=60*j+(r+0.5)*60/D_g+offset_g`. |
| T | Biên kỳ trái đóng/phải mở, thứ tự request rồi flight ID; hết horizon giữ unfinished/censored. | §3.1 trang 5 quy định FSFS và không nhận trước request; không đặc tả toàn bộ các tie/biên TSN. | [scheduler.py](../tsn_sim/scheduler.py), `_validated_flights`, dòng 186-210; `schedule`, dòng 226-257. Không tự kéo dài horizon. |

`12 < 18 < 23` và `23=5+5+5+4+4` giải thích cấu trúc stress/recovery của bộ số đã khóa. Đây là đại số benchmark, không hiệu chuẩn năng lực khi một nguyên nhân sự cố thực tế xảy ra. Budget 8 là ràng buộc dư khi caps G4/G5 vẫn là 4/4; không là cơ chế chia sẻ động đã được kiểm nghiệm. Điều kiện C02 giữ nguyên giới hạn này.

## 3. Eq. (5), Eq. (8): MIT và lịch slot là hai đại lượng

| Loại | Nội dung đối chiếu | Vị trí Huang | TSN hiện hành và giới hạn |
| --- | --- | --- | --- |
| H | `MIT=max(floor(tau/(2*q)), t_sep)`. Có dấu floor ở phần đếm. | Eq. (5), trang 4; Fig. 2 và Table 2, trang 5. | [scheduler.py](../tsn_sim/scheduler.py), `mit_interval`, dòng 260-273. Memo [HUANG_METHOD_CHECKS.md](HUANG_METHOD_CHECKS.md) cũ thiếu floor; PDF và [source audit](HUANG_STEP02_DISCREPANCIES.md), §1, được ưu tiên về công thức. |
| T | Đơn vị MIT là phút; đổi separation seconds sang phút trước phép max; q=0 trả NA/None. | Table 2 trang 5 ghi seconds; nguồn không định nghĩa phép chia khi q=0. | `mit_interval`, dòng 266-273, yêu cầu caller cung cấp separation. Không tự suy aircraft-pair type từ economic M/L. |
| H | `slot_span=tau/q`, `n_slot=q`; slot được cấp theo FSFS ở hoặc sau request. | §3.1, bước (a)-(d), Eq. (8), trang 5. | [scheduler.py](../tsn_sim/scheduler.py), `schedule`, dòng 230-239; [objectives.py](../tsn_sim/objectives.py), `schedule_windows`, dòng 89-116. |
| T | Dùng exact Eq. (8), không làm tròn slot spacing: `b+k*tau/q`, k=0..q-1. | Eq. (8) trang 5 không có floor, nhưng prose ghi `60/8=7`, Fig. 4 trang 6 minh họa 23:07 thay 23:07:30. | Scheduler dùng Fraction nội bộ; chọn cách equation-first đã công bố, không nói equation/prose hoàn toàn nhất quán. |
| T | No-early là `s_f>=a_f`; slot đã qua khi request chưa đến thì hết hạn, không dời slot và không carry quota. | §3.1 trang 5 nói ở hoặc sau estimated time; constraint (1) trang 4 lại in dấu `t_c>t_e`. | [scheduler.py](../tsn_sim/scheduler.py), dòng 233-239; [objectives.py](../tsn_sim/objectives.py), dòng 111-115. Đây là lựa chọn theo phần mô tả FSFS; không lặng sửa dấu in của nguồn. |

**Điểm triển khai thiết yếu:** `schedule()` sinh và sử dụng **slot Eq. (8)**; hàm này **không gọi `mit_interval()`**. `mit_interval()` là helper riêng cho Eq. (5), không chứng minh engine đã áp dụng separation theo từng cặp aircraft trong luồng thực. Với q=1..5, phần floor của Eq. (5) là 30/15/10/7/6 phút; max separation Table 2 là 109 giây, nên phần đếm trội trong miền số này. Đây chỉ là nhận xét có điều kiện; không chứng nhận separation giữa nhóm, qua biên kỳ, 3D trajectory hoặc an toàn khai thác.

Ví dụ q=4: MIT phần đếm là 7 phút, slot spacing là 15 phút. Không dùng chúng thay thế nhau. q=0 có không slot và không admission, nhưng vẫn có backlog và chi phí chờ phục hồi; không được suy `v_g(0)=0`.

Chứng cứ frozen về ảnh hưởng grid: [UNUSED_DEGRADED_SLOTS_EXPLORATORY.csv](../results/scientific_review/UNUSED_DEGRADED_SLOTS_EXPLORATORY.csv), lọc E2/G5: Rate bỏ slot 120,150,210; Need* bỏ slot 120 vì request tiếp theo chưa tới. Request 152 lỡ slot 150; không được dịch 150 thành 152 sau kết quả. Cùng quota và cùng scheduler không xóa tính nhạy timing.

## 4. Eq. (6), Eq. (7), Eqs. (9)-(11): mục tiêu, feasible set và cost

| Loại | Nội dung đối chiếu | Vị trí Huang | TSN hiện hành và con trỏ |
| --- | --- | --- | --- |
| H | `J=sum_g(alpha*Cost_g+beta*L_g)`. | Eq. (6), trang 4. | [emit.py](../tsn_sim/emit.py), `search_candidates`, dòng 274-365, đặc biệt 327,342-345; cùng weighted interface được dùng cho candidate search. |
| B | Ca tham chiếu alpha=beta=1; không chuẩn hóa hoặc calibration thực nghiệm. | Eq. (6) cho weights; Eq. (14) trang 8 viết Cost+L. Không có nguồn chứng minh 1:1 phù hợp TSN. | [V2 contract](../config/research_contract_v2_BALANCED_REVIEW.json), `/weights`; [E2 contract](../config/E2_SKEW_EXPLORATORY.json), `/weights`; [research_step03.py](../tsn_sim/research_step03.py), dòng 180-189. |
| H | Tổng quota các nhóm bằng reduced sector capacity từng kỳ. | Eq. (7), trang 4. | [emit.py](../tsn_sim/emit.py), `search_candidates`, dòng 338-361: chỉ nhận leaf có `used==sector`; các kỳ suy giảm tối ưu dùng equality. |
| A | Bound nhóm dùng `0<=q<=K`, thay dấu strict `q<K` in trong Eq. (7). | Eq. (7) trang 4 in `<`; prose nói không vượt normal, Alg. 1 trang 7 dòng 13-15 chỉ loại khi aggregate `>T_imb*K`. | [emit.py](../tsn_sim/emit.py), dòng 313-315; [scheduler.py](../tsn_sim/scheduler.py), `validate_quota_plan`, dòng 163-183. Đây là chọn feasible set TSN có công bố, không nói dấu strict không tồn tại. |
| A | Validator tổng quát cho underallocation `sum(q)<=C` và shared G4/G5 budget; optimizer vẫn equality. Actual `n` có thể nhỏ hơn q. | Eq. (7) không quy định budget G4/G5 TSN. | [scheduler.py](../tsn_sim/scheduler.py), dòng 174-181,230-245; [emit.py](../tsn_sim/emit.py), dòng 349-354. Literal diagnostic được phép underallocate, không capacity-matched. |
| H | `Cost=C_aircraft+C_passenger`; mỗi chuyến chịu aircraft hourly rate và passenger count nhân passenger hourly rate. | Eqs. (9)-(11), trang 5; Table 3 trang 6. | [objectives.py](../tsn_sim/objectives.py), `FlightCost`, dòng 32-48; `delay_cost`, dòng 51-67. |
| H | Rates Table 3: H=4167, M=2916, L=208 mỗi giờ; ordinary passenger=50, important=100 mỗi khách-giờ. | Table 3 trang 6; Eq. (11) và prose trang 5. | Reference chỉ dùng M/L và ordinary. Rates có nguồn không tự xác nhận physical mapping, occupancy hoặc valuation TSN. |
| T | `Cost_f=(aircraft_hourly+sum(n_p*pax_hourly))*delay_min/60`; thiếu/censored cost là unavailable, không 0. | Đổi đơn vị để áp dụng rates theo giờ cho delay phút. | [objectives.py](../tsn_sim/objectives.py), `delay_cost`, dòng 54-67; `_cost`, dòng 174-177; dùng số exact để chọn nghiệm. |
| B | A320 nhận economic M và 150 ordinary khách; ATR72 nhận economic L và 30 ordinary khách; tổng 128/16 mỗi scenario. | Paper không xác lập các mapping, counts hoặc mix này. | [V2 contract](../config/research_contract_v2_BALANCED_REVIEW.json), `/aircraft_proxy/physical_types`, `/aircraft_proxy/counts`, `/aircraft_proxy/assignment`; E2 cùng pointers. Tổng hourly proxies: 10416 và 1708. **Economic L không là wake Light.** |
| B | E1 dùng đúng balanced V2, ATR theo nhóm (4,3,3,3,3); E2 (5,4,4,2,1); exact IDs/pair/rotation đã khóa. | Không có roster TSN trong Huang. | [E1 V2 costs](../data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv), [E2 costs](../data/e2/costs_E2_EXPLORATORY.csv); exact IDs tại ma trận C03. V1 every-ninth là lịch sử. |

Cost mang **paper_cost_units**, chưa có căn cứ đổi thành VND/USD hoặc actual airline saving. L là squared quota change; J là mixed model score. 1:1 không có nghĩa hai thành phần quan trọng ngang nhau về kinh tế hoặc workload người kiểm soát. Chỉ so J khi cùng scenario, cohort, bộ giá và alpha/beta. Không xếp hạng J qua các signature khác nhau. Giữ nguyên giải trình và điều kiện C04/C08.

## 5. Fixed113/112 và hai scope: chuyển thể F_ctl có chủ ý

| Loại | Nội dung đối chiếu | Nguồn Huang / TSN | Cách áp dụng hiện hành |
| --- | --- | --- | --- |
| H | Flow-control time gồm imbalance và recovery; `F_ctl` xác định theo flow-control time. | §2.2 trang 3, Eqs. (1)-(4); Eq. (10) và prose trang 5. | Nguồn không quy định frozen113/112 theo all-normal của TSN. |
| A | Cohort định trước là `{f:a_f>=120 OR s_f^(same-scenario all-normal)>=120}`. | [research_trial.py](../tsn_sim/research_trial.py), `all_normal_schedule`, dòng 42-55; `freeze_cost_control_cohort`, dòng 58-73; `load_frozen_cohort`, dòng 76-85. | All-normal giữ cùng request, normal caps và horizon; không E0 slot-aligned; không chọn lại cohort theo winner. |
| B | E1 113=108 post-onset+5 carry-in TSNF032-TSNF036; E2 112=108+4 carry-in E2F033-E2F036. | [E1 cohort](../data/control_cohort_TSNR3_FIXED113_REVIEW.csv); [E2 cohort](../data/e2/control_cohort_E2_EXPLORATORY.csv); E2 construction [e2_data.py](../tsn_sim/e2_data.py), dòng 161-172. | Các cardinality là thuộc tính fixture hiện tại; không dùng E1 cohort cho E2. |
| A | Schedule mọi 144 chuyến trước, chỉ lọc records tính Cost_ctl sau đó; Cost_all tính cả 144. | [objectives.py](../tsn_sim/objectives.py), `_cost`, dòng 169-186; [research_trial.py](../tsn_sim/research_trial.py), `dual_metrics`, dòng 117-135. | Cost_ctl đi vào J; Cost_all là chỉ tiêu riêng. Chuyến ngoài cohort vẫn chiếm slot. Nếu bất kỳ chuyến nào censored, complete Cost/J bị giữ unavailable. |

Fixed cohort tạo population so sánh ổn định giữa phương pháp, nhưng gồm mọi post-onset request tới cutoff 480 và chưa chứng minh tương đương `F_ctl` động của Huang. AF=delay>0 là metric khác; AF_all=144 kể cả all-normal không có nghĩa capacity loss mới làm ảnh hưởng 144 chuyến. Sáu shadow economic cases có thể đổi economic composition trong cùng fixed IDs; không gọi chúng là sáu ngày traffic độc lập. Điều kiện C03/C05 được giữ toàn bộ.

## 6. Eq. (12) và bất nhất Eq. (12)/Table 7

| Loại | Nội dung | Vị trí nguồn / triển khai |
| --- | --- | --- |
| H | Eq. (12) in `L_g=sum(j=1..T_imb)(q[g,j+1]-q[g,j])^2`. | §3.2, trang 6. Upper endpoint in là T_imb, không T_imb-1. |
| H | Constraint (2) nói quota trở về normal sau thời tiết suy giảm. | Trang 4, constraint (2). |
| H | Special DP ở C1=C2=31 có quota lặp (8,8,12,3), normal K=(16,12,15,5). | Table 6, trang 12. Đây là số của paper, không input TSN. |
| H | DP Load=0 ở Table 7, gồm dòng31; prose giải thích do quota các kỳ giống nhau. | Table 7 trang 12-13, dòng31 trang 13; prose ngay sau bảng trang 13. |
| A | Chọn endpoint first normal recovery: `IMBALANCE_PLUS_FIRST_RECOVERY`, không onset transition. | [objectives.py](../tsn_sim/objectives.py), `quota_load`, dòng 70-86; [research_step03.py](../tsn_sim/research_step03.py), `_L_from_quotas`, dòng 106-112; contracts `/stability`. Đây là convention TSN công bố trong bối cảnh ambiguity nguồn. |

**Đại số từ số của paper:** nếu coi `q[T_imb+1]` là first-normal quota, chuỗi degraded lặp trong Table 6 làm chênh nội bộ bằng 0, còn bước recovery cho

```text
(16-8)^2+(12-8)^2+(15-12)^2+(5-3)^2
=64+16+9+4=93, khác DP Load=0 tại Table 7.
```

93 là suy luận đại số kiểm tra nguồn, **không phải kết quả mô phỏng TSN mới**, không là số paper đã báo và không xác lập chắc chắn ý định tác giả. Không tự sửa Eq. (12), Table 7 hoặc endpoint của engine để ép khớp. TSN không triển khai special-case DP §5 trong bộ so sánh hiện tại.

Với zero-based j2/j3 suy giảm, j4 khôi phục:

```text
L = sum_g[(q[g,3]-q[g,2])^2+(K[g]-q[g,3])^2]
J = alpha*Cost_ctl+beta*L; reference alpha=beta=1
```

Không cộng normal-to-onset. `IMBALANCE_ONLY` có trong helper như lựa chọn được đặt tên, không convention ca chính. L mô tả biến động quota theo thời gian, không fairness giữa nhóm và không thời gian dọn backlog. Chấp nhận có điều kiện C08 giữ nguyên ambiguity, unknown author intent, units/scaling và sensitivity beta đã có; không nâng convention thành diễn giải duy nhất của toàn bộ paper.

## 7. Eq. (13), Algorithm 1/2 và Eq. (14): ba pha restricted

| Loại | Thành phần | Vị trí Huang | TSN hiện hành và con trỏ |
| --- | --- | --- | --- |
| H | Pha1 gộp `SC=sum_j C_j`, tối thiểu `sum_g v_g(A_g)`; grid suy giảm là `T_imb*tau/A_g`; pha1 không có L. | §4.1, Fig. 5, Eq. (13), trang 6; Algorithm 1 trang 7. | [emit.py](../tsn_sim/emit.py), `stage1_dp`, dòng 172-226; [objectives.py](../tsn_sim/objectives.py), `_windows`, dòng 188-204; `aggregate_cost`, dòng 206-208. Không thay proxy bằng minimum trên mọi split từng kỳ. |
| B | SC=24, A_g nguyên, 0<=A_g<=2K_g, sum A_g=24; aggregate window [120,240). | Hai kỳ reduced12 của fixture, không số paper. | [scenario.json](../config/scenario.json); [objectives.py](../tsn_sim/objectives.py), dòng 191-196. Normal grids vẫn tồn tại trước120 và từ240 tới720. |
| T | Hoàn thiện DP: V0(0)=0, unreachable=inf; real v_g(0), V_i(0)=sum v_g(0), không đặt zero-resource cost bằng0. | Algorithm 1 trang 7 chưa cho numerical initialization đầy đủ. | [emit.py](../tsn_sim/emit.py), dòng 198-224; [objectives.py](../tsn_sim/objectives.py), dòng 104-115,169-208. A=0 không có slot suy giảm nhưng vẫn tính chi phí chờ trong recovery. |
| T | DP giữ một lexicographically smallest representative theo sorted group IDs; không giữ tất cả tied aggregate vectors. | Algorithm 1 trang 7 update khi strict improvement, không nêu lex tie này. | [emit.py](../tsn_sim/emit.py), dòng 183-186,215-220. Tie cụ thể là công bố triển khai, không thêm định lý nguồn. |
| H | Pha2 tạo candidate strategies từ tổng A_g đã chọn bằng T_imb-1 distinct separators trong A_g+1 vị trí. | §4.2 trang 6-7, Algorithm 2 và Fig. 6 trang 8. | [emit.py](../tsn_sim/emit.py), `candidate_allocations`, dòng 229-257, mode `PAPER_DISTINCT_SEPARATORS`. |
| T | T=2: bounded pairs `(k,A_g-k)` với max(0,A_g-K_g)<=k<=min(K_g,A_g) tương đương một separator. | Một separator cho mỗi k=0..A_g; lọc cùng group caps. | [emit.py](../tsn_sim/emit.py), dòng 232-257. Không sao chép nguyên các dòng lỗi index/swap của pseudocode; kiểm toán tại [source audit](HUANG_STEP02_DISCREPANCIES.md), §6. |
| A | `ALL_BOUNDED_INTEGER` là miền rộng hơn khi T>2, không tự tương đương paper. | Fig. 6, trang 8: N=3,T=3 chỉ có6 distributions; weak compositions có10, gồm các zero ở giữa bị loại bởi distinct separators. | [emit.py](../tsn_sim/emit.py), dòng 238-242,258-271. Ca chính T=2 không gặp khác biệt này; future T>2 cần quyết định riêng. |
| H | Pha3 chọn path qua candidate set từng corridor bằng backtracking/layered search, giữ ràng buộc từng kỳ. | §4.3, Eq. (14), trang 8; Fig. 7 và phần tiếp trang 9. | [emit.py](../tsn_sim/emit.py), `search_candidates`, dòng 274-365. Exact search chỉ trong GIVEN candidates. |
| T | Dùng cùng alpha*Cost+beta*L cho path/objective; Eq. (14) in Cost+L là trường hợp unit weights hoặc có scaling được định nghĩa trước. | Eq. (6) trang4 có weights; Eq. (14) trang8 không viết weights. | [emit.py](../tsn_sim/emit.py), dòng 285-297,327,342-345. Giữ raw Cost/L và weights riêng, không lặng bỏ beta khi sensitivity. |
| T | Pha3 giữ selected totals pha1, tie lex; không retry A khác khi không có feasible combination; báo INFEASIBLE/NOT_READY rõ. | Phương pháp ba pha tạo candidates sau aggregate selection, §4.1-4.3 trang6-9; chính sách lỗi/tie cụ thể không được paper đặc tả đầy đủ. | [emit.py](../tsn_sim/emit.py), `three_stage_emit`, dòng 368-401; `search_candidates`, dòng 328-365. Không sửa caps hoặc tự fallback. |

Bằng chứng đóng băng tại [scientific JSON](../results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json), `/stage1_by_scenario`, và [phase1 oracle](../results/scientific_review/verification/phase1_oracle.json), `/scenarios`:

| Scenario | Tập tổng pha1 đạt minimum proxy đã ghi | Đại diện hiện hành | Proxy cost | Final per-period Cost_ctl tham chiếu |
| --- | --- | --- | ---: | ---: |
| E1 balanced V2 | (6,5,6,4,3) và (6,6,5,4,3) | (6,5,6,4,3) | 399051.5667 | 392955.9667 |
| E2 | (8,8,8,0,0), duy nhất | (8,8,8,0,0) | 550118.3333 | 547941.3333 |

Proxy và final Cost khác vì grid khác, không là lỗi phải ép cho bằng nhau. Minimum proxy pha1 và minimum J pha3 có điều kiện trên selected totals **không hợp thành global optimum Eq. (6)**. Pha1 bỏ L, đổi grid và giữ một A; pha3 không xét lại tổng khác hoặc đại diện tie còn lại. Counterexample **TEST_ONLY** đã có tại [source audit](HUANG_STEP02_DISCREPANCIES.md), §5: unique proxy winner dẫn J25, trong khi feasible plan bị loại cho J7. Đây là chứng cứ bác bỏ bảo đảm toàn cục tổng quát, không là kết quả E1/E2 hoặc optimizer mới. Giữ nguyên điều kiện C06/C11.

## 8. Rate, Need* và printed Need diagnostic

| Loại | Phương pháp / quy tắc | Nguồn và TSN |
| --- | --- | --- |
| H | Rate raw `q_gj=(C_j/C_normal)*K_g`. | Huang §6.2(i), trang9; [baselines.py](../tsn_sim/baselines.py), `rate_based`, dòng54-66. |
| H | Printed Need raw `q_gj=share_gj*K_g`, share là traffic nhóm/tổng traffic cùng kỳ. | Huang §6.2(ii), trang9; [baselines.py](../tsn_sim/baselines.py), `need_paper_literal_diagnostic`, dòng78-101. Không tự kết luận paper in sai. |
| A | Need* TSN raw `q_gj=share_gj*C_j`; primary comparator theo new-demand share, không backlog. | [baselines.py](../tsn_sim/baselines.py), `need_based_tsn_star`, dòng69-75; `period_demand`, dòng104-111. Thay K_g bằng sector capacity là chuyển thể có tên. |
| T | Rate và Need* integerize bằng Hamilton có cap, remainder giảm dần, tie tên nhóm tăng dần. | Paper không quy định đầy đủ Hamilton/tie. [baselines.py](../tsn_sim/baselines.py), `largest_remainder`, dòng18-51; targets hiện hành dưới caps. |
| T | Literal diagnostic chọn independent half-up, cho phép unused capacity; nếu invalid thì fail, không âm thầm repair. | Quy tắc rounding TSN công bố, không công thức nguồn. [baselines.py](../tsn_sim/baselines.py), dòng81-100. |

Vectors G1-G5 mỗi kỳ suy giảm, lấy từ [baseline consistency frozen](../results/e1_e2_audit/BASELINE_CONSISTENCY_EXPLORATORY.csv), fields `scenario/method/period_id/group_id/raw_quota_exact/integer_quota`:

| Vector | E1 | E2 |
| --- | --- | --- |
| Rate raw | (60/23,60/23,60/23,48/23,48/23) | như E1 |
| Need* raw | (8/3,8/3,8/3,2,2) | (10/3,10/3,10/3,4/3,2/3) |
| Rate Hamilton | (3,3,2,2,2), tổng12 | như E1 |
| Need* Hamilton | (3,3,2,2,2), tổng12 | (4,3,3,1,1), tổng12 |
| Printed Need half-up | (1,1,1,1,1), tổng5 | (1,1,1,0,0), tổng3 |

E1 Rate/Need* cùng plan/schedule là sự trùng quy tắc trong fixture, không hai đối chứng độc lập. Literal chỉ cấp10/24 E1 hoặc6/24 E2 trong hai kỳ, nên không dùng nó làm bằng chứng superiority khi capacity-matched. C07 giữ exact formula, rounding/tie, sensitivity đã có và không chọn tie thuận lợi hậu nghiệm.

Khác mức thông tin cũng phải được nêu: E-MIT dùng toàn bộ request times, costs/type/passengers và capacity biết trước để tính objective offline; Rate tạo quota từ caps/capacity ratio; Need* từ counts new demand/capacity/caps. Mọi144 request đi qua cùng scheduler không có nghĩa mọi quota maker khai thác lượng thông tin chi tiết tương đương.

## 9. Recovery, phục vụ nhóm và giới hạn kết luận

| Loại | Nội dung đối chiếu | Nguồn / triển khai / điều kiện |
| --- | --- | --- |
| H | Recovery nguồn gắn demand-capacity balance và flow-control time. | §2.2, Eqs. (1)-(4), trang3; Fig.1 trang4. |
| A | TSN báo cả first-zero backlog và sustained-excess-clear so same-scenario all-normal từ restore240, quan sát ở biên cuối kỳ. | [research_audit.py](../tsn_sim/research_audit.py), `_recovery`, dòng86-117; [audit JSON](../results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json), `/definitions`. Chưa chứng minh đồng nhất Eq. (4), T_rec hoặc CTOT. |
| A | Group means/max, quota0 duration, backlog và C/q/n là báo cáo mô tả; không thêm fairness/min-service/max-wait constraint vào objective. | Huang Eqs. (6)-(14) không cung cấp fairness TSN; [reference group metrics](../results/scientific_review/REFERENCE_GROUP_METRICS_EXPLORATORY.csv), lọc scenario/method/group/scope. Giữ điều kiện C10. |

First-zero không yêu cầu mọi kỳ tương lai zero; sustained-excess chỉ được xác lập tới horizon720 và theo all-normal đã chọn. Last admission và unfinished phải báo riêng. Ví dụ E2 E-MIT G4 excess-clear360 nhưng first-zero540; G5 first-zero300 vẫn có last admission465. Đó là quan sát scheduler đã đóng băng, không số CTOT khai thác. Điều kiện C09 yêu cầu giữ hai recovery song song.

E2 E-MIT reference có G4/G5 aggregate0 và quota0 suốt120phút; max delay134/88phút. Zero-resource groups vẫn có cost: proxy v_G4(0)=112567.4667, v_G5(0)=29882.0667, không bị loại khỏi population. Hai kỳ suy giảm E2 E-MIT dùng24/24 quota, Rate21/24, Need*23/24; phải phân biệt sector capacity, allocated quota và actual admissions. `C-n=(C-sum(q))+(sum(q)-n)`. Với q=0, n/q là null; không tự0%/100%. Quota0 minutes không là individual wait; max end-period backlog không là continuous peak. Các nguồn đã khóa: [scientific JSON](../results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json), `/primary`, `/primary_groups`, `/stage1_costs`; [unused degraded slots](../results/scientific_review/UNUSED_DEGRADED_SLOTS_EXPLORATORY.csv).

Chỉ được kết luận mô tả và so sánh có điều kiện trong hai deterministic synthetic benchmarks. E1 sang E2 đổi demand, request placement, roster và cohort; không là thí nghiệm nhân quả chỉ thay demand. Chạy lại cùng fixture không tạo statistical sample; sáu shadow economic cases/scenario không thành sáu ngày quan trắc. Existing beta/cost sensitivities chỉ bao phủ những điểm đã khai báo; không chứng minh robustness với mọi timing, prices, capacity hoặc fairness.

Nhãn nguyên nhân suy giảm không tham gia phép tính khi capacity là exogenous input. Vì vậy có thể thảo luận nguyên nhân khác thời tiết ở mức mô hình trừu tượng; chưa xác nhận causal model, quy tắc hoặc hiệu lực thực tế của bất kỳ sự cố cụ thể nào. Không chuyển phần trăm cải thiện Beijing trong paper sang TSN.

Cách gọi phù hợp là **Huang-oriented/adapted three-stage E-MIT: minimum aggregate proxy ở pha1; minimum J có điều kiện trong selected totals/candidate set ở pha3**. Tái lập/tests/oracles xác nhận những miền đã khai báo; không phê duyệt global Eq. (6), actual TSN superiority, fairness, operational safety hoặc deployment. C02-C11 được người nghiên cứu chấp nhận có điều kiện không xóa các giới hạn khoa học này; C12 vẫn chỉ DRAFT trao đổi GVHD.

## 10. Phạm vi công việc của tài liệu

Chỉ đọc PDF, mã TSN, hợp đồng/dữ liệu/kết quả đóng băng và hồ sơ acceptance_v1; không chạy thêm tối ưu/mô phỏng, không tạo global optimizer, không thay input, algorithm, baseline, weights hoặc kết quả. Tài liệu mới này không thay các audit lịch sử. Các vị trí hàm/dòng được đối chiếu với bản mã nằm trong snapshot trước đợt freeze; JSON dùng pointer, CSV dùng khóa lọc và field cụ thể để truy vết.
