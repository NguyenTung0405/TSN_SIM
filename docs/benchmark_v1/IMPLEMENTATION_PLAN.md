# Kế hoạch khóa benchmark và module TSN frozen replay

**EXPLORATORY_NOT_FINAL — local only, không production/public deploy.**

Spec: yêu cầu hiện tại PartsA–E,nguồn scientific/reporting và quyết định
chấp nhận C02–C11 có điều kiện.C01nguyên tắc,C12DRAFTGVHDonly.

## Kiến trúc và ranh giới

Tìm thấy host `code/beijing_emit`;chỉ đọc README/launcher/genericHTTP
routing,không đọc/import/copy simulationmodel/solver/scenarios/huang/S06.
Route `/story/*` có sẵn phục vụ file tĩnh.Các extension được hỗ trợ là
html/js/css/md/pdf,không json/png/svg.Dođó module mới dùng .html/.css/.js,
JSONliteral đóng trong exportdefault.js và inlineSVG từ frozen numbers.
Không sửa server,nav,UI assets hoặc route hiện có.

Host chưa chạy ở8766–8776;bootstrap host import các môđun bị cấm nên không
khởi chạy host từ agent.Preview kiểm thử chỉ phục vụ namespaceTSN trên
loopback,không thay dự án host hoặc được gọi là fullruntimeintegration.
Staticroutecompatibility được kiểm tra từ chính nhánh HTTP tĩnh,không
import host hoặc mở nội dung simulationfiles.Các file cũ của host được
kiểm metadata;chỉ genericrouting/README được hash,không hashS06 bằng cách
đọc nội dung bị cấm.

## Công việc

- [x] Snapshot346TSNfiles và metadata host;không tạo worktree chứaS06.
- [x] ZIP snapshot/benchmarkmanifest ID và phiên bản,status rõ.
- [x] Bản ghi quyết định mới;giữ mọi lịch sử.
- [x] Mapping bốn loại, có vị trí paper/code, bất nhất nguồn và giới hạn; review độc lập links/anchors.
- [x] Exporter stdlib chỉ sao nguồn; 13 tests PASS, hai lần xuất byte-identical, kiểm tra 346 hash.
- [x] Frontend riêng; 9 Node tests PASS, không optimizer; actual payload 144 views PASS.
- [x] Preview loopback và browser QA; 8 static-route tests PASS, 9 quan sát UI PASS.
- [x] Hồi quy 233/233 PASS; E1 25/25, E2 validation PASS; bảo toàn 346 hash/ZIP và 766 metadata host.
- [x] Hướng dẫn chạy, hợp đồng nguồn chỉ số, giới hạn kiểm thử và báo cáo tiếng Việt.

Không install phụ thuộc,không copy mã/dataS06,không gọi APIsolver hoặc
đổi capacity/demand.Loopback preview dừng sau kiểm tra.Mọi publicrelease
hoặcproductiondeploy nằm ngoài lượt này.

Kết quả và nguồn chứng cứ: [báo cáo tích hợp](WEB_FROZEN_REPLAY_INTEGRATION_REPORT.md).
Không khẳng định runtime toàn host/S06 đã kiểm thử; chỉ nhánh static bằng
fixture và UI namespace TSN trên preview được chạy. Các kiểm tra mới không
thay quyền C12 hoặc trạng thái khoa học.
