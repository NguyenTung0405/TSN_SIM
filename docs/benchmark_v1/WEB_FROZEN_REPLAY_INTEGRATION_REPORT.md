# Báo cáo chốt benchmark có điều kiện và tích hợp TSN frozen replay

**EXPLORATORY_NOT_FINAL — SYNTHETIC TSN ARR RESEARCH MODEL.**
Quyền sử dụng hiện hành: **DRAFT_SUPERVISOR_DISCUSSION_ONLY**.
Đây là hồ sơ kỹ thuật và trình diễn, không phát hành kết luận nghiên cứu.

## 1. Quyết định nghiên cứu đã ghi nhận

[Bản ghi mới](../acceptance_v1/RESEARCHER_FINAL_CONDITIONAL_ACCEPTANCE_RECORD_V1.md)
dẫn nguồn yêu cầu trực tiếp của người nghiên cứu: C01 giữ xác nhận nguyên tắc;
C02–C11 được chấp nhận có điều kiện. C02/C04/C07/C08 dẫn nhập nguyên các điều
kiện trong addendum; C03/C05/C06/C09/C10/C11 giữ điều kiện ma trận trước.
C12 chỉ cho phép dùng DRAFT trao đổi GVHD, chưa cho kết luận chính thức.
Không tạo chữ ký, ngày ký hoặc phê duyệt GVHD. Hồ sơ cũ giữ nguyên, kể cả
các trạng thái chờ trong lịch sử. Không yêu cầu xác nhận lại các mục đã chấp nhận.

## 2. Benchmark kỹ thuật được bảo toàn

ID: `TSN_SIM_BENCHMARK_V1_CONDITIONAL_20261027`.
[Manifest](BENCHMARK_MANIFEST.json) và [snapshot ZIP](TSN_SIM_BENCHMARK_V1_FROZEN.zip)
bao gồm đủ 346 tệp có trước lượt này: active E1 balanced V2, E2 frozen,
restricted three-stage E-MIT, Rate integerized, Need* TSN, scheduler,
cohort/cost assumptions, input và kết quả/bảng/hình, paper, tests/oracles và
lịch sử nghiệm thu. V1 cost cũ là lịch sử, không active E1. Literal Need là
diagnostic, không comparator chính.

ZIP SHA256:
`031493cfd6a39024a0d93c54e4246f55bd2b9c4af1d0efcd8c91d7c822dbbcb6`.
346/346 tệp gốc và từng ZIP entry khớp hash; không đổi bytes/thuộc tính tệp
cũ. Khóa bằng manifest/snapshot để phát hiện drift, không tuyên bố filesystem
chống sửa. [Mô tả phiên bản](BENCHMARK_VERSION.md) tách khóa kỹ thuật,
chấp nhận giả định có điều kiện, exploratory status và quyền C12.

## 3. Huang và TSN_SIM

[HUANG_VS_TSN_SIM_METHOD_MAPPING.md](../HUANG_VS_TSN_SIM_METHOD_MAPPING.md)
có 55 mệnh đề phân thành kế thừa Huang, hiện thực hóa kỹ thuật, chuyển thể
TSN và giả định benchmark. Mỗi mệnh đề dẫn vị trí PDF và nguồn TSN tương ứng.
Review độc lập không phát hiện vấn đề; 94 liên kết và heading anchor hợp lệ.

Các giới hạn phải giữ trong phần phương pháp:

- Eq. (5) MIT khác Eq. (8) slot spacing. Scheduler dùng slot Eq. (8), không
  tự áp dụng kiểm tra separation thực từ helper MIT.
- Cost proxy Eq. (9)–(11) dùng ánh xạ economic/passenger tổng hợp; không tiền
  tiết kiệm khai thác. Fixed113/112 không được chứng minh đồng nhất F_ctl động.
- E-MIT ba pha tìm minimum J có điều kiện trong selected totals/candidates;
  proxy pha 1 bỏ L và đổi grid, nên không có bảo đảm global Eq. (6).
- Need* thay công thức printed Need bằng sector-share có tên; integerization,
  tie và lượng thông tin đầu vào phải công bố. E1 Rate/Need* trùng nhau.
- L theo convention recovery-inclusive của TSN; bất nhất Eq. (12)/Table 7 và
  ý định tác giả chưa rõ vẫn tồn tại. L không là công bằng giữa nhóm.
- Hai recovery là chuyển thể theo scheduler; không chứng minh Eq. (4)/CTOT.
  Hai deterministic synthetic fixtures không chứng minh đại diện thực tế TSN.

## 4. Trạng thái web

**Đã tích hợp ở cấp module file tĩnh** trong host hiện có `beijing_emit`, tại
`web/story/tsn-sim/`, dùng route sẵn có `/story/tsn-sim/index.html`. Chỉ thêm
bảy tệp trong namespace này. Không sửa router, navigation, trang cũ hoặc
logic/mã/dữ liệu S06. Không tạo dự án thay thế rồi gọi là tích hợp.

Module có chọn E1/E2, ba phương pháp, năm nhóm, kỳ 0–11; D/q/n/backlog đúng
nhóm/kỳ; Cost_ctl/Cost_all, TD, L, J, hai recovery, quota utilization; biểu đồ
nguồn, bảng so sánh ba phương pháp và giải thích G4/G5 quota=0. Không có
optimizer JavaScript hoặc ô sửa capacity/demand. Exporter chỉ sao sáu frozen
cases, 360 hàng nhóm/kỳ và provenance. Frontend kiểm hash/schema trước khi
hiển thị; lỗi thì ẩn dashboard. Các cảnh báo yêu cầu được giữ trên trang.

**Runtime toàn ứng dụng cha chưa được kiểm chứng.** Bootstrap host import
các engine ngoài phạm vi được phép, nên agent không khởi động/import nó.
Đã kiểm nhánh static thực bằng fixture, các alias cũ và namespace mới; UI
đã chạy trên preview loopback chỉ phục vụ thư mục module. Đây không phải
full-host/S06 runtime regression. Không có public/production deploy.

[Hướng dẫn chạy/QA](WEB_LOCAL_RUN_AND_QA.md) phân biệt URL tích hợp và URL
preview. [Hợp đồng nguồn chỉ số](METRIC_SOURCE_CONTRACT.md) truy vết từng
metric và phép trình bày. Snapshot dữ liệu SHA256:
`65a8f023d1eda3def237b15e47e5eaf736dbe75d708693236541f05075892715`.

## 5. Kết quả hiển thị được kiểm tra với nguồn

Bảng dưới chỉ trích các hàng B01 của REPORT_DATA đã đóng băng, không chạy
nghiệm mới. Cost: paper_cost_units; TD_all: phút; L: quota²; J: điểm hỗn hợp.
Alpha=beta=1. Không so sánh J giữa E1/E2 vì cohort/timing/roster khác nhau.

| Scenario | Phương pháp | Cost_ctl | Cost_all | TD_all | L | J |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| E1 V2 | E-MIT restricted | 392955.9667 | 424872.9333 | 2730 | 57 | 393012.9667 |
| E1 V2 | Rate integerized | 412105.6333 | 444022.6000 | 2796 | 25 | 412130.6333 |
| E1 V2 | Need* TSN | 412105.6333 | 444022.6000 | 2796 | 25 | 412130.6333 |
| E2 | E-MIT restricted | 547941.3333 | 588347.6667 | 3721 | 45 | 547986.3333 |
| E2 | Rate integerized | 893130.9333 | 933537.2667 | 5890 | 25 | 893155.9333 |
| E2 | Need* TSN | 697428.6667 | 737835.0000 | 4654 | 27 | 697455.6667 |

Hai kỳ suy giảm E2: allocated quota=24 cho cả ba; actual admitted E-MIT=24,
Rate=21, Need*=23. G4/G5 E-MIT quota=0 suốt 120 phút, max delay 134/88 phút.
UI giữ null utilization khi q=0. Đây là đánh đổi trong fixture, không bằng
chứng E-MIT tốt hơn/công bằng hơn hoặc chấp nhận được về khai thác thực tế.

## 6. Kiểm thử, tái lập và bảo toàn

| Kiểm tra | Kết quả mới trong lượt này | Bằng chứng |
| --- | --- | --- |
| Hồi quy TSN hiện có | 233/233 PASS | [full_regression.log](verification/full_regression.log) |
| Input E1 | 25/25 PASS; nhãn timing PROVISIONAL giữ nguyên | [E1 validation](verification/E1_INPUT_VALIDATION.json) |
| Input E2 | PASS, 144 chuyến/cohort112; khớp deterministic design/hash | [E2 validation](verification/E2_INPUT_VALIDATION.json) |
| Exporter | 13/13 PASS; exact-copy, hai lần xuất byte-identical, chống nguồn drift/ghi sai ranh giới | [export_tests.log](verification/export_tests.log), [export evidence](../../presentation_v1/verification/EXPORT_VERIFICATION.json) |
| Web unit tests | 9/9 PASS, Node24.19.0; schema/hash, selection, scopes, rendering, null/escaping | [web_node_tests.log](verification/web_node_tests.log) |
| Static route regression | 8/8 PASS; dùng AST nhánh static và TEST_ONLY fixtures, không import host | [static_route_tests.log](verification/static_route_tests.log) |
| Actual frozen payload/render | PASS, 6 cases/360 rows/144 views, WebCrypto hash | [WEB_FROZEN_SMOKE.json](verification/WEB_FROZEN_SMOKE.json) |
| Browser UI | PASS, 9 quan sát gồm đủ6cases, q0, kỳ3/11, hai nút biên; console warn/error rỗng | [BROWSER_QA.json](verification/BROWSER_QA.json), [ảnh E2](verification/web_e2_emit_period2.png) |
| SHA256 TSN/ZIP | 346/346 tệp và entries khớp | [FINAL_PRESERVATION_CHECK.json](verification/FINAL_PRESERVATION_CHECK.json) |
| Ranh giới host/S06 | 766 tệp cũ không đổi size/mtime; generic router/README hash không đổi; chỉ thêm7TSNassets | Cùng final preservation check |

233 bài cũ và 30 bài mới được báo tách biệt; 144 render views/9 quan sát
browser/25 input checks không cộng như bài unit test nghiên cứu. Python3.14
và Node24.19.0 được dùng. Node hiện tại không nhận flag cũ
`--experimental-default-type=module`; lệnh hợp lệ là `node --test app.test.js`.
Lỗi in Unicode của shell mặc định được tránh bằng Python `-X utf8`; log
kiểm thử lưu UTF-8. Những điều này không thay scientific source.

Không đọc nội dung hoặc SHA256 mã/dữ liệu S06 vì người dùng cấm đọc. Bằng
chứng bảo vệ host là giới hạn thao tác ghi, metadata tệp cũ và hash generic
routing; **không tuyên bố đã hash byte-for-byte hoặc chạy hồi quy S06**.
Không có thay đổi thuật toán, inputs, output khoa học hoặc tự phê duyệt.

[DELIVERY_MANIFEST.json](DELIVERY_MANIFEST.json) ghi hash các tài liệu,
công cụ, log/ảnh kiểm chứng mới và bảy asset web, tách khỏi manifest 346
tệp khoa học. Manifest không tự hash chính nó; không chứa mã/dữ liệu S06.

## 7. Việc còn lại để đưa vào chuyên đề/GVHD

Có thể dùng DRAFT: hợp đồng nghiên cứu v1, bản ghi quyết định mới, mapping
Huang–TSN, báo cáo scientific/audit, bộ bảng/hình cũ được khóa và module
replay cùng chứng cứ kiểm chứng. Giữ nguyên nhãn exploratory, provenance,
units, restricted optimum, cost/cohort/rounding/L/recovery conventions và
giới hạn đại diện/công bằng. Không đổi trạng thái các tệp lịch sử.

Khi cần nghiệm thu runtime ứng dụng cha, phải có phạm vi kiểm tra phù hợp
với ràng buộc bảo vệ S06; hiện chỉ khẳng định các kiểm tra tĩnh và preview
đã nêu. Không tự mở rộng quyền đọc S06 để hoàn thành kiểm tra đó.

Quyền phát hành kết luận nghiên cứu chính thức C12 vẫn chưa có. Cần quyết
định riêng về phiên bản/phạm vi/câu chữ công bố và phản hồi GVHD khi thực sự
được cung cấp. Chấp nhận giả định có điều kiện và tests PASS không thay cho
quyết định này, không giải quyết ý định tác giả Huang hoặc chứng nhận ATC.
