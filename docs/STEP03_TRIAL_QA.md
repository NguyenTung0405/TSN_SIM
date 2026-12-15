# BAO CAO KIEM TRA TSN_SIM - R2 CAN DOI / BUOC 3 (BAN THU NGHIEM)

**Ngay:** 26/10/2026. **Nguon:** Huang et al. 2019, trang in 9 - Muc 6.2; doi chieu local `references/Huang_et_al_2019.pdf`.

**KET LUAN TRANG THAI:** PHAN MEM KIEM TRA KY THUAT DAT, **CHUA PHE DUYET KET LUAN NGHIEN CUU**. E1 du lieu tong hop va phan chia chi phi A320/ATR72 la gia dinh nghien cuu, khong phai FPL hay chi phi thuc khai thac.

## 1. Kiem tra

| Noi dung | Ket qua |
|---|---|
| Unit/regression tests trong snapshot dong goi | **105/105 PASS** (86 test goc + 19 test bo sung) |
| Validator bo du lieu goc | **25/25 PASS** |
| 144 ID yeu cau | **144/144 bao toan** |
| R2 balanced | 128 A320 + 16 ATR72; G1..G5 ATR72 = 4/3/3/3/3; moi ky 0..7 co 2 ATR72 |
| F_ctl proxy TSN | **113 ID** co dinh; 108 sau onset + 5 carry-in; 31 ID ngoai tap |
| Thu nghiem E1 | ca bon phuong an tuan thu rang buoc quota/sector; 144/144 duoc xep lich; khong censor |
| Giữ nguyên ma nguon cu | **54 tệp gốc trong ZIP đối chiếu byte-identical** |
| Bốn input SHA256 gốc | **khop** `docs/STEP01_INPUT_HASH_LOCK.json` |
| Tai lap | **5 tệp ket qua JSON/CSV giong tung byte qua hai lan chay** |
| S06 | KHONG doc ma nguon S06 vao du an; KHONG sua S06 |

*Ghi chu ve so bai test:* snapshot FULL nay duoc tao tu ZIP da chia se **truoc** cac thay doi 95/95 ma Codex tren may nguoi nghien cuu bao cao. Do do 105/105 la ket qua tu **snapshot nay**, **khong co nghia 9 test local moi da duoc merge**. Nen su dung PATCH ONLY de giu nguyen ban local 95 tests va de Codex kiem chung lai.

## 2. Ket qua E1 THAM DO (khong dung de bao cao hieu qua chinh thuc)

| Phuong an | Cost_ctl (113) | Cost_all (144) | TD_all, phut | L | J=Cost_ctl+L |
|---|---:|---:|---:|---:|---:|
| E-MIT Huang 3 pha (gioi han tot quota pha 1) | **392,955.97** | **424,872.93** | **2,730.0** | **57** | **393,012.97** |
| Rate-based (Huang, lam tron Hamilton) | 412,105.63 | 444,022.60 | 2,796.0 | 25 | 412,130.63 |
| Need-based* (TSN share Cw) | 412,105.63 | 444,022.60 | 2,796.0 | 25 | 412,130.63 |
| Need-based theo cong thuc **IN TRONG PAPER** + lam tron (CHAN DOAN) | 1,020,249.77 | 1,052,166.73 | 6,672.0 | 66 | 1,020,315.77 |
| All-normal (C=23 o moi ky; KHONG la baseline phan bo) | 122,069.97 | 153,986.93 | 984.0 | — | — |

- **Khong duoc tuyen bo** E-MIT tot hon Need-based theo paper tu hang thu 4, vi phuong an diagnostic chi su dung **5/12 quota** moi ky suy giam va quy tac rounding 0.5 chua duoc paper quy dinh.
- E-MIT thap hon Rate/Need* khoang **19,149.67 don vi Cost_ctl (~4.65%)** trong ca E1 thăm dò; tra gia bang **L lon hon** (57 vs 25). Chua la ket luan nghien cuu.
- **Rate-based va Need-based* ra cung quota**, do D=(4,4,4,3,3) can doi voi K=(5,5,5,4,4), khong phai hai phuong an doc lap co ket qua khac.
- Quota E-MIT ky 3,4: **(1,3,4,3,1)** va **(5,2,2,1,2)**. Rate-based va Need-based* ky 3,4: **(3,3,2,2,2)**, lap lai. Need literal ky 3,4: **(1,1,1,1,1)**. Ca ba la phuong an tong hop tren mot mốc gate nghien cuu, khong phai chi dan ATC thuc.
- Ca bon phuong an nhu nhau ve tap 144 `a_f`, aircraft costs V2, `F_ctl_proxy=113`, quy tac slot, 12 ky, K_i, sector cap; khong thieu chuyen vao cuoi cua so. Riêng hang All-normal la kịch ban nang luc binh thuong dung de tach do tre slot, khong dung lam Rate/Need baseline.
- Tong chậm trong All-normal 984 phut cho thay chậm do cơ chế làm tròn slot ngay cả trước suy giảm; khong suy moi TD cua E1 do suy giam.

## 3. Vi sao ket qua doi chung chua du de nghiem thu khoa hoc?

1. **Need-based trong paper co bieu thuc beta*K_i**, trong khi ban su dung het sector Cw cho Need* la **beta*Cw**. Su khac biet nay phai duoc trinh bay va can phe duyet ten phuong phap / muc tieu so sanh.
2. **Quy tac lam tron quota nguyen** (Hamilton cho Rate/Need* va half-up cho Need literal) la **buoc chuyen the TSN**, khong duoc paper chi dinh ro; can giai thich va kiem tra do nhay.
3. **E1 nhu cau can doi** lam Rate/Need* trung nhau; can E2 nhu cau lech cung tong cau, sau do chay lai.
4. **F_ctl_proxy 113** dung tap dong bang truoc thuc nghiem, khong tu nhan la tap F_ctl dong theo `T_rec` Nguyen ban.
5. Muc chi phi M/L gan voi A320/ATR72 la gia dinh kinh te, **khong phai phan loai wake**. Khong co FPL hay khai thac thuong mai thuc.
6. Ham L gom ky phuc hoi dau, nhu Eq (12) duoc dien giai. Khong nham L voi backlog recovery. G4+G5=8 la rang buoc du, khong phai dynamic borrowing.
7. Chung ta moi co tối ưu 3 pha giới hạn theo Stage1 totals, khong co chung minh toi uu toan cuc cua Eq (6).

## 4. Thu tuc tai lap tren Codex

Chay tu thu muc `TSN_SIM`:

```powershell
python -B tests/validate_inputs.py --root .
python -B -m unittest discover -s tests -p "test_*.py" -q
python -B -m tsn_sim.research_step03 --root .
```

Ket qua trong `results/step03_exploratory/`: `STEP03_EXPLORATORY_COMPARISON.json`, `STEP03_METHOD_METRICS_EXPLORATORY.csv`, `STEP03_QUOTA_PLANS_EXPLORATORY.csv`, `STEP03_PERIOD_BACKLOG_EXPLORATORY.csv`, `STEP03_FLIGHT_SCHEDULES_EXPLORATORY.csv`.

**Buoc tiep theo:** Codex audit ket qua, hop nhat vao local 95-test, va de xuat E2 lech nhu cau **trước khi** khoa bang so lieu GVHD. Khong sua S06.
