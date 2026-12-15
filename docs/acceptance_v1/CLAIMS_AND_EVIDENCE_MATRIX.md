# Ma trận kết luận và bằng chứng — nghiệm thu cấp2

**READY_FOR_RESEARCHER_SIGNOFF — EXPLORATORY_NOT_FINAL.**

Phân loại dưới đây là đánh giá bằng chứng của Codex, **không phải cho phép
phát hành**. C01 xác nhận nguyên tắc; C02–C12 vẫn chờ người nghiên cứu.
Các điều kiện chưa ký vẫn áp dụng cả với một mệnh đề có đủ bằng chứng số học.
Không đổi kết quả hoặc tối ưu thêm để lựa chọn câu kết luận.

## 1. Quy ước và nguồn

- `SUPPORTED_WITHIN_SYNTHETIC_BENCHMARK`: quan sát hoặc kiểm tra trực tiếp
  đúng các fixture/phương pháp đã đóng băng; không suy rộng ra thực tế.
- `SUPPORTED_WITH_EXPLICIT_LIMITATIONS`: chỉ đủ căn cứ nếu giữ rõ phạm vi,
  công thức, giả định hoặc tính có điều kiện ngay cùng kết luận.
- `INSUFFICIENT_EVIDENCE`: chưa có đủ căn cứ cho mệnh đề dự kiến; chỉ được
  trình bày là vấn đề còn mở, không biến thành kết luận thuận.
- `NOT_PERMITTED_TO_CLAIM`: không được sử dụng như kết luận của bộ nghiên
  cứu hiện tại, do vượt miền kiểm chứng, trái bằng chứng hoặc suy diễn sai.

Ký hiệu nguồn, với pointer JSON dùng chỉ số0:

- **S**: [scientific JSON](../../results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json).
  Sáu trường hợp chính tại `/primary/0,1,2,4,5,6` (E1/E2×ba phương pháp).
- **A**: [audit JSON](../../results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json).
- **B**: [report JSON](../../results/report_package_v1/REPORT_DATA_EXPLORATORY.json),
  `/tables`; CSV B01–B10 và hình F01–F09 truy vết theo source/hash/pointer.
- **O**: [phase1 oracle](../../results/scientific_review/verification/phase1_oracle.json)
  và [cost-case oracle](../../results/scientific_review/verification/cost_case_oracle.json).
- **H**: [Huang PDF](../../references/Huang_et_al_2019.pdf), trang in được nêu.
- **V**: [kiểm toán artifacts lượt này](verification/ARTIFACT_CONSISTENCY.json)
  và [kiểm chứng kỹ thuật cuối](verification/FINAL_TECHNICAL_VERIFICATION.json).

Tên E-MIT dưới đây luôn là triển khai ba pha restricted; Need* luôn là
**chuyển thể TSN**. Cùng scenario/cost/cohort/beta/boundary mới được so J.
Cost là proxy units; delay là phút; L là quota²; J là điểm hỗn hợp.

## 2. Ma trận kết luận K01–K28

| ID | Mệnh đề dự kiến và phân loại | Bằng chứng cụ thể | Điều kiện/phạm vi phải đi cùng; mục nghiệm thu |
| --- | --- | --- | --- |
| K01 | Hai fixture đều144request,12kỳ;23→12→23; D_E1=(4,4,4,3,3),D_E2=(5,5,5,2,1). **SUPPORTED_WITHIN_SYNTHETIC_BENCHMARK** | scenario JSON; E2 `/scenario`; CSV khóa; B10; V raw_schedule checks. | Đây là thiết kế tổng hợp, không số đo traffic/capacity TSN. C01–C03. |
| K02 | Bộ kiểm thử hiện hành233tests, validator E1/E2 và bảo toàn305tệp đã được kiểm tra trong lượt này. **SUPPORTED_WITHIN_SYNTHETIC_BENCHMARK** | V; initial/final logs; PRE/POST_ACCEPTANCE manifests. | Phân biệt unit tests với8022phép đối chiếu số liệu; không coi PASS là nghiệm thu khoa học. C12. |
| K03 | Tại đúng beta1, E-MIT có Cost_ctl thấp hơn hai heuristic ở E1/E2, đồng thời L và max delay lớn hơn. **SUPPORTED_WITHIN_SYNTHETIC_BENCHMARK** | B01 `/tables/COMPARISON`; S `/primary/0,1,2,4,5,6/metrics` và group metrics; F01. E1 Cost392955.97 vs412105.63,L57 vs25,max68 vs67.5. E2 Cost547941.33 vs893130.93/697428.67,L45 vs25/27,max134 vs78/74. | Đây là quan sát tại cấu hình/giá/cohort cố định; không gọi phương pháp tốt hơn chung. C02–C08,C10–C12. |
| K04 | Rate và Need* TSN có cùng quota và schedule trong E1; E2 khác nhau. **SUPPORTED_WITHIN_SYNTHETIC_BENCHMARK** | A `/baseline_plan_identity`; V `E1_Rate_NeedStar_group_periods_and_schedule_identical`; B02; F03/F04. | E1 không tạo hai bằng chứng đối chứng độc lập. C07. |
| K05 | E2 E-MIT G4/G5 q0 trong120phút; max delay134/88, max backlog cuối kỳ5/2;144chuyến hoàn tất. **SUPPORTED_WITHIN_SYNTHETIC_BENCHMARK** | S `/primary/4/schedule_flights/32` E2F033106→240; `/46` E2F047152→240; B03,F05; V max_delay_witnesses. | Không suy completion thành fairness; q0minutes khác individual wait; backlog cuối kỳ không continuous peak. C10. |
| K06 | E2 suy giảm: E-MIT q/n24/24,Rate24/21,Need*TSN24/23; bốn unused slots không có chuyến ready. **SUPPORTED_WITHIN_SYNTHETIC_BENCHMARK** | A `/capacity_windows/13,16,19`; S `/slot_traces/1312,1313,1325,1567`; B08; V idle witnesses. | Theo exact slot/no-early policy, không chứng minh đối chứng phù hợp mọi mục tiêu. Không chuyển slot/vay quota ngầm. C02,C07,C10. |
| K07 | AF_all=144 cả all-normal và suy giảm, nên AF tuyệt đối không phân biệt tác động cú sốc ở hai fixture. **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | A primary/group/normal metrics; S `/primary/*/metrics`; B01/B03. | AF đếm delay>0, không đếm số chuyến tăng chậm do suy giảm; mainmeanTD/N khác paperAD=TD/AF. C05,C09. |
| K08 | Pha1 chọn minimum của proxy đã định nghĩa: E1 hai tie, giữ(6,5,6,4,3); E2 unique(8,8,8,0,0). **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | O `/scenarios/E1/enumeration`, `/scenarios/E2/enumeration`; S `/stage1_by_scenario`, `/stage1_costs`;1146checks lịch sử. | Aggregate grid120/A,Cost-only,realv(0),fixed cohort; không bằng finalCost/J. Không tuyên bố đã xét finalJ của tie E1 còn lại. C06,C11. |
| K09 | Pha3 tìm minimum J có điều kiện theo selected totals và candidate set đã khai báo. **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | H §4.2–4.3,Alg2,Fig7; `emit.py`; independent audit/oracles về restricted search. | T2,caps/equality,tie cụ thể; không minimum trên mọi aggregate hoặc global Eq6. C06,C11. |
| K10 | Cost_ctl fixed113/112 và Cost_all144 được cộng đúng từ cùng schedule, chỉ Cost_ctl vào J. **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | B01/B03; V additional_raw_schedule_checks; V2/E2 `/control_cohort`; raw CSV. | CohortTSN trước tối ưu, không literal dynamicF_ctl; original hourly rates×delay/60,proxyunits,censor/null. C03–C05,C08. |
| K11 | E1 E-MIT hết excess420/firstzero540;Rate/Need*480/540; E2 sector E-MIT/Need*540/540,Rate600/600. **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | B05/B06; S sector/group recovery; F02–F07; A definitions. | Boundary cuối kỳ60phút; duration từ240; sustained qua mọi nhóm/mọi kỳ quan sát tới720; last admission riêng,không Eq4/CTOT. C09. |
| K12 | Beta0/1/100/1000 đổi đánh đổi Cost–L trong selected totals; E2 G4/G5 vẫn0. **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | A `/sensitivity`; B07; F08/F09. E1L57→37→27; E2L45→35 tại1000. | Không thay pha1; baseline chỉ rescore J,không tối ưu theo beta; không so J khácbeta như cùng thang điểm. C06,C08,C10. |
| K13 | Giữ128/16 và bucket counts vẫn có thể đổi kế hoạch khi đổi vị trí cost-ID; E1Rotate+2TD2730→2760. **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | S `/cost_cases`, `/cost_attributes`, `/cost_components`; scientific report§4; cost-case oracle. | Sáu shadow economic cases,không sáu trafficdays; cùng giá mới thì so repriced reference; không xếp Cost/J chéo bộ giá. C03–C05,C08,C11. |
| K14 | Eq5 MIT và Eq8 slot spacing là hai đại lượng khác nhau; q4 cho7 và15phút. **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | H p4Eq5,p5Eq8,p6Fig4; discrepancies; separate scheduler helper. |7phút là count term/max với supplied separation phù hợp, không chứng minh actual pair safety/cross-period separation; q0NA/no slots. C06,C11. |
| K15 | Có bất nhất endpoint giữa cách đọc Eq12 có phục hồi và Table7 special-case Load0. **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | H p6Eq12,p12Table6,p12–13Table7/prose; C08 matrix. Manual `(16−8)^2+(12−8)^2+(15−12)^2+(5−3)^2=93` vs0. | Chỉ là đối chiếu đại số nguồn,không TSNrun mới; unknown author intent. Không đổi engine hay gọi mọi phần paper nhất quán. C08. |
| K16 | Có thể đặt bài toán giảm năng lực ngoài thời tiết ở mức capacity ngoại sinh trừu tượng. **SUPPORTED_WITH_EXPLICIT_LIMITATIONS** | H §2.3/Eq7 lấycapacity làm input; scenario JSON mô tả series23/12. | Tính cấu trúc mô hình,không là thí nghiệm/validation nguyên nhân phi thời tiết; cơ chế route/groupcapacity/restoration có thể khác và chưa được mô hình hóa. C01,C02,C11. |
| K17 | Timing/capacity/nhóm/type-ID mô tả đúng một ngày TSN đại diện hoặc robust với mọi pha timing. **INSUFFICIENT_EVIDENCE** | Nguồn chỉ synthetic/provisional; reference STAR coavailabilityunverified; chưa có multi-day/phase study. | Chỉ nêu thiếu chứng cứ,không đưa mệnh đề này vào kết luận thuận. C02,C03,C11. |
| K18 | 150/30 khách và mappingA320→M/ATR72→L đo chi phí thực của TSN. **INSUFFICIENT_EVIDENCE** | H cho hourly classes/rates,không physicalmapping/counts; scientific passenger component≈72%. | Có thể xin duyệt hypothetical weights; không biến thành airline saving thực. C04. |
| K19 | Fixed113/112 tương đương đúng dynamic F_ctl hoặc hai recovery tương đương Eq4 Huang. **INSUFFICIENT_EVIDENCE** | H Eqs1–4,10; TSN cohorts/recovery rõ khác construction. | Không có proof equivalence; giữ tên proxy/observation. C05,C09. |
| K20 | Quota0/max134/88 được chấp nhận về fairness hoặc mức phục vụ nghiệp vụ. **INSUFFICIENT_EVIDENCE** | Không có approvedservice/fairness criterion hoặc threshold; S chỉ mô tả outcome. | Người nghiên cứu quyết định acceptability nghiên cứu; không tự thêm constraint hoặc kết luận an toàn. C10. |
| K21 | E-MIT là tối ưu toàn cục Eq6 trên E1/E2 hoặc mọi input. **NOT_PERMITTED_TO_CLAIM** | Proxy bỏL,giữselectedA; TEST_ONLY counterexample J25vs7; không có globalE1/E2oracle. | Chỉ được dùng conditionaloptimum K08/K09. Kết quảtoycounterexample không là sốTSN. C06,C11. |
| K22 | E-MIT luôn tốt hơn,công bằng hơn hoặc ổn định hơn trong thực tế. **NOT_PERMITTED_TO_CLAIM** | Chỉ2fixtures,unequalinformation,L/max có trade-off; không approvedfairness/realworldvalidation. | Loại tuyên bố phổ quát; diễn đạt K03/K05 đúngscope. C07,C08,C10,C11. |
| K23 | Có thể dùng schedule này làm CTOT/điều hành hoặc chứng nhận phân cách TSN. **NOT_PERMITTED_TO_CLAIM** | Abstractgate,no trajectories/travel time/continuous pair rules/operational validation. | Không có quy trình khai thác hay safety assessment; workflow candidate chỉ là nghiên cứu. C01,C11,C12. |
| K24 | Need* là nguyên văn Huang; Need literal là capacity-matched baseline. **NOT_PERMITTED_TO_CLAIM** | H p9share×K_i khácshare×Cw; literal E1/E2 chỉ10/24 và6/24. | Gọi rõ chuyển thể TSN/chẩn đoán,không che underallocation. C07. |
| K25 | J giữa E1/E2,giá hoặc beta khác nhau là cùng thang điểm; J là tiền. **NOT_PERMITTED_TO_CLAIM** | Cost/cohort/weights/signatures khác;Lquota² vàCostproxykhácđơn vị. | So cùng signature, báo rawCost/L và units; không quyđổiVND/USD. C04,C05,C08. |
| K26 | Chênh E1–E2 chứng minh riêng hiệu ứng nhân quả của nhu cầu lệch. **NOT_PERMITTED_TO_CLAIM** | Demand,timing,typeplacement,cohort cùng đổi; không one-factor design. | Chỉ so mô tả hai cấu hình,không causal attribution. C02,C03,C05,C11. |
| K27 | 233tests hoặc đề xuất Codex đồng nghĩa C02–C12/GVHD đã APPROVED. **NOT_PERMITTED_TO_CLAIM** | Yêu cầu hiện tại xác địnhpending; phiếu/signature/formaldate trống; technical evidence không là acceptance. | C01chỉ nguyên tắc; giữEXPLORATORY_NOT_FINAL và C12PENDING. |
| K28 | Kết quả này cho số tiền tiết kiệm VND/USD,ưu thế có ý nghĩa thống kê hoặc hiệu quả của một nguyên nhân sự cố cụ thể. **NOT_PERMITTED_TO_CLAIM** | Không currency calibration,statistical sample,uncertainty/causalmodel hoặc incidentdata. | Không thay đơn vị/đặt confidenceinterval/tỷ lệ khai thác khi không có nguồn. C04,C11,C12. |

## 3. Cách dùng ma trận khi ký C12

Người nghiên cứu ghi rõ ID Kxx và câu chữ được phép ở phiếu ký. Hai nhóm
SUPPORTED chỉ có thể dùng cùng các giới hạn và điều kiện C02–C11 chưa ký;
chúng chưa phải kết luận nghiên cứu chính thức. Nhóm INSUFFICIENT phải giữ
là câu hỏi/giới hạn; nhóm NOT_PERMITTED không được nâng thành kết luận chỉ
bằng phê duyệt hành chính. Khi cần thêm bằng chứng hoặc thay mô hình, lập
phiên bản/tác vụ riêng; không thay các số đã khóa trong phiên nghiệm thu.
