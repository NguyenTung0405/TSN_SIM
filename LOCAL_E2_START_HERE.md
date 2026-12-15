# E2 — nhu cầu lệch giữa nhóm luồng

**EXPLORATORY_NOT_FINAL — chưa phải kết quả nghiên cứu chính thức.**

Đây là phần bổ sung độc lập vào bản tích hợp Bước 3 đã có 121 tests.
Không ghi đè tệp cũ, không đổi E1 hoặc thuật toán E-MIT/scheduler.

Đọc [báo cáo E2](docs/E2_RESEARCH_REPORT.md),
[kế hoạch và quy tắc khai báo trước](docs/E2_IMPLEMENTATION_PLAN.md),
[contract E2](config/E2_SKEW_EXPLORATORY.json).

Chạy từ thư mục TSN_SIM này:

```powershell
python -B tests/validate_inputs.py --root .
python -B -m tsn_sim.e2_data validate --root .
python -B -m unittest discover -s tests -p 'test_*.py' -v
python -B -m tsn_sim.research_e2 --root .
python -B -m tsn_sim.research_step03 --root .
```

Dữ liệu E2 đã được đóng băng tại `data/e2/`. Lệnh `generate` chỉ tạo các tệp
chưa tồn tại hoặc chấp nhận tệp có nội dung đúng tuyệt đối; từ chối nội dung
bị lệch, không tự sửa dữ liệu. Runner chỉ `load_e2`, không chọn lại cohort.

Kết quả có 168/168 tests PASS; validator E1 25/25. Hai lần chạy và bản sao
nguồn sạch cho 7 tệp E2 giống byte; 5 tệp kết quả E1 và 96 tệp cũ giữ nguyên.
Bằng chứng nằm tại `results/e2_exploratory/verification/`.

E2: 144 chuyến, D=(5,5,5,2,1), cohort riêng 112 chuyến. Rate và Need* đã có
quota khác nhau. Need* là chuyển thể TSN, Need literal chỉ là chẩn đoán.
Không kết luận ưu thế phương pháp từ một cấu hình tổng hợp.
