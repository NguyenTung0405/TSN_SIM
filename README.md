> **Mở web:** nhấp đúp `MO_WEB_E_MIT.cmd` — câu chuyện E-MIT ở trang chủ, mô phỏng Tân Sơn Nhất ARR ở `/tsn/`. Xem `emit_site/README.md`.

# TSN_SIM — bản tích hợp R1–R6 đang xem xét

Bản kiểm tra hiện tại: [báo cáo R1–R6](docs/TSN_R1_R6_VERIFICATION_REPORT.md).
Chạy thăm dò bằng `python -B -m tsn_sim.research_trial --root .` và
`python -B -m tsn_sim.research_sensitivity --root .`.
Kết quả chỉ là EXPLORATORY; phân bổ aircraft-ID 128/16 và fixed cohort 113
vẫn chờ nghiệm thu. Các mô tả Step 02 bên dưới được giữ làm lịch sử.

# TSN_SIM — Step 02 engineering implementation

Step 02 adds an independent flow scheduler and Huang three-stage optimization
machinery, tested with explicitly named TEST_ONLY objectives. E1 optimization
is NOT_READY; a_f remains PROVISIONAL and no research Cost/L/J is reported.
See [usage](docs/STEP02_USAGE.md), [implementation report](docs/STEP02_IMPLEMENTATION_REPORT.md)
and [research blockers](docs/IMPLEMENTATION_BLOCKERS.md).

The Step 01 release description below is retained as historical input context.

# TSN_SIM — Bước 1: kiểm tra dữ liệu đầu vào (v0.3)

**Trạng thái:** ĐẠT KIỂM TRA CẤU TRÚC, **CHƯA KHÓA BỘ THỜI ĐIỂM CHO BÁO CÁO KẾT QUẢ**. Chưa chạy E-MIT, Rate-based hay Need-based*.

## Phạm vi

Đây là **dự án TSN_SIM độc lập**. Dữ liệu và mã kiểm tra ở đây **không dùng, không import, không chỉnh sửa S06**. Mọi thuật toán và kết quả về sau phải được lập riêng cho TSN_SIM. Không có dữ liệu CTOT, ETOT, τ hoặc tốc độ bay trong bộ đầu vào ở bước này. Đối tượng: một sector mô hình TSN ARR, các chuyến đến VVTS RWY 25L/R, năm nhóm nghiên cứu G1–G5, mốc tiếp nhận trừu tượng. Không mô phỏng hoạt động ATS thực.

## Điều người nghiên cứu đã duyệt

- Kỳ 60 phút, 12 kỳ [0,720); yêu cầu mới 8 kỳ [0,480).
- Năng lực tổng các kỳ: 23,23,12,12,23,23,23,23,23,23,23,23 chuyến/kỳ.
- Nhu cầu mới: 18/kỳ trong tám kỳ đầu, 0 ở bốn kỳ cuối để theo dõi giải phóng tồn.
- K_i = 5,5,5,4,4; D_i = 4,4,4,3,3; B45=8; rho=0.5; không mượn chéo G4/G5 ở ca đầu.
- Tổng 144 chuyến, phân bổ 32,32,32,24,24 theo G1–G5.

**Giới hạn:** các giá trị trên là **giả định nghiên cứu tổng hợp**, KHÔNG phải năng lực TSN công bố, KHÔNG phải lịch chuyến hoặc phân cách ATS thực tế.

## Thành phần chưa được duyệt hoặc bị hoãn

1. **Thời điểm yêu cầu của 144 chuyến** là bản kiểm thử kỹ thuật được tạo từ công thức phân tầng đều và độ lệch theo nhóm. Dữ liệu được kiểm thử và giữ cố định để các phương pháp có cùng đầu vào nhưng cần xác nhận trước khi dùng làm ca chính trong báo cáo.
2. Năm STAR đại diện nằm trong `references/`; lựa chọn cụ thể chưa chứng minh các STAR cùng được khai thác trong một thời điểm. Không bắt buộc cho thuật toán phân bổ luồng.
3. Sân bay xuất phát, quãng đường, loại tàu bay thực tế, tốc độ, H/M/L, hành khách, ETOT, CTOT và τ **không là dữ liệu bắt buộc** của ca TSN đầu; các khảo sát đã tạo được lưu ở hồ sơ trước, chưa đưa vào bước 1.
4. Bộ lập lịch, ba pha E-MIT, Rate-based, Need-based*, Cost/L/J và kiểm chứng tất cả chuyến được phục vụ nằm ở các bước sau. **Không được dùng các ô trống làm giá trị bằng 0.**

## Cấu trúc

- `config/scenario.json`: tham số chính và trạng thái duyệt.
- `config/provenance.csv`: sổ nguồn, diễn giải dữ liệu.
- `data/groups.csv`: giới hạn danh nghĩa và nhu cầu từng nhóm.
- `data/capacity_by_period.csv`: 12 kỳ liên tục, mức năng lực và nhu cầu.
- `data/flights_E1_timing_provisional_144.csv`: lịch yêu cầu 144 chuyến dùng cho thử nghiệm đầu, chưa khóa khoa học.
- `references/`: STAR AIP và tuyến sân bay chỉ để tham khảo; không gán vào chuyến.
- `tests/validate_inputs.py`: kiểm tra tính đúng đắn cấu trúc và phép đếm.
- `tests/test_validator.py`: kiểm thử bản validator với dữ liệu lỗi giả tạo.

## Cách kiểm tra (Python chuẩn, không cần cài thư viện ngoài)

Từ thư mục giải nén chứa `TSN_SIM/`:

```sh
python TSN_SIM/tests/validate_inputs.py --root TSN_SIM --output TSN_SIM/docs/QA_INPUT_VALIDATION.json
python -m unittest discover -s TSN_SIM/tests -p 'test_*.py' -v
```

**Cách hiểu kết quả:** `PASS_STATIC_CORE_TIMING_REVIEW_PENDING` chỉ xác nhận hồ sơ đầu vào tự nhất quán. Không xác nhận tính khả thi MIT, không xác nhận hiệu quả E-MIT và không chứng minh các chuyến là chuyến khai thác thực.

## Quy tắc để triển khai bước 2

**Được dùng:** `group_id`, `requested_admission_min`, `period_id`, `sector_cap_per_period`, `nominal_cap_per_period`, `B45`, `rho`, thứ tự `(requested_admission_min,flight_id)`.

**Không được dùng như kết quả:** quota `q`, MIT, thời điểm tiếp nhận mới `s_f`, số chuyến đã tiếp nhận `n`, chậm `delta`, backlog, TD/AF/Cost/L/J. Các giá trị này phải do chương trình thực nghiệm tạo ra.

**Không được sửa:** thư mục S06, công thức S06 và GUI S06. TSN_SIM có thể đọc paper Huang để triển khai thuật toán riêng, nhưng phải bảo toàn nguồn và đối chiếu ràng buộc trong tài liệu `docs/NEXT_STEP_CONTRACT.md`.

## Tài liệu STAR tham chiếu

AIP SUP 27/25 — https://aim.vatm.vn/images/stories/vnaic.vn/SanPhamDichVu/AIP-SUP/17-11/vv-esup-27-25-approvedbycaav.pdf. Thư viện STAR được lưu riêng tại `references/star_library_18.csv`; hồ sơ này **không** xác minh NOTAM thời điểm khai thác, thời gian bay hoặc tính khả dụng đồng thời của năm STAR.

## R1-R6 exploratory dual-cost trial (2026-10-26)

This is a separate opt-in trial: the Step02 `python -B -m tsn_sim optimize` command remains NOT_READY for formal research claims. Read `docs/TSN_RESEARCH_CONTRACT_R1_R6_v1_REVIEW.md` and `docs/TSN_R3_TRIAL_AUDIT.md` first.

```powershell
python -B -m tsn_sim.research_trial --root .
python -B -m tsn_sim.research_sensitivity --root .
```

This supports *fixed 113-flight control Cost* and *all-144 reporting Cost* without changing any original locked input. It uses mixed synthetic A320/ATR72 economic cost proxies, not wake classes. The 128/16 flight-ID mapping and the 113-flight F_ctl proxy still require review. Not an operational CTOT/ATS simulation and not a comparison with baselines.
