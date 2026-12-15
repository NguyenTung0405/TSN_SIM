# TSN_SIM — benchmark có điều kiện và web frozen replay

**EXPLORATORY_NOT_FINAL · SYNTHETIC TSN ARR RESEARCH MODEL.**
Chỉ được dùng DRAFT trao đổi GVHD; C12 chưa cho phát hành kết luận chính thức.

Đọc [báo cáo hoàn thành](docs/benchmark_v1/WEB_FROZEN_REPLAY_INTEGRATION_REPORT.md)
để biết phạm vi đã kiểm chứng và giới hạn runtime ứng dụng cha.

| Hồ sơ | Nội dung |
| --- | --- |
| [Quyết định hiện hành](docs/acceptance_v1/RESEARCHER_FINAL_CONDITIONAL_ACCEPTANCE_RECORD_V1.md) | C01 nguyên tắc, C02–C11 có điều kiện, C12 DRAFT; giữ hồ sơ cũ. |
| [Phiên bản benchmark](docs/benchmark_v1/BENCHMARK_VERSION.md) | E1 balanced V2/E2 frozen, methods, cohort/cost và giới hạn. |
| [Manifest SHA256](docs/benchmark_v1/BENCHMARK_MANIFEST.json) | 346 tệp khoa học/lịch sử được khóa. |
| [Danh mục bàn giao mới](docs/benchmark_v1/DELIVERY_MANIFEST.json) | Hash tài liệu, công cụ, bằng chứng mới và bảy asset TSN trong host; tách khỏi snapshot khoa học. |
| [Snapshot ZIP](docs/benchmark_v1/TSN_SIM_BENCHMARK_V1_FROZEN.zip) | Bản sao TSN trước lượt trình diễn; không chứa S06/host. |
| [Mapping Huang–TSN](docs/HUANG_VS_TSN_SIM_METHOD_MAPPING.md) | 55 mệnh đề, bốn loại, vị trí paper và mã/dữ liệu. |
| [Hướng dẫn chạy web](docs/benchmark_v1/WEB_LOCAL_RUN_AND_QA.md) | URL tích hợp, preview loopback, kiểm thử và bước kiểm tra UI. |
| [Nguồn từng chỉ số](docs/benchmark_v1/METRIC_SOURCE_CONTRACT.md) | B01/B02/B03/B05/B06/B08, units/scopes và các phép trình bày. |
| [Exporter](presentation_v1/README.md) | Sao sáu frozen cases, không chạy mô phỏng mới. |
| [Kiểm tra bảo toàn cuối](docs/benchmark_v1/verification/FINAL_PRESERVATION_CHECK.json) | 346 hash/ZIP khớp; 766 metadata host cũ không đổi. |
| [Bằng chứng browser](docs/benchmark_v1/verification/BROWSER_QA.json) | Sáu trường hợp, q0, biên kỳ và nguồn metric. |

Hồi quy TSN 233/233 PASS. Kiểm thử mới: exporter13/13, web9/9,
static-route8/8 PASS. Actual frozen data: 360 hàng,144 render views PASS.
Đây là kiểm chứng kỹ thuật, không phê duyệt giả định hoặc kết luận khoa học.

Module nằm tại `code/beijing_emit/web/story/tsn-sim/`, dùng route có sẵn
`/story/tsn-sim/index.html`. Chỉ thêm bảy tệp; không sửa router/navigation.
Không đọc/import/đổi S06. Không khởi động runtime host do bootstrap import
các engine ngoài phạm vi; chỉ nhánh static bằng fixture và preview namespace
TSN được chạy. Không có public/production deploy.
