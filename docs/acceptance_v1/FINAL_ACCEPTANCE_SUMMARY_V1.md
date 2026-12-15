# Tổng kết hồ sơ nghiệm thu nghiên cứu TSN_SIM hai cấp — v1

**27/10/2026 — READY_FOR_RESEARCHER_SIGNOFF / EXPLORATORY_NOT_FINAL.**

Đây là trạng thái **sẵn sàng trình quyết định của hồ sơ**, không phải nghiệm
thu mô hình/kết luận nghiên cứu. C01 đã được người nghiên cứu xác nhận
nguyên tắc phạm vi; C02–C12 chưa có phê duyệt riêng. Không tạo chữ ký,
ngày phê duyệt chính thức hoặc xác nhận GVHD.

## 1. Kết quả kiểm tra cấp1

Đã đọc và đối chiếu hồ sơ bắt buộc,14trang Huang, V2/E2 contracts, CSV/JSON,
code/tests và toàn bộ B01–B10/F01–F09. Đủ11mục×8chiều đánh giá; qua gate
review độc lập trước chuyển cấp2. Đề xuất Codex gồm7mục
ACCEPT_WITH_CONDITIONS và4mục REVISE(C02/C04/C07/C08), đều tách khỏi phê
duyệt thực tế. Những REVISE chỉ giải trình căn cứ/phạm vi/diễn giải, không
thay bất kỳ input,cohort,chi phí,scheduler,algorithm hoặc baseline.

Các vấn đề chính: năm nhóm/23→12 là thiết kế tổng hợp; timing nhạy grid;
roster128/16 không đủ nếu thiếu vị trí từng ID;150/30 và mapping kinh tế
chưa có căn cứ thực nghiệm; fixed113/112 không dynamic F_ctl; baseline/
rounding/information cần rationale; L endpoint có bất nhất nguồn.

## 2. Trạng thái C01–C12

| Mục | Đề xuất Codex | Trạng thái thực tế và quyết định còn mở |
| --- | --- | --- |
| C01 | ACCEPT_WITH_CONDITIONS | **RESEARCHER_CONFIRMED_IN_PRINCIPLE**: sector tổng hợp tham chiếu TSN ARR,không tái hiện khai thác TSN; không formaldate/signature/GVHDapproval. |
| C02 | REVISE | **PENDING**: căn cứ fivegroups/23/12,fixture/timing/horizon và giới hạn đại diện/grid. |
| C03 | ACCEPT_WITH_CONDITIONS | **PENDING**:128/16,group/period/IDroster,V2 và sensitivity kinh tế. |
| C04 | REVISE | **PENDING**: rationale150/30,physicaltype→economicclass,đơn vị và thang cost. |
| C05 | ACCEPT_WITH_CONDITIONS | **PENDING**: fixed113/112 proxy so sánh,Cost_ctl/J vsCost_all144,censor. |
| C06 | ACCEPT_WITH_CONDITIONS | **PENDING**: DPcompletion/v(0),tielexmộtđạidiện,candidateT2,fixedA/restrictedsearch. |
| C07 | REVISE | **PENDING**: đối chứng chính,Need*TSN,literaldiagnostic,Hamilton/tie,new-demand/thôngtin. |
| C08 | REVISE | **PENDING**: convention L/phục hồi,bất nhất Eq12/Table7,alpha=beta1 và mixedunits. |
| C09 | ACCEPT_WITH_CONDITIONS | **PENDING**: hai recovery observed/finitehorizon,biên60phút,mốc240,lastadmissionriêng. |
| C10 | ACCEPT_WITH_CONDITIONS | **PENDING**: đánh đổiquota0/max134/88 chưa có approvedservice/fairnesscriterion. |
| C11 | ACCEPT_WITH_CONDITIONS | **PENDING**: chỉ conditionaloptimum và syntheticdescriptivefindings,không global/operational/statisticalclaim. |
| C12 | Hồ sơ READY_FOR_RESEARCHER_SIGNOFF | **PENDING**: người nghiên cứu quyết định câu chữ,scope,nhãn,phiênbản và điều kiện phát hành. |

Historical USER_APPROVED trong V2/R1–R6 được giữ nguyên như lịch sử fixture;
không được dùng để tự điền PENDING ở bảng này thành APPROVED. Phiếu chữ ký
và ngày chính thức vẫn để trống.

## 3. Kết quả kiểm tra cấp2

[Review phát hành](LEVEL2_REPORT_RELEASE_REVIEW.md) đối chiếu số liệu,
đơn vị/phạm vi/công thức,nhạy beta/cost và các điều kiện cấp1 chưa ký.
[Ma trận kết luận](CLAIMS_AND_EVIDENCE_MATRIX.md) phân loại28mệnh đề thành
đúng4nhóm yêu cầu. Candidate tiếng Việt có18câu hỏi, gồm2câu bổ sung:
nguyên nhân suy giảm ngoài thời tiết và8bước dùng mô hình trong nghiên cứu
giả định, được tách khỏi quy trình điều hành khai thác thực tế.

Các lỗi lời giải thích được xử lý **chỉ trong bản mới**: B09 là lịch sử
scientific,không phải kiểm chứng reporting;F01 cóCost_ctl/Cost_all/TD_all;
F09 cóCost_ctl/L/J;C01nguyên tắc cập nhật theo yêu cầu mới. Không phát hiện
mismatch số liệu bảng hoặc plottedvalues. Nguồn cũ không bị âm thầm sửa.

## 4. Các kết luận có đủ bằng chứng trong phạm vi đã định nghĩa

- Cost/TD/AF/L/J và lịch quota/admission/backlog khớp input/scope hiện hành.
  Tại reference beta1,E-MIT có Cost_ctl thấp hơn hai heuristic,nhưng L/max
  delay cao hơn. Đây là đánh đổi trong fixture,không ưu thế tổng quát.
- E1Rate=Need* cùng plan/schedule; E2 khác. E2G4/G5E-MITquota0=120phút,
  max134/88. Mọi144chuyến hoàn tất nhưng chưa đánh giá fairnessacceptability.
- E2degraded E-MIT dùng24/24quota,Rate21/24,Need*23/24. Bốn slot trống
  không có chuyến ready theo chính sách hiện hành; không có chứng cứ
  scheduler bỏ chuyến ready ở các slot đó.
- Minimum proxy pha1 và minimumJ có điều kiện theo selected totals được
  xác nhận trong miền đã công bố. Hai recovery,beta/cost-IDnhạy và các
  chuyển thể có nguồn/truy vết; chỉ dùng cùng giới hạnK01–K16.

**Phát hiện khoa học mới cần nêu trước GVHD:** Eq12 upperT_imb có thể được
đọc gồm first recovery, nhưng Table7 special-caseDPLoad0 và prose do quota
không đổi phản ánh convention khác hoặc endpoint chưa được nói rõ. Từ số
Table6,p12,q=(8,8,12,3),normalK=(16,12,15,5),đối chiếu đại số có phục hồi
cho93,khác0 ở Table7 dòng31,p13. Đây là phép kiểm nguồn,không TSNsimulation
mới; chủ ý tác giả chưa xác định. Giữ nguyên convention TSN,đưa vàoC08,
không tự sửa công thức hoặc làm kết quả khớp bảng paper.

## 5. Những kết luận chưa được phép công bố

Không globalEq6/Paretofrontier,không E-MIT luôn tốt hơn/công bằng hơn hoặc
ổn định hơn trong thực tế;không CTOT,phân cách an toàn hoặc triển khai TSN;
không actualcurrency saving/statistical significance/causal effect riêng
của demand skew hoặc nguyên nhân phi thời tiết. Không coi Need*nguyên văn
Huang,literalcapacity-matched,Jchéo scenario/giá/beta là cùng thang điểm,
hay233tests là phê duyệt C02–C12. K17–K20 thiếu căn cứ;K21–K28 không được
dùng như kết luận nghiên cứu của bộ hiện tại.

## 6. Kiểm thử và bảo toàn

| Kiểm tra hiện tại | Kết quả và nguồn |
| --- | --- |
| Bộ tests trước/sau | **233/233PASS cả hai lần**, không thêm/sửa tests; [initial](verification/initial_tests.log),[final](verification/final_tests.log). |
| ValidatorE1 trước/sau | **25/25PASS**, giữ timingPROVISIONAL; [final](verification/final_E1_validation.log). |
| FrozenE2 trước/sau | **PASS**,144flight/cohort112 và đúng hashes; [final](verification/final_E2_validation.log). |
| Bảng báo cáo |10CSV/533dòng khớp JSON/dictionary/43nguồn/hash/pointers/units/status. |
| Biểu đồ báo cáo |9PNG/9SVG,1218giá trị plotted khớp nguồn;9PNG đã được xem trực quan; không dựng lại hoặc sửa hình. |
| Đối chiếu số học |1356checks +6666raw-input/frozen-schedulechecks,0mismatch; không xếp lịch/tối ưu mới. |
| Bảo toàn |**305/305tệp trước phiên giữ nguyên SHA256**; chỉ ghi mới trongacceptance_v1;DRAFTgốc và source/kết quảkhóa không đổi. |

[Manifest trước](verification/PRE_ACCEPTANCE_MANIFEST.json),
[manifest sau](verification/POST_ACCEPTANCE_MANIFEST.json),
[artifact consistency](verification/ARTIFACT_CONSISTENCY.json),
[kiểm chứng cuối](verification/FINAL_TECHNICAL_VERIFICATION.json).
Tests có thể chạy lại ca đã khai báo trong bộ nhớ; không tạo bài thí nghiệm
mới hoặc chọn kết quả thuận lợi. Không thao tác S06;không sửa E1/E2,
scheduler,E-MIT,đối chứng,cohort,weights haycost.

## 7. Tài liệu đã tạo trong thư mục riêng

| Tệp | Vai trò |
| --- | --- |
| [LEVEL1_RESEARCH_ACCEPTANCE_REVIEW.md](LEVEL1_RESEARCH_ACCEPTANCE_REVIEW.md) | Tổng hợp rà soát cấp1,findings và điều kiện. |
| [C01_C11_DECISION_MATRIX.md](C01_C11_DECISION_MATRIX.md) |11mục×8chiều,đề xuất khác với phê duyệt thật. |
| [RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md](RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md) | Giả định/nguồn/ID/cost/cohort/công thức và giới hạn. |
| [RESEARCHER_SIGNOFF_SHEET.md](RESEARCHER_SIGNOFF_SHEET.md) | Phiếu quyết định riêng cấp1/C12,chữ ký/ngày đểtrống. |
| [RESEARCH_CONTRACT_V1_ACCEPTANCE_PROPOSAL.md](RESEARCH_CONTRACT_V1_ACCEPTANCE_PROPOSAL.md) | Hợp đồng đề xuất mới,lớp bổ sung dẫn nhập9mụcDRAFT bất biến. |
| [LEVEL2_REPORT_RELEASE_REVIEW.md](LEVEL2_REPORT_RELEASE_REVIEW.md) | Kiểm tra điều kiện phát hành C12. |
| [CLAIMS_AND_EVIDENCE_MATRIX.md](CLAIMS_AND_EVIDENCE_MATRIX.md) |28mệnh đề với4nhãn,evidence và conditions. |
| [SUPERVISOR_RELEASE_CANDIDATE.md](SUPERVISOR_RELEASE_CANDIDATE.md) | Bản tiếng Việt trao đổiGVHD,18Q&A,giữ giới hạn/nhãn. |
| FINAL_ACCEPTANCE_SUMMARY_V1.md | Tổng kết và mục lục hồ sơ hiện tại. |

[Kế hoạch công việc](ACCEPTANCE_WORK_PLAN.md) và `verification/` giữ
yêu cầu/provenance,manifest/logs,gate và checker tái tạo kiểm toán artifacts.
Không ghi đè bất kỳ tài liệu đã có trước phiên.

## 8. Quyết định cuối cần người nghiên cứu/GVHD xác nhận

Người nghiên cứu không cần xác nhận lại rằng đã cung cấp C01nguyên tắc;
chỉ ghi formaldecision nếu thực hiện quy trình ký chính thức. C02–C11 cần
quyết định riêng: chấp nhận đúng phạm vi giả định với giới hạn,bổ sung lý do,
hoặc yêu cầu nghiên cứu khác. Đặc biệt giải quyết4mụcREVISE và việc chấp
nhận burden nhóm củaC10. Các vấn đề chưa có bằng chứng không được coi là
đã giải quyết bởi đề xuất của Codex.

Sau đó C12 cần ghi rõ IDKxx/câu chữ được phép,mục đích sử dụng,phạm vi,
phiên bản/hash,điều kiện và nhãn trạng thái. Ý kiến GVHD nếu có phải ghi
đúng văn bản thực tế;chưa có chấp thuận được suy đoán. Không đổi
EXPLORATORY_NOT_FINAL hoặc tuyên bố FINAL_RESEARCH_CONCLUSIONS trong hồ sơ
này. Nếu người nghiên cứu yêu cầu sửa mô hình/dữ liệu,đó là tác vụ riêng,
benchmark và bằng chứng hiện tại tiếp tục được bảo toàn.
