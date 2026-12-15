# Hợp đồng nghiên cứu TSN_SIM — đề xuất nghiệm thu v1, lớp bổ sung

**DRAFT — EXPLORATORY_NOT_FINAL.** Đây là phiên bản tài liệu đề xuất mới;
không sửa hợp đồng DRAFT, JSON, dữ liệu, thuật toán hoặc kết quả cũ.
Không có chữ ký, ngày phê duyệt chính thức hoặc quyết định GVHD được tạo.

## Quan hệ với bản gốc và thứ tự thẩm quyền

[RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md)
gồm557 dòng, đủ chín mục và sổ C01–C12, được **dẫn nhập toàn bộ bằng tham
chiếu bất biến**, không xóa hoặc thay bản gốc. SHA256 bản gốc:

`41975024d752309f98b4989fd85362c19f867c965be77dfc6692d07ee0bb5d5b`

Chín mục dưới đây giữ mục đích, dữ liệu, công thức, constraints và disclosures
của bản gốc, được đối chiếu cụ thể theo khoảng dòng. Khi có khác biệt về
trạng thái hiện tại hoặc mức chắc chắn của L, **lớp bổ sung này** ghi rõ cập
nhật từ yêu cầu người nghiên cứu và source review; không diễn giải ngược
thành việc nguồn cũ đã được sửa hoặc chấp thuận.

[Yêu cầu hiện tại](verification/REQUEST_USER_PROVIDED.txt) là nguồn xác nhận:
C01 thống nhất nguyên tắc phạm vi; C02–C12 chưa có phê duyệt riêng bằng văn
bản. [Provenance](verification/REQUEST_PROVENANCE.json) giữ formal date,
signature và supervisor approval bằng null. Historical USER_APPROVED trong
V2/R1–R6 là lịch sử fixture; nó không lấn át sổ quyết định mới. Các đề xuất
Codex dưới đây không là quyết định người nghiên cứu.

## 1. Mục tiêu, phạm vi và câu hỏi — C01

Dẫn nhập nguyên Mục1 bản gốc, dòng20–57. Phạm vi **đã được người nghiên cứu
xác nhận về nguyên tắc trong yêu cầu hiện tại**:

> Nghiên cứu, mô phỏng và đánh giá thuật toán E-MIT trên mô hình phân khu tổng hợp có tham chiếu TSN ARR; không xây dựng mô hình tái hiện chính xác hoạt động khai thác thực tế tại Tân Sơn Nhất.

Trạng thái C01: `RESEARCHER_CONFIRMED_IN_PRINCIPLE`, không suy ra formal
approval, chữ ký/ngày hoặc chấp thuận GVHD. Khẳng định này cập nhật dòng510
của DRAFT **chỉ ở lớp bổ sung**; bản gốc còn nguyên PENDING lịch sử.

Giữ câu hỏi về phân bổ/quota/Cost/TD/L, đánh đổi nhóm/recovery/capacity, nhạy
timing/cost-ID/rounding và giới hạn tối ưu. Năm abstract groups/gates, VVTS
ARR/RWY25L/R và AIP01/10/2026 là reference context; không mô phỏng VVLT,
quỹ đạo, GUI, CTOT/ETOT hoặc phân cách an toàn. Không thêm ràng buộc công bằng, chậm tối đa hoặc phục vụ tối thiểu
hay mở/sửa/import/copy S06. Đề xuất Codex C01: **ACCEPT_WITH_CONDITIONS**
để giữ đúng phạm vi hẹp này, không rộng thành nghiệm thu C02–C12.

## 2. Benchmark và timing — C02

Dẫn nhập Mục2 bản gốc, dòng58–116, và
[giả định Mục1](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md#a01).
Mỗi scenario144 request; E1 D=(4,4,4,3,3), E2 D=(5,5,5,2,1); K=(5,5,5,4,4);
12 kỳ 60 phút; nhu cầu 8 kỳ dừng 480; horizon 720; capacity23/23/12/12/23…,
suy giảm j2/3, phục hồi 240; G4/G5 cap 4+4, budget 8, rho 0.5, không vay chéo.
Giữ midpoint/stagger exact và offsets(-2,-1,0,1,2), ID/gate không đổi trong
mỗi scenario. Các bảng thời điểm/nhu cầu/nhóm đầy đủ ở Mục1 tài liệu giả định.

Các số23/12, năm nhóm và timing là thiết kế tổng hợp, **chưa có căn cứ hiệu
chỉnh thực nghiệm hoặc năng lực ATS công bố trong hồ sơ**. Nhãn nguồn E1
PROVISIONAL và E2 EXPLORATORY được giữ. Đề xuất C02 **REVISE** phần lý do
benchmark/tính đại diện/grid phase; không ra lệnh đổi lịch/capacity.
Trạng thái thật: **PENDING_RESEARCHER_REVIEW**.

## 3. Aircraft proxy, vị trí ID và hành khách — C03–C04

Dẫn nhập Mục3 bản gốc, dòng118–189, và
[giả định Mục2](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md#a02).
Giữ128/16 mỗi scenario, 16/2 mỗi kỳ; E1 balanced V2 ATR theo nhóm(4,3,3,3,3),
E2(5,4,4,2,1). Bảng cặp nhóm8 kỳ, rotation và đủ16 ID ATR mỗi scenario được
ghi tại Mục2 giả định và CSV nguồn; các ID còn lại là A320. Không lấy V1 cũ
làm E1 hiện hành. Roster là kinh tế tổng hợp, không là fleet quan trắc.

Giữ A320→M:2916+150×50=10416/giờ; ATR72→L:208+30×50=1708/giờ, minute delay
chia60. Table 3 Huang trang 6 và Eq. (11) trang 5 cho coefficients, không tự cho
mapping TSN hoặc 150/30 khách. Proxy kinh tế không là wake; đơn vị không tự
gọi VND/USD. Báo sáu shadow cost cases và nhạy ID cùng reference được định giá lại.

Đề xuất C03 **ACCEPT_WITH_CONDITIONS**: transparent synthetic roster và báo
nhạy. C04 **REVISE**: bổ sung rationale economic mapping/passenger/scaling và
giới hạn so sánh. Hai trạng thái thật đều **PENDING_RESEARCHER_REVIEW**;
không sửa roster/hệ số từ việc lập đề xuất này.

## 4. Cost, fixed cohort và tham chiếu — C05

Dẫn nhập Mục4 bản gốc, dòng191–245, và
[giả định Mục3](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md#a03).
Giữ `d=s-a>=0`, `Cost(S)=Σw_f*d_f/60`, cohort trước tối ưu
`a>=120 OR same-scenario all-normal scheduled>=120`. E1 fixed113 gồm 108
post-onset + 5 carry-in TSNF032…036; E2 fixed112 gồm 108 + 4 E2F033…036. Ngoài cohort
31/32; N_ctl theo nhóm(25,25,25,19,19)/(31,31,31,13,6). Xếp lịch đủ 144 trước
lọc Cost, Cost_ctl dùng J, Cost_all 144 bổ sung. Giữ censor/null và ID đầy đủ.

Frozen cohort chưa được chứng minh tương đương dynamic F_ctl theo T_fc/T_rec
Huang; gate delay không là CTOT. Đề xuất C05 **ACCEPT_WITH_CONDITIONS** với
tên proxy và disclosures scope. Trạng thái thật **PENDING_RESEARCHER_REVIEW**.

## 5. MIT/slot, ba pha, DP và objective — C06/C08/C11

Dẫn nhập Mục5 bản gốc, dòng247–345, với bổ sung bất nhất L dưới đây; chi tiết
tại [giả định Mục4](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md#a04)
và [Mục5](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md#a05).

Eq5 `MIT=max(floor(tau/(2q)),sep)` khác Eq8 `tau/q`; với q=4: MIT=7 phút; slot_span=15 phút. q0 là NA và không có
slot. Exact slotting không là physical ATC separation. Giữ Eq8 exact thay
ví dụ 60/8=7; no-early >= theo trang 5 và công khai dấu > trang 4; ranh giới kỳ chưa
có quy tắc phân cách liên tục. TSN dùng q<=K thay Eq. (7) in q<K, sector equality
trong E-MIT, shared budget8 không vay.

Pha 1 `SC=24`, A nguyên trong bounds 0…2K, tổng A=24; một grid [120,240), span 120/A, không có L;
v(0) recovery-only cost thật. Khởi tạo DP đầy đủ `V0(0)=0,V0(s>0)=inf,Vi(0)=Σv(0)`;
unavailable/censor trả NOT_READY. Lex giữ một representative; E1 có hai min proxy
giữ(6,5,6,4,3), bỏ tie(6,6,5,4,3); E2 unique(8,8,8,0,0). Pha 2 bounded pairs
tương đương separators chỉ cho T2. Pha 3 giữ selected A, equality/caps, tie lex;
không có tổ hợp thì INFEASIBLE, không retry. Conditional min không là global optimum Eq. (6).

TSN hiện dùng `L=Σg[(qg3-qg2)^2+(Kg-qg3)^2]`, qg4=Kg, không cộng bước onset;
`J=alpha*Cost_ctl+beta*L`, ca chính 1:1, beta0/100/1000 sensitivity; báo riêng Cost/L,
J có đơn vị hỗn hợp, không là tiền/công bằng và không so khác scope/giá/beta/scenario.

**Bổ sung source review, thay mức chắc chắn tuyệt đối của dòng319 bản gốc:**
Eq. (12) trang 6 có upper limit T_imb, chứa qT+1; hiểu qT+1 là first restored quota là diễn
giải TSN có tên. Tuy nhiên Table 7 trang 12–13 cho special DP Load=0; Mục 6.5 trang 13
giải thích do các degraded quotas giống nhau. Table 6 trang 12, C=31, cho repeated
q=(8,8,12,3), normal K=(16,12,15,5): Eq12 recovery-inclusive theo **đại số từ
paper** cho L=64+16+9+4=93, trong khi Table 7 trang 13, C=31, DP Load=0. Đây là bất nhất
endpoint giữa equation/experiment; không biết chủ ý tác giả. **93 không là
kết quả TSN mới**, không có simulation run mới hay đổi engine. Biến thể DP quota cố định từng kỳ ở Section 5 chưa được triển khai. Đề xuất C08 **REVISE**
giải trình endpoint/scaling; không yêu cầu âm thầm đổi L hoặc alpha/beta.

Đề xuất C06 và C11 **ACCEPT_WITH_CONDITIONS** cho completedDP/tie/restricted
scope và giới hạn khái quát. C06/C08/C11 thật đều **PENDING_RESEARCHER_REVIEW**.

## 6. Đối chứng, rounding và thông tin — C07

Dẫn nhập Mục6 bản gốc, dòng347–387, và
[giả định Mục6](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md#a06).
Rate raw=(Cj/23)Kg, Need literal=share*Kg theo Mục 6.2 trang 9; Need* TSN=share*Cj là
chuyển thể, share=new requests không backlog. Giữ Hamilton có cap/lex cho
Rate/Need*, independent half-up cho literal diagnostic. E1 Rate=Need* cùng
(3,3,2,2,2), E2 Need*(4,3,3,1,1); literal E1/E2 tổng 5/3 mỗi kỳ, thiếu cấp.
Paper không chỉ rõ Hamilton/tie; công khai sensitivity/invalid overcapacity.
E-MIT khai thác offline request/type/cost nhiều hơn heuristic; cùng input
không đủ bảo đảm comparator fairness.

Đề xuất C07 **REVISE** rationale cho primary comparator/new-demand/rounding
và mức thông tin; không đổi baseline từ kết quả đã xem. Trạng thái thật
**PENDING_RESEARCHER_REVIEW**.

## 7. Chỉ tiêu, hồi phục, nhóm và capacity — C09–C10

Dẫn nhập Mục7 bản gốc, dòng389–452, và
[giả định Mục7](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md#a07).
Giữ TD/AF/Cost/all/ctl; mean TD/N gồm zero, affected mean TD/AF riêng (paper AD
trang 10=TD/AF). Báo first-zero và sustained-excess qua từng nhóm/mọi kỳ quan sát
tới 720, duration từ 240, last admission riêng; không gán thành Eq. (4)/CTOT.
E1 E-MIT excess 420/zero 540; E2 G4 excess 360/zero 540; G5 zero 300, last 465.

E2 G4/G5 quota0 cả 120 phút, max 134/88; G4 carry-in 106→240, G5 request 152→240;
Hoàn tất 144 chuyến không là bằng chứng công bằng. Chưa có ngưỡng phục vụ/chậm tối đa do người nghiên cứu
duyệt. Không thêm fairness constraint. Giữ `C-n=(C-Σq)+(Σq-n)`; tỷ lệ có mẫu số 0 trả
null; E2 suy giảm E-MIT 24/24, Rate 21/24, Need* 23/24; literal 6/24. Timing ảnh hưởng
idle slot; không dời/vay để cải thiện số. Không lấy tỷ lệ toàn horizon thay
cửa sổ suy giảm hay coi utilization cao là chất lượng tốt hơn.

Đề xuất C09 và C10 **ACCEPT_WITH_CONDITIONS** cho mô tả minh bạch; researcher
vẫn phải quyết định chấp nhận burden nhóm hoặc yêu cầu biến thể riêng.
C09/C10 thật đều **PENDING_RESEARCHER_REVIEW**.

## 8. Tiêu chí nghiệm thu và nội dung công bố — C11–C12

Dẫn nhập Mục8 bản gốc, dòng454–500, và
[giả định Mục8–9](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md#a08).
Giữ các tiêu chí bảo toàn, input đúngV2/E2, số học/đơn vị/censor/signature,
scheduler, restricted search, comparators và disclosures. Test/oracle PASS
không nghiệm thu tính đại diện/xác nhận nhân quả/công bằng hay kết luận.

Hai fixture xác định/sáu bộ giá không đủ kết luận thống kê, khái quát hoặc
ưu thế khai thác. Không có bằng chứng global Eq. (6), an toàn hoặc triển khai TSN thực tế. Nguyên nhân
khác thời tiết chỉ chuyển ở mức **capacity ngoại sinh giả định**, không
xác nhận nhân quả hay tương đương tác động nghiệp vụ. E1/E2 khác nhiều yếu tố,
không gán chênh Cost/J riêng cho skew demand.

Kết quả vẫn EXPLORATORY_NOT_FINAL. Sau review cấp2 hồ sơ tối đa
READY_FOR_RESEARCHER_SIGNOFF; phát hành kết luận chính thức cần quyết định
C12 về câu chữ/phạm vi/điều kiện. Không sửa dữ liệu/engine/đầu ra/trạng thái cũ.
Đề xuất hoàn thiện tài liệu không là lệnh chạy optimizer mới.

## 9. Sổ quyết định mới và điều kiện phát hành — C01–C12

Dẫn nhập đủ Mục 9 bản gốc, dòng 502–557, **nhưng trạng thái hiện tại đọc theo
bảng dưới**, căn cứ yêu cầu mới. Không điền các ô chữ ký/ngày gốc. Phiếu
quyết định mới tại [RESEARCHER_SIGNOFF_SHEET.md](RESEARCHER_SIGNOFF_SHEET.md).

| ID | Đề xuất Codex | Trạng thái thật hiện tại | Điều kiện còn mở |
| --- | --- | --- | --- |
| C01 | ACCEPT_WITH_CONDITIONS | RESEARCHER_CONFIRMED_IN_PRINCIPLE | Chỉ câu phạm vi tổng hợp tham chiếu TSN; không tự tạo phê duyệt chính thức/chữ ký/GVHD |
| C02 | REVISE | PENDING_RESEARCHER_REVIEW | Lý do năm nhóm, 23/12, timing/horizon, đại diện/grid |
| C03 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_REVIEW | Roster giả định 128/16, nhóm/kỳ/ID và độ nhạy |
| C04 | REVISE | PENDING_RESEARCHER_REVIEW | Mapping kinh tế, 150/30 khách, rate 50/đơn vị và scaling |
| C05 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_REVIEW | Fixed113/112, scope proxy và censor; không đồng nhất dynamic F_ctl |
|C06 |ACCEPT_WITH_CONDITIONS |PENDING_RESEARCHER_REVIEW |Khởi tạo DP đầy đủ,v(0),mộttie,conditionaloptimum,T2 |
| C07 | REVISE | PENDING_RESEARCHER_REVIEW | Comparator chính, Need* chuyển thể, Hamilton/tie, new demand/thông tin |
| C08 | REVISE | PENDING_RESEARCHER_REVIEW | Endpoint Eq. (12)/Table 7 và đơn vị hỗn hợp 1:1 |
| C09 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_REVIEW | Hai recovery quan sát, horizon/biên/last admission riêng |
| C10 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_REVIEW | Gánh nặng q0/max134/88, tiêu chí phục vụ chưa có, C/q/n |
| C11 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_REVIEW | Chỉ conditional/synthetic; không kết luận global/thống kê/khai thác/nhân quả |
| C12 | Chờ review phát hành cấp2 và quyết định riêng | PENDING_RESEARCHER_REVIEW | Kết luận/phạm vi/nhãn/phiên bản/điều kiện được cho phép |

Các ô cần người nghiên cứu quyết định, chữ ký/ngày chính thức và ý kiến GVHD
được để trống trong phiếu. C02/04/07/08 REVISE là thiếu lý do/định nghĩa/cách
trình bày, không chỉ định sửa benchmark. Nếu người nghiên cứu yêu cầu thay
dữ liệu/cohort/cost/fairness/search space, lập task/phiên bản riêng và giữ
benchmark này bất biến. Không suy từ đề xuất Codex hay test PASS thành
APPROVED hoặc FINAL_RESEARCH_CONCLUSIONS.

**Hồ sơ đi cùng:** [ma trận tám trường](C01_C11_DECISION_MATRIX.md),
[giả định/giới hạn đầy đủ](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md),
[phiếu quyết định](RESEARCHER_SIGNOFF_SHEET.md),
[yêu cầu gốc của nhiệm vụ](verification/REQUEST_USER_PROVIDED.txt),
[manifest trước nghiệm thu](verification/PRE_ACCEPTANCE_MANIFEST.json).
