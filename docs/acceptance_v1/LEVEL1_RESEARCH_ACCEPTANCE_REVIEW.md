# Rà soát nghiệm thu nghiên cứu cấp1

**27/10/2026 — EXPLORATORY_NOT_FINAL.**

Trạng thái rà soát: `LEVEL1_REVIEW_COMPLETE_PENDING_RESEARCHER_DECISIONS`.
Đây là kết quả đánh giá và đề xuất của Codex; không phải nghiệm thu khoa học
do người nghiên cứu/GVHD ký. C01 đã được xác nhận **về nguyên tắc** trong
[yêu cầu mới](verification/REQUEST_USER_PROVIDED.txt). C02–C11 vẫn PENDING;
C12 thuộc cấp2 và cũng chưa được duyệt.

## 1. Phạm vi, thứ tự bằng chứng và cách đánh giá

Đã đọc DRAFT gốc, bản thảo GVHD, mục lục báo cáo, scientific review,
acceptance pending, audit E1–E2, E2 report, discrepancies và đủ14trang PDF
Huang. Đối chiếu JSON hiện hành, CSV, mã nguồn và tests theo từng quyết định.
Ba nhánh rà soát độc lập gồm nguồn input/chi phí/cohort, phương pháp/search,
và toàn bộ B01–B10/F01–F09. Không sửa bất kỳ nguồn nào để giải quyết một
khác biệt hoặc làm kết quả thuận lợi hơn.

Thứ tự sử dụng bằng chứng:

1. Yêu cầu hiện tại xác nhận C01 nguyên tắc và xác định C02–C12 chưa được
   người nghiên cứu phê duyệt riêng. Không tạo tên, chữ ký, ngày phê duyệt
   chính thức hoặc ghi GVHD đã chấp thuận.
2. E1 dùng balanced **V2**; E2 dùng frozen contract/input riêng. Cấu hình
   chi phí V1 chỉ giữ lịch sử; không thay số của báo cáo hiện hành.
3. JSON/CSV đóng băng là nguồn số; PDF là nguồn công thức. Trường USER_APPROVED
   trong JSON/provenance cũ được giữ như lịch sử cho phép dùng fixture,
   không chuyển thành nghiệm thu khoa học C02–C12.
4. Tests/oracle/tracer/hash xác nhận hành vi triển khai và phạm vi đã kiểm;
   không xác nhận tính đại diện, ý nghĩa kinh tế, fairness hoặc an toàn thực tế.

Các trường đủ8mục cho mỗi C01–C11 nằm tại
[ma trận quyết định](C01_C11_DECISION_MATRIX.md). Đề xuất hợp đồng mới ở
[RESEARCH_CONTRACT_V1_ACCEPTANCE_PROPOSAL.md](RESEARCH_CONTRACT_V1_ACCEPTANCE_PROPOSAL.md)
không thay thế hoặc ghi đè [DRAFT ban đầu](../../RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md).

## 2. Kết luận theo mục

Đây là **đề xuất của Codex**, không phải lựa chọn đã được người nghiên cứu ký.
REVISE dưới đây chỉ yêu cầu làm rõ căn cứ/phạm vi câu chữ và quyết định
nghiên cứu; không yêu cầu sửa dữ liệu hoặc thuật toán trong nhiệm vụ này.

| Mục | Đề xuất rà soát | Trạng thái thật | Điểm quyết định chính |
| --- | --- | --- | --- |
| C01 | ACCEPT_WITH_CONDITIONS | RESEARCHER_CONFIRMED_IN_PRINCIPLE, chưa có ký duyệt chính thức | Chỉ nghiên cứu sector tổng hợp tham chiếu TSN ARR; không tái hiện TSN thực. |
| C02 | REVISE | PENDING_RESEARCHER_DECISION | Ghi rõ nguồn giả định23/12,năm nhóm,nhu cầu/timing và độ nhạy grid; lý do dùng benchmark này. |
| C03 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_DECISION |128/16 và từng ID là roster kinh tế giả định; báo cả nhạy rotation. |
| C04 | REVISE | PENDING_RESEARCHER_DECISION | Căn cứ mapping M/L,150/30 và đơn vị; chọn diễn giải hypothetical weighted-delay nếu không có hiệu chuẩn thực. |
| C05 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_DECISION | Fixed113/112 là proxy so sánh cố định TSN; không gán dynamic F_ctl. |
| C06 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_DECISION | v(0) thật,DP/tie/search và giới hạn một selected aggregate vector. |
| C07 | REVISE | PENDING_RESEARCHER_DECISION | Giải trình đối chứng chính,Need*TSN,rounding/tie,new-demand và khác biệt thông tin. |
| C08 | REVISE | PENDING_RESEARCHER_DECISION | Công khai bất nhất Eq12/Table7; chọn rõ endpoint L và giới hạn alpha=beta1. |
| C09 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_DECISION | Báo song song hai recovery cuối kỳ; không đồng nhất Eq4/CTOT. |
| C10 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_DECISION | Công khai quota0/max134/88; người nghiên cứu quyết định việc chấp nhận đánh đổi, chưa đủ căn cứ công bằng. |
| C11 | ACCEPT_WITH_CONDITIONS | PENDING_RESEARCHER_DECISION | Chỉ mô tả hai fixture và optimum có điều kiện; loại global/ưu thế thực tế. |

Tổng hợp đề xuất:7mục ACCEPT_WITH_CONDITIONS,4mục REVISE; không có mục nào
được tự ghi APPROVED. Đề xuất conditional acceptance của một mô hình tổng
hợp không chấp nhận suy luận đại diện khai thác thực tế từ nó.

## 3. Những căn cứ đã có và những căn cứ chưa có

**Nguồn năm nhóm.** Local catalog
[star_library_18.csv](../../references/star_library_18.csv) và
[representative_STAR_five_unapproved.csv](../../references/representative_STAR_five_unapproved.csv)
cho biết cách tham chiếu tuyến/đoạn đại diện. Tuy nhiên các cột coavailability
ghi NOT_VERIFIED/UNVERIFIED và lựa chọn đại diện PROPOSED_NOT_APPROVED.
[groups.csv](../../data/groups.csv) xác định năm abstract groups/gates.
Đó là lineage của cấu hình nghiên cứu, chưa phải xác nhận một topology ATS
có thể sử dụng đồng thời. Không đi ra ngoài TSN_SIM để tìm hoặc sửa nguồn.

**Năng lực.** [provenance P02–P07](../../config/provenance.csv) ghi các số
synthetic được dùng trong fixture.23=5+5+5+4+4 là nhất quán nội bộ;
12 là mức suy giảm đã khai báo, không phải số đo năng lực thực được suy ra
từ AIP hoặc Huang. Paper p9 dùng bốn corridor với normal48, reduced24/28;
không cung cấp năm nhóm/23/12 của TSN. C01 cho phép mô hình tổng hợp nhưng
không thay cho lý do lựa chọn chính bộ số đó.

**Timing và type-ID.** Midpoint/stagger và offset cố định có thể làm slot
đến trước request2phút và hết hạn. Bảo toàn/hash đúng không chứng minh mẫu
đại diện. Tổng128/16 không xác định duy nhất kết quả: E1 Rotate+2 có
TD_all2760 so reference2730 dù tổng và số type từng bucket giữ nguyên.
Không dùng hai fixture như mẫu nhiều ngày hoặc một thí nghiệm chỉ đổi nhu cầu.

**Kinh tế.** Huang Table3/Eqs9–11 hỗ trợ M2916,L208 và ordinary50/giờ,
không cung cấp mapping A320→M/ATR72→L hoặc150/30 hành khách. Chi phí hành
khách khoảng72% Cost_ctl reference làm giả định này có ý nghĩa lớn. Có thể
đề xuất sử dụng như trọng số giả định được công bố, chưa có căn cứ gọi là
thiệt hại thực của hãng bay hoặc đơn vị tiền hiện hành.

**Cohort.** Fixed113/112 đóng băng trước tối ưu từ onset/carry-in all-normal
cùng scenario giúp giữ phạm vi IDs cho so sánh. Tuy nhiên chưa có chứng minh
tương đương F_ctl động theo T_fc/T_rec của paper. Mọi144chuyến phải chiếm
slot trước khi lọc phạm vi cộng chi phí; Cost_all không thay Cost_ctl trong J.

**Search và đối chứng.** Oracle đã xác nhận minimum proxy pha1 và search có
điều kiện ở pha3. Pha1 bỏ L, dùng grid gộp và giữ một đại diện tie E1;
không đủ để khẳng định global Eq6. Need* nhân share với Cw là chuyển thể TSN;
paper in share×K_i. Literal underallocation, tie sensitivity và khác thông
tin offline cần được công bố trước so sánh nghiên cứu chính thức.

## 4. Khác biệt/bất nhất phát hiện và cách xử lý

| ID | Quan sát từ nguồn | Xử lý trong hồ sơ mới |
| --- | --- | --- |
| D01 | Eq5 MIT có floor khác Eq8 slot spacing exact; ví dụ60/8=7 không bằng7.5 | Giữ tách hai đại lượng và equation-first exact; không thay scheduler. |
| D02 | p4 constraint(1) in dấu strict> nhưng p5 nói at-or-later; Eq7 in<K nhưng Alg1 guard cho đạtK | Ghi rõ TSN dùng>=và<=, không gọi là bản chép nguyên văn mọi dấu. Constraint(1) không phải Eq1 về T_fc. |
| D03 | Alg1 thiếu numeric initialization/v(0); Alg2 có lỗi index và khác weak compositions khi T>2 | Khai báo completion và proof choT2; không mở rộng T hoặc sửa source. |
| D04 | Eq6 có weights nhưng Eq14 viết Cost+L | Ca chính alpha=beta1; sensitivity đặt weights rõ và so đúng signature; không chuẩn hóa ngầm. |
| D05, mới | Eq12 upper-limitT_imb với q tiếp theo phục hồi khác Table7 special-case DP Load0 | Nêu như bất nhất endpoint trong paper; C08 REVISE cách giải trình. Giữ convention TSN IMBALANCE_PLUS_FIRST_RECOVERY. |
| D06 | Một câu trong bản thảo GVHD gốc§6 gán verification riêng của reporting cho B09 | B09 chỉ historical SCIENTIFIC_REVIEW223/185/14/8. Reporting có manifest233/243/12/18 riêng; cấp nghiệm thu bảo vệ305. Sửa lời giải thích trong candidate mới, giữ nguyên bản gốc. |
| D07 | Prose gốc mô tả F01 thiếu Cost_all/F09 thiếu J, dù hình thực tế đủ | Candidate mới nêu đủ đại lượng; không cần dựng lại hình. |
| D08 | Các hồ sơ cũ ghi C01 PENDING và JSONV2 ghi USER_APPROVED | Giữ lịch sử theo phiên bản; sổ mới ghi đúng C01 nguyên tắc theo yêu cầu mới và C02–C12 pending. |

Chi tiết D05: Table6 p12 cho special-case DP quota lặp(8,8,12,3), normal
(16,12,15,5), cùng reduced31. Nếu thế q ở kỳ tiếp theo bằng normal theo
constraint phục hồi p4, Eq12 recovery-inclusive cho
`(16−8)^2+(12−8)^2+(15−12)^2+(5−3)^2=93`, trong khi Table7 p13 dòng31
ghi Load0, và prose giải thích do quota các kỳ suy giảm giống nhau.
Đây là **đối chiếu đại số trên số in của paper**, không phải kết quả mô
phỏng TSN mới. Nó không xác định chắc ý định tác giả hoặc cho phép tự đổi
Eq12. Special-case DP Section5 chưa được triển khai trong TSN_SIM.

## 5. Điều kiện trước phát hành và trạng thái bàn giao cấp1

Người nghiên cứu cần giải quyết các mục REVISE bằng việc chấp nhận rõ một
benchmark giả định có giới hạn, bổ sung lý do lựa chọn có căn cứ, hoặc yêu
cầu nghiên cứu riêng. Không tự xem thiếu căn cứ thực nghiệm là đã được bù
bằng số test. Nếu cần thay input/search/fairness, nhiệm vụ này chỉ ghi vấn
đề; không thực hiện thay đổi đó.

Điều kiện chung: giữ nhãn thăm dò; nêu nguồn/phiên bản/đơn vị; không che
G4/G5 quota0/max134/88,slot trống,hai recovery,ảnh hưởng rounding/type-ID;
không so J chéo giá/beta/scenario; không dùng global/công bằng thực tế/khai
thác TSN như kết luận. Các câu đủ căn cứ sẽ được phân loại riêng ở cấp2.

Phiếu quyết định vẫn để trống tại
[RESEARCHER_SIGNOFF_SHEET.md](RESEARCHER_SIGNOFF_SHEET.md).
Bộ kiểm thử đầu phiên233/233PASS, validator E1 đạt25/25 và E2 frozen PASS;
[manifest trước phiên](verification/PRE_ACCEPTANCE_MANIFEST.json) bảo vệ305tệp.
Kiểm tra cuối phiên ở [FINAL_TECHNICAL_VERIFICATION.json](verification/FINAL_TECHNICAL_VERIFICATION.json).
Các bằng chứng kỹ thuật không thay đổi trạng thái phê duyệt nghiên cứu.
