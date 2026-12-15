# Bản ghi quyết định nghiên cứu TSN_SIM v1

**EXPLORATORY_NOT_FINAL — ghi nhận xác nhận được người nghiên cứu truyền đạt trong yêu cầu.**

Đây là bản ghi mới, không phải biên bản có chữ ký hoặc xác nhận GVHD.
Không tạo chữ ký, ngày ký hay phê duyệt bổ sung. Nguồn trực tiếp là
[yêu cầu của người nghiên cứu](verification/decision_update_v1/USER_DECISION_REQUEST.txt);
[provenance và SHA256 nguồn](verification/decision_update_v1/REQUEST_PROVENANCE.json)
giữ các trường chữ ký/ngày ký chính thức/GVHD bằng null.

## 1. Phạm vi xác nhận được ghi nhận

| Mục | Quyết định thực tế từ yêu cầu mới | Phạm vi và điều kiện giữ nguyên |
| --- | --- | --- |
| C01 | **RESEARCHER_CONFIRMED_IN_PRINCIPLE** | Nghiên cứu,mô phỏng,đánh giá E-MIT trên mô hình phân khu tổng hợp tham chiếu TSN ARR;không tái hiện chính xác khai thác thực tế. |
| C03 | **RESEARCHER_ACCEPTED_WITH_CONDITIONS** | Roster kinh tế giả định128A320/16ATR72,phân bổ nhóm/kỳ/ID,V2 hiện hành và toàn bộ điều kiện C03 của ma trận cũ. |
| C05 | **RESEARCHER_ACCEPTED_WITH_CONDITIONS** | Fixed113/112 là proxy TSN,Cost_ctl/J và Cost_all144 tách rõ,schedule144trước lọc,censor/null và điều kiện C05. |
| C06 | **RESEARCHER_ACCEPTED_WITH_CONDITIONS** | DPcompletion,v(0) thật,lexmộtđạidiện,T2,candidate/fixedA restrictedsearch,no-feasible và điều kiện C06. |
| C09 | **RESEARCHER_ACCEPTED_WITH_CONDITIONS** | Hai recovery cuối kỳ,mốc240,horizon720,last admission riêng;không đồng nhất Eq4/CTOT;điều kiện C09. |
| C10 | **RESEARCHER_ACCEPTED_WITH_CONDITIONS** | Công bố quota0=120phút,max134/88,gánh nặng nhóm,C/q/n;không suy thành fairness/operational acceptability;điều kiện C10. |
| C11 | **RESEARCHER_ACCEPTED_WITH_CONDITIONS** | Chỉ kết luận có điều kiện trong benchmark tổng hợp,không globalEq6/statistical/operational/causalclaim;điều kiện C11. |
| C02 | **RATIONALE_REQUIRED_PENDING_RESEARCHER_DECISION** | Hoàn thiện giải trình scenario/nhóm/capacity/timing trước quyết định cuối. Viết xong không tự nghiệm thu. |
| C04 | **RATIONALE_REQUIRED_PENDING_RESEARCHER_DECISION** | Hoàn thiện căn cứ cost/mapping/passenger/units và độ nhạy;chưa nghiệm thu cuối. |
| C07 | **RATIONALE_REQUIRED_PENDING_RESEARCHER_DECISION** | Hoàn thiện rationale đối chứng/Need*TSN/information/rounding;chưa nghiệm thu cuối. |
| C08 | **RATIONALE_REQUIRED_PENDING_RESEARCHER_DECISION** | Hoàn thiện giải trình L/bất nhất nguồn/weights/scaling;chưa nghiệm thu cuối. |
| C12 | **AUTHORIZED_FOR_SUPERVISOR_DRAFT_DISCUSSION_ONLY** | Cho phép chuẩn bị và dùng báo cáo thăm dò DRAFT trao đổi với GVHD. **Chưa cho phép phát hành kết luận nghiên cứu chính thức.** |

## 2. Điều kiện được dẫn nhập, không tự nới rộng

Với sáu mục conditional acceptance, dẫn nhập **toàn bộ** nội dung,giới hạn,
rủi ro và điều kiện công bố tại các mục tương ứng trong
[C01_C11_DECISION_MATRIX.md](C01_C11_DECISION_MATRIX.md), đặc biệt chiều7;
bảng trên chỉ tóm tắt, không thay hoặc rút bớt điều kiện. Bản ma trận được
người nghiên cứu viện dẫn giữ nguyên bytes; SHA256 được ghi tại
[manifest trước lượt này](verification/decision_update_v1/PRE_DECISION_UPDATE_MANIFEST.json),
key `docs/acceptance_v1/C01_C11_DECISION_MATRIX.md`.

Chấp nhận C03 không tự duyệt C04 về ý nghĩa kinh tế; chấp nhận C05 không
chứng minh fixed cohort bằng dynamic F_ctl; chấp nhận C06/C11 không chứng
minh tối ưu toàn cục; chấp nhận C09 không xác lập Eq4/CTOT tương đương.
Chấp nhận có điều kiện C10 cho phép giữ và giải thích đánh đổi nghiên cứu
đã khai báo, không cấp chứng nhận công bằng hay mức chậm chấp nhận khai thác.
Không đặt thêm ngưỡng hoặc sửa thuật toán trong quá trình ghi nhận.

## 3. Quyền trao đổi GVHD và giới hạn phát hành

Người nghiên cứu đã cho phép dùng bản
[LEVEL2_SUPERVISOR_DRAFT_RELEASE.md](LEVEL2_SUPERVISOR_DRAFT_RELEASE.md)
để trao đổi GVHD ở trạng thái DRAFT/EXPLORATORY_NOT_FINAL. Không phải đợi
phê duyệt lại sáu mục trên hoặc C12DRAFT để bắt đầu trao đổi. Bốn giải trình
và phản hồi GVHD có thể được xem xét trong quá trình trao đổi đó.

Quyền này không đồng nghĩa GVHD đã chấp thuận, không tự duyệt bốn mục đang
chờ, không chuyển C12 thành FINAL, không cho phép bỏ các giới hạn hoặc đổi
nhãn kết quả thành kết luận nghiên cứu chính thức. Ngày lập hồ sơ/provenance
nếu có là metadata, không phải ngày ký do Codex tạo.

## 4. Quan hệ với hồ sơ lịch sử

[Tổng kết cũ](FINAL_ACCEPTANCE_SUMMARY_V1.md),[phiếu cũ](RESEARCHER_SIGNOFF_SHEET.md)
và các manifest cũ được giữ nguyên, phản ánh trạng thái trước quyết định
mới. Các dòng PENDING của C03/C05/C06/C09/C10/C11 và C12 trong chúng không
bị sửa ngược lịch sử. Bản ghi này là lớp quyết định hiện hành trong phạm vi
yêu cầu mới; không coi đó là xác nhận bổ sung cho C02/C04/C07/C08.

Đề xuất giải trình tại
[C02_C04_C07_C08_RATIONALE_ADDENDUM.md](C02_C04_C07_C08_RATIONALE_ADDENDUM.md)
và [trạng thái cấp1 cập nhật](LEVEL1_ACCEPTANCE_UPDATED.md) phải được đọc
cùng bản ghi này. [REMAINING_SIGNOFF_ACTIONS.md](REMAINING_SIGNOFF_ACTIONS.md)
chỉ giữ những quyết định thực sự còn mở.
