# Kế hoạch hoàn thiện hồ sơ nghiệm thu TSN_SIM hai cấp

**27/10/2026 — EXPLORATORY_NOT_FINAL.**

**Mục tiêu:** hoàn tất rà soát khoa học cấp1 và điều kiện phát hành cấp2,
để người nghiên cứu quyết định các mục còn mở. C01 chỉ đã xác nhận nguyên tắc
phạm vi trong yêu cầu hiện tại; không tạo ngày phê duyệt chính thức hoặc chữ ký.

**Cách làm:** đọc nguồn đóng băng; đánh giá độc lập input/phương pháp/bảng-hình;
hoàn tất cấp1 trước khi soạn cấp2. Mọi ghi mới chỉ trong `docs/acceptance_v1/`.
Không sửa code, tests, cấu hình, dữ liệu, cohort, kết quả hoặc hồ sơ cũ.
Không chạy tối ưu mới để chọn kết quả; các unit tests có thể chạy ca cũ trong
bộ nhớ theo quy trình kiểm chứng hiện hành. Không thao tác S06.

**Nguồn đặc tả:** [yêu cầu người nghiên cứu](verification/REQUEST_USER_PROVIDED.txt),
[provenance xác nhận C01](verification/REQUEST_PROVENANCE.json),
hợp đồng DRAFT gốc, các báo cáo scientific/audit/E2/reporting và PDF Huang.

**Phương tiện:** Python hiện có cho validator/unittest/SHA256 và kiểm tra
read-only bảng/hình; Markdown cho hồ sơ. Không thêm thư viện hoặc thuật toán.

## Cấp1

- [x] Đọc đủ hồ sơ bắt buộc,14trang PDF và đối chiếu JSON V2/E2/CSV.
- [x] Manifest305 tệp trước phiên, loại scratch/cache; giữ nguyên DRAFT gốc.
- [x] Chạy validator và233tests đầu phiên, lưu bằng chứng mới.
- [x] Ma trậnC01–C11 đủ8trường; tách đề xuất AI và trạng thái thật.
- [x] Báo cáo cấp1, giả định/giới hạn, signoff sheet và hợp đồng đề xuất mới.
- [x] Review cấp1 hoàn tất; ghi rõ các REVISE/thiếu bằng chứng, không suy thành APPROVED.

## Cấp2, sau cấp1

- [x] Ma trận kết luận theo4nhãn người dùng yêu cầu, kèm evidence/scope/conditions.
- [x] Báo cáo phát hành, release candidate tiếng Việt và tổng kết nghiệm thu.
- [x] Bổ sung2câu hỏi GVHD về nguyên nhân suy giảm khác thời tiết và quy trình
  sử dụng mô hình giả định; phân biệt nghiên cứu với điều hành thực tế.
- [x] Đối chiếu B01–B10/F01–F09: nguồn,đơn vị,MIT/slot,J,sensitivity,quota0/max/idle.
- [x] Chạy validator/233tests cuối phiên; manifest sau,305SHA256không đổi;
  kiểm tra liên kết,nội dung bắt buộc và review độc lập hồ sơ mới.

## Các rủi ro cần đọc đúng

1. USER_APPROVED trong contract cũ là lịch sử fixture, không phê duyệt cấp1 C02–C12.
2. Không dùng E1 cost V1; Need* là chuyển thể TSN; E1Rate/Need*trùng lịch.
3. B09 ghi lịch sử223/185; lượt reporting233/243, lượt nghiệm thu bảo vệ305.
4. Eq12/phục hồi so với Table7Load0 là bất nhất nguồn phải nêu, không sửa engine.
5. READY_FOR_RESEARCHER_SIGNOFF là hồ sơ sẵn sàng để quyết định, không đồng nghĩa
   được công bố kết luận cuối hoặc sử dụng khai thác.
