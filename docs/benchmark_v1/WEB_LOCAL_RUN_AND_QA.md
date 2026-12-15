# Khởi chạy và kiểm tra module TSN trên web cục bộ

**SYNTHETIC TSN ARR RESEARCH MODEL — EXPLORATORY_NOT_FINAL.**
Chỉ DRAFT trao đổi GVHD; không public/production deploy.

## Vị trí tích hợp

Module nằm trong ứng dụng hiện có, tại `code/beijing_emit/web/story/tsn-sim/`.
Tuyến static có sẵn phục vụ `/story/*`, nên URL của module là:

```text
<origin của web hiện có>/story/tsn-sim/index.html
```

Giữ đúng origin/cổng ứng dụng đang chạy. Phải có `index.html` trong URL;
không tạo alias `/tsn-sim`, directory-index hoặc liên kết trong navigation cũ.
Không sửa router, launcher, CSS/JS chung hay các tuyến cũ.

Agent không khởi động ứng dụng cha: bootstrap của nó import các engine nằm
ngoài phạm vi được phép đọc/chạy. Vì vậy runtime toàn ứng dụng/S06 **chưa
được kiểm chứng** trong lượt này. Kiểm chứng tuyến static bằng fixture và
kiểm tra giao diện namespace TSN được thực hiện riêng, có bằng chứng.

## Xem và kiểm tra an toàn riêng namespace

Đây là server preview cho chính module đã đặt vào host, không phải dự án
web thay thế. Mở PowerShell:

```powershell
Set-Location -LiteralPath 'C:\Users\Tung Nguyen\Documents\VAA\VAA DOC\Học kỳ 10 2627\Chuyên đề quản lý hoạt động bay\code\beijing_emit\web\story\tsn-sim'
python -B -m http.server 8797 --bind 127.0.0.1 --directory .
```

Mở `http://127.0.0.1:8797/index.html`. Dừng bằng Ctrl+C khi xong. Server chỉ
bind loopback; không mở firewall, tunnel hoặc cổng public. Không cần npm,
build, CDN, tài khoản hay kết nối ra ngoài. Dùng trình duyệt hỗ trợ ES modules
và WebCrypto. Không mở trực tiếp bằng `file://`.

Server kiểm tra của agent được dừng sau kiểm chứng; hướng dẫn này dùng để
khởi chạy lại khi trình diễn. Không coi URL preview là dịch vụ luôn hoạt động.

## Các bước kiểm tra giao diện

1. Đầu trang có các nhãn synthetic/exploratory, DRAFT scope và ba cảnh báo:
   không phải ATC thực, không separation/CTOT thực, không global-optimum proof.
2. Chỉ sau thông báo “SHA-256 đã xác minh · 6 trường hợp đóng băng” mới có
   dashboard. Chọn E1/E2 và một trong ba phương pháp.
3. Di chuyển slider 0–11 hoặc nút kỳ trước/tiếp. Ở hai đầu, nút tương ứng
   phải disabled. Capacity là 12 ở kỳ 2/3 và 23 ở các kỳ khác.
4. E2/E-MIT/kỳ 2: G4 D=2,q=0,n=0,B cuối=3; G5 D=1,q=0,n=0,B cuối=1.
   Kỳ 3: B cuối G4/G5=5/2. Khoảng slot q=0 là N/A. Không có ô đổi input.
5. E2/E-MIT toàn chân trời: Cost_ctl=547941.3333, Cost_all=588347.6667,
   TD_all=3721 phút,L=45,J=547986.3333. UI làm tròn hiển thị, không sửa nguồn.
6. Cửa sổ suy giảm: E2 E-MIT n/q=24/24, Rate=21/24, Need*=23/24.
   E1 Rate/Need* trùng kết quả; bảng không coi chúng là hai bằng chứng độc lập.
7. Chọn G4 ở “Biểu đồ nhóm”, mở bảng dữ liệu và các mục chi tiết nhóm/nguồn.
   Biểu đồ, bảng và pointer phải thuộc đúng scenario/method đang chọn.
8. Cost_ctl/Cost_all/TD/L/J là chỉ số toàn chân trời, không đổi theo kỳ.
   Hai hồi phục A/B có biên và duration từ phút 240, không gọi là CTOT.

Nguồn các số kiểm tra: [hợp đồng chỉ số](METRIC_SOURCE_CONTRACT.md),
[browser QA](verification/BROWSER_QA.json) và [ảnh E2](verification/web_e2_emit_period2.png).
Ảnh phản ánh dữ liệu đóng băng, không kết quả tính mới.

## Chạy kiểm thử và xác minh

Từ thư mục TSN_SIM, Python stdlib; Node dùng bản 24.19.0 trong kiểm chứng:

```powershell
python -B -m unittest discover -s tests -p 'test_*.py' -v
python -B -m unittest discover -s presentation_v1/tests -v
python -B docs/benchmark_v1/verification/test_static_route_contract.py
python -B docs/benchmark_v1/verification/verify_delivery.py
node docs/benchmark_v1/verification/verify_web_frozen.mjs
```

Từ thư mục module web:

```powershell
node --test app.test.js
```

Exporter [README](../../presentation_v1/README.md) nêu cách xuất lại chỉ hai
asset từ frozen sources. Không cần xuất lại để xem UI; không chạy các lệnh
research để thay kết quả. Mọi drift phải dừng hiển thị/xuất và được điều tra,
không cập nhật hash để hợp thức hóa thay đổi không được phê duyệt.
