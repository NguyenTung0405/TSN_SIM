# Bản tích hợp local Bước 3

Đây là bản sao đã tích hợp; bản TSN_SIM_Codex_FULL gốc và backup được giữ
nguyên. Không nhập đè các tệp cũ từ FULL ZIP.

Đọc [báo cáo tích hợp](docs/STEP03_LOCAL_INTEGRATION_REPORT.md) để xem đường
dẫn backup, các tệp thêm/sửa, kiểm thử và khác biệt với Huang.

```powershell
python -B tests/validate_inputs.py --root .
python -B -m unittest discover -s tests -p 'test_*.py' -v
python -B -m tsn_sim.research_step03 --root .
```

Đã kiểm chứng 121 tests, validator 25/25, E1 tái lập và bảo toàn 95 tests
local. Kết quả tại results/step03_exploratory chỉ là thăm dò kỹ thuật.
Không có kết luận nghiên cứu chính thức hoặc tối ưu toàn cục.
