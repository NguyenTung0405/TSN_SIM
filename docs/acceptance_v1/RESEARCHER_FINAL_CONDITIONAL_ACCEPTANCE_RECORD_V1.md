# Ghi nhận chốt nghiệm thu có điều kiện TSN_SIM v1

**EXPLORATORY_NOT_FINAL. Nguồn quyết định: yêu cầu trực tiếp của người nghiên cứu trong phiên hiện tại.**

Đây là bản ghi mới,giữ nguyên các hồ sơ trước để truy vết. Không tạo chữ ký,
ngày ký hoặc xác nhận GVHD. Việc đặt tên “chốt” chỉ áp dụng phạm vi các
chấp nhận có điều kiện dưới đây,không phê duyệt kết luận nghiên cứu chính thức.

## 1. Quyết định hiện hành

| Mục | Xác nhận của người nghiên cứu | Bằng chứng và điều kiện được dẫn nhập |
| --- | --- | --- |
| C01 | RESEARCHER_CONFIRMED_IN_PRINCIPLE | Giữ phạm vi nghiên cứu sector tổng hợp tham chiếu TSN ARR;không tái hiện khai thác thực tế;[C01 ma trận](C01_C11_DECISION_MATRIX.md#c01--mục-tiêu-và-phạm-vi). |
| C02 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Theo đúng[C02 addendum](C02_C04_C07_C08_RATIONALE_ADDENDUM.md#c02--cơ-sở-kịch-bản-và-dữ-liệu):synthetic mechanismbenchmarks,timing/grid và giới hạn đại diện/thống kê. |
| C03 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Giữ toàn bộ[C03 ma trận](C01_C11_DECISION_MATRIX.md#c03--cơ-cấu-aircraft-và-vị-trí-proxy-theo-id):roster128/16,group/period/ID,V2 và sensitivity. |
| C04 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Theo đúng[C04 addendum](C02_C04_C07_C08_RATIONALE_ADDENDUM.md#c04--cơ-cấu-kinh-tếtham-số-và-ý-nghĩa-cost):coefficients/mapping/passengers là economic proxies,paper_cost_units và độ nhạy;không tiền tiết kiệm thực. |
| C05 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Giữ toàn bộ[C05 ma trận](C01_C11_DECISION_MATRIX.md#c05--cohort-cố-định-và-hai-scope-chi-phí):fixed113/112proxy,schedule144trước lọc,dualCost,censor;không dynamicF_ctl equivalence. |
| C06 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Giữ toàn bộ[C06 ma trận](C01_C11_DECISION_MATRIX.md#c06--dp-v0-tie-và-miền-ba-pha):DP/v(0)/tie/T2,fixedaggregate/restrictedsearch,no-feasible;không globalEq6. |
| C07 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Theo đúng[C07 addendum](C02_C04_C07_C08_RATIONALE_ADDENDUM.md#c07--hai-phương-pháp-đối-chứng-và-phép-số-nguyên-hóa):Rateintegerized/Need*TSN,Hamilton/tie,thôngtin,E1trùng;literal diagnostic. |
| C08 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Theo đúng[C08 addendum](C02_C04_C07_C08_RATIONALE_ADDENDUM.md#c08--ltrọng-số-và-bất-nhất-nguồn):Lrecovery-inclusive,Eq12/Table7ambiguity,unknownauthorintent,alpha=beta1,mixedunits,sensitivity. |
| C09 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Giữ toàn bộ[C09 ma trận](C01_C11_DECISION_MATRIX.md#c09--hai-định-nghĩa-hồi-phục):hai schedulerrecoveries,biên/horizon/reference,lastadmission riêng;không Eq4/CTOT. |
| C10 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Giữ toàn bộ[C10 ma trận](C01_C11_DECISION_MATRIX.md#c10--phục-vụ-nhóm-quota0-và-sử-dụng-năng-lực):công bốquota0/max134/88,burden,C/q/n;không công bằng hoặc operationalacceptability. |
| C11 | RESEARCHER_ACCEPTED_WITH_CONDITIONS | Giữ toàn bộ[C11 ma trận](C01_C11_DECISION_MATRIX.md#c11--tối-ưu-toàn-cục-và-khả-năng-khái-quát):chỉ conditional/synthetic findings,không global/statistical/operational/causalclaim. |
| C12 | AUTHORIZED_FOR_SUPERVISOR_DRAFT_DISCUSSION_ONLY | Chỉ dùng kết quả DRAFT trao đổiGVHD;**chưa được phát hành kết luận nghiên cứu chính thức**. Không tự chuyển FINAL. |

Các liên kết dẫn nhập toàn bộ điều kiện,nội dung và giới hạn tương ứng;
bảng chỉ tóm tắt,không thu hẹp điều kiện. Bản ma trận và addendum được giữ
nguyên bytes,trong [manifest benchmark](../benchmark_v1/BENCHMARK_MANIFEST.json).
Chấp nhận điều kiện không tạo chứng cứ thực nghiệm mới hoặc giải quyết
ý định tác giả còn chưa rõ,không phê duyệt vận hành ATC/fairness thực tế.

## 2. Nguồn truyền đạt và lịch sử

Người nghiên cứu đã trực tiếp xác nhận trong yêu cầu hiện tại:C01giữnguyên;
C02/C04/C07/C08được chấp nhận có điều kiện theo addendum;sáu chấp nhận cũ
được giữ;C12chỉDRAFT. [Bản chép yêu cầu](../benchmark_v1/verification/USER_REQUEST_CURRENT.txt)
và [provenance quyết định](../benchmark_v1/verification/DECISION_PROVENANCE.json)
ghi nhận nguồn này,không suy từ tests hoặc đề xuất Codex.

[Bản ghi trước](RESEARCHER_DECISION_RECORD_V1.md),[cấp1trước](LEVEL1_ACCEPTANCE_UPDATED.md)
và [remainingactions trước](REMAINING_SIGNOFF_ACTIONS.md) vẫn nguyên vẹn;
các dòng còn chờ C02/C04/C07/C08 trong chúng là trạng thái lịch sử trước
yêu cầu mới. Không yêu cầu xác nhận lại các mục đã được truyền đạt.

## 3. Khóa kỹ thuật và công cụ trình diễn

Phiên bản[TSN_SIM_BENCHMARK_V1_CONDITIONAL_20261027](../benchmark_v1/BENCHMARK_VERSION.md)
đóng băng code/input/output/bằng chứng hiện có bằng SHA256. Nội dung
nguồn,nhãnPROVISIONAL/EXPLORATORY và các trạng thái lịch sử không bị sửa.
Khóa kỹ thuật khác chấp nhận giả định có điều kiện và khác quyền phát hành.

Module web mới chỉ phát lại frozenresults;không đổi mô hình hoặc quyền
nghiên cứu. Kết quả và giao diện tiếp tục EXPLORATORY_NOT_FINAL,giới hạn
synthetic TSN ARR,không CTOT/flightpaths hoặc chứng nhận phân cách.

Quyền còn mở là phát hành kết luận nghiên cứu chính thức theo C12,cùng
phạm vi/câu chữ/phiên bản và nhãn được cho phép.Ngày ký/chữ ký/GVHDapproval
chưa được cung cấp và không được tạo bởi việc lập hồ sơ này.
