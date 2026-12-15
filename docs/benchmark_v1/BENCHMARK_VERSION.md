# TSN_SIM benchmark kỹ thuật v1 — đóng băng có truy vết

**ID: TSN_SIM_BENCHMARK_V1_CONDITIONAL_20261027. EXPLORATORY_NOT_FINAL.**

Phiên bản khóa346tệp hiện có trước lượt trình diễn web tại
[BENCHMARK_MANIFEST.json](BENCHMARK_MANIFEST.json),kèm
[ZIP snapshot](TSN_SIM_BENCHMARK_V1_FROZEN.zip). Từng entryZIP đã đối chiếu
SHA256 với từng tệp gốc;không chứa S06 hoặc ứng dụng web bên ngoài TSN_SIM.
Không đổi bytes hoặc đặt thuộc tínhreadonly lên input/code cũ;người dùng
kiểm tra manifest trước/sau để phát hiện drift. Thay đổi nghiên cứu tương
lai phải là phiên bản riêng,không ghi đè phiên bản này.

## 1. Bốn lớp trạng thái

| Lớp | Trạng thái và phạm vi |
| --- | --- |
| Benchmark kỹ thuật | SHA256_PINNED_SNAPSHOT;346tệp,bộ233tests đã kiểm chứng lịch sử |
| Giả định nghiên cứu | C01nguyên tắc;C02–C11đã được người nghiên cứu chấp nhận có điều kiện,đúng ma trận/addendum |
| Kết quả | EXPLORATORY_NOT_FINAL;E1timingPROVISIONAL và source/status lịch sử giữ nguyên |
| C12 | Chỉ DRAFT trao đổiGVHD;không được công bố kết luận chính thức,không tự ký/GVHDapproval |

Nguồn quyết định hiện hành là
[bản ghi mới](../acceptance_v1/RESEARCHER_FINAL_CONDITIONAL_ACCEPTANCE_RECORD_V1.md).
Các tài liệu trạng thái nằm trong snapshot phản ánh lịch sử tại thời điểm
lập;không được dùng chúng để phủ nhận hoặc mở rộng xác nhận mới.

## 2. Thành phần hiện hành

- E1balancedV2:144request,ATRtheogroup(4,3,3,3,3),cohort113;originalE1timing
  và4inputkhóa giữ nguyên.V1costcũ chỉ là lịch sử trong snapshot.
- E2frozen:144request,D=(5,5,5,2,1),ATR(5,4,4,2,1),cohort112.
- Sector23normal/12tạij2/3,K=(5,5,5,4,4),G4/G5fixed4+4khôngvay;
 12kỳ60phút,request8kỳ,horizon720;giữ cost/passenger assumptions.
- E-MITrestrictedthree-stage,Rateintegerized,Need*TSN qua cùngscheduler;
 literalNeed là diagnosticriêng.Khôngglobaloptimum hoặcoperationalclaim.
- FrozenE1/E2,audit,scientific,reportingoutputs;CSV/JSON,hìnhPNG/SVG,
 sourcepaper,docs/tests/oracles/logs/provenance đầy đủ.

Manifest liệt kê các input/code/phương pháp hiện hành và toàn bộ346hash.
Snapshot chứa lịch sử để truy vết,không biến mọi cấu hình trong nó thành
activebenchmark.Không lấycostV1 hoặcdiagnosticliteral làm primaryE1V2.

## 3. Tách lớp trình bày khỏi benchmark

Các tệp mới `presentation_v1/` và module web `/story/tsn-sim/` chỉ sao số
từ[REPORT_DATA_EXPLORATORY.json](../../results/report_package_v1/REPORT_DATA_EXPLORATORY.json)
và primary scientific/audit đã đóng băng;không nằm trong346tệp khoa học
gốc.KhôngoptimizerJS hoặc reinterpretedquota;noeditablecapacity/demand.
Mọi presentationdata có sourcepaths,SHA256,pointers,benchmarkIDvà units.

Lượt kiểm thử mới cho exporter/UI không thay thế233tests lịch sử trong
snapshot;được báo riêng cùng regression. Không chạy nghiệm mới để chọn
kết quả trình diễn.C12DRAFTscope và scientificlabels giữ nguyên.

## 4. Cách kiểm tra và dùng phiên bản

1. Đối chiếu `frozen_files_sha256` với đường dẫn tương đối từ TSN_SIM.
2. Kiểm tra ZIP entries/hash khi cần phục hồi;giải nén vào bản sao mới,
   không ghi đè dự án hoặc một thư mục S06.
3. Dùng web chỉ để phát lại dữ liệu,đọc q/n/backlog theo kỳ và metric
   đúng scope;không gọi đó là tính toán online hoặc điều hành thực tế.
4. Đọc[mappingHuang–TSN](../HUANG_VS_TSN_SIM_METHOD_MAPPING.md),điều kiện
   và báo cáo kiểm chứng trước khi sử dụng số trong chuyên đề.

Metadata ngày trong ID là ngày lập phiên bản,không là ngày ký phê duyệt.
