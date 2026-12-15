# Cấp1 — trạng thái sau xác nhận nghiệm thu gộp

**EXPLORATORY_NOT_FINAL. Trạng thái: PARTIALLY_ACCEPTED_WITH_CONDITIONS_PENDING_FOUR_DECISIONS.**

Căn cứ [quyết định thực tế](RESEARCHER_DECISION_RECORD_V1.md), không suy từ
tests hoặc đề xuất của Codex. Một mục xác nhận nguyên tắc,sáu mục đã chấp
nhận có điều kiện,bốn mục vẫn cần quyết định. Chưa nghiệm thu toàn bộ cấp1.
Không tạo chữ ký/ngày ký hoặc cho rằng GVHD đã chấp thuận.

| Mục | Trạng thái hiện hành | Nội dung còn phải giữ/giải quyết |
| --- | --- | --- |
| C01 | CONFIRMED_IN_PRINCIPLE | Phạm vi sector tổng hợp tham chiếu TSN,không khai thác thực. |
| C02 | RATIONALE_SUBMITTED_PENDING_RESEARCHER_DECISION | Đã có giải trình nguồn thiết kế5nhóm/23/12,E1/E2/midpoint;người nghiên cứu còn quyết định phạm vi benchmark hẹp. |
| C03 | ACCEPTED_WITH_CONDITIONS | Roster128/16,nhóm/kỳ/ID và nhạy;giữ mọi điều kiện C03 cũ. |
| C04 | RATIONALE_SUBMITTED_PENDING_RESEARCHER_DECISION | Đã có bảng truy vết coefficients/mapping/passenger/units và nhạy;chưa nghiệm thu ý nghĩa chi phí. |
| C05 | ACCEPTED_WITH_CONDITIONS | Fixed113/112proxy,Cost_ctl/Cost_all,censor;không dynamicF_ctl equivalence. |
| C06 | ACCEPTED_WITH_CONDITIONS | DP/v(0)/tie/T2/restricted,no global optimum;giữ điều kiện cũ. |
| C07 | RATIONALE_SUBMITTED_PENDING_RESEARCHER_DECISION | Đã giải trình hai primarycomparators,Need*TSN,Hamilton/tie/information;chờ quyết định lựa chọn khoa học. |
| C08 | RATIONALE_SUBMITTED_PENDING_RESEARCHER_DECISION | Đã giải trình Eq12/Table7,convention/scaling và beta;chưa duyệt convention/weights cuối. |
| C09 | ACCEPTED_WITH_CONDITIONS | Hai recovery/endboundary/reference/horizon,last admission riêng;giữ điều kiện cũ. |
| C10 | ACCEPTED_WITH_CONDITIONS | Giữ công bố q0/max134/88,burden,C/q/n;không suy chấp thuận fairness nghiệp vụ. |
| C11 | ACCEPTED_WITH_CONDITIONS | Chỉ conditional/syntheticfindings,giữ mọi giới hạn khái quát. |

## 1. Bốn giải trình đã hoàn thiện đến mức nào?

[Addendum](C02_C04_C07_C08_RATIONALE_ADDENDUM.md) cung cấp lý do đề xuất,
nguồn và câu chữ có thể chấp nhận cho từng mục, dùng dữ liệu/kết quả đã có.
Nó phân biệt điều được ghi trong lịch sử thiết kế với lập luận Codex đề
xuất bổ sung. Không bịa một căn cứ quan trắc hoặc ý định tác giả còn thiếu.

- C02: giải thích tính phù hợp của hai stress fixtures cho nghiên cứu cơ
  chế hẹp và giới hạn không đại diện/statisticalrobustness.
- C04: tách coefficients Huang với mapping/mix/passenger TSN; dùng sáu
  economic cases đã có, không gọi là tiền tiết kiệm thực.
- C07: tách cap-ratio và new-demand-share,phương án printedliteral,
  Hamilton/tie và thông tin từng phương pháp;không tự giải quyết comparator fairness.
- C08: tách Eq12 in,đại số93vs0,unknownauthorintent và convention TSN;
  tách unitweights với calibration;dùng beta sensitivity đã đóng băng.

Hoàn thiện giải trình là trạng thái tài liệu. Phê duyệt C02/C04/C07/C08
vẫn là quyết định của người nghiên cứu sau khi đọc, không tự chuyển thành
APPROVED. Nếu yêu cầu bằng chứng thực nghiệm hoặc một biến thể khác, phải
được đặc tả riêng; không thay benchmark hiện tại trong lượt hồ sơ này.

## 2. Quan hệ với cấp2 và bằng chứng kỹ thuật

C12 đã cho phép **trao đổi GVHD bằng DRAFT thăm dò**, nên bản
[LEVEL2_SUPERVISOR_DRAFT_RELEASE.md](LEVEL2_SUPERVISOR_DRAFT_RELEASE.md)
có thể sử dụng đúng mục đích đó ngay. Quyền công bố kết luận chính thức
vẫn chưa được cấp;không yêu cầu xác nhận lại các quyết định đã truyền đạt.

Không chạy thêm thí nghiệm hoặc tối ưu. Kết quả233testsPASS là bằng chứng
lượt nghiệm thu trước, không phải kết quả chạy tests mới trong lượt tài
liệu này. [Kiểm tra nguồn/SHA256 mới](verification/decision_update_v1/FINAL_DECISION_UPDATE_VERIFICATION.json)
ghi bảo toàn332tệp cũ và sự nhất quán của năm tài liệu mới. DRAFT,phiếu,
ma trận và các manifest lịch sử giữ nguyên.
