# TSN_SIM - HOP DONG TRIEN KHAI R2/R3 VA DOI CHUNG BUOC 3

**Ngay:** 26/10/2026. **Trang thai:** THU NGHIEM KY THUAT / CHUA PHAI KET QUA NGHIEN CUU CHINH THUC.

**Paper goc:** Huang et al. (2019), *Generalized Method of Modeling Minute-in-Trail Strategy for Air Traffic Flow Management*, DOI: https://doi.org/10.1155/2019/6059608. Xem ban PDF cua bai bao tai `references/Huang_et_al_2019.pdf`, dac biet Muc 3, 4 va **Muc 6.2, trang in so 9**.

## 1. Cac quyet dinh da ap dung

- **R1:** Giu nguyen 144 `a_f` o `data/flights_E1_timing_provisional_144.csv` (du lieu tong hop duoc chap nhan cho ca chinh). Khong thay doi ID, group, gate, nhu cau hay nang luc.
- **R2:** 128 A320 + 16 ATR72, phan bo theo G1..G5 = **(4,3,3,3,3) ATR72**, moi ky nhu cau co **2 ATR72 va 16 A320**. Thuat toan chon ID la **chi tiet mo phong**: ma hoa cap nhom cho tung ky, sau do luan phien vi tri chuyến theo `(requested_min, flight_id)`. So lieu khong phai khai thac thuc te.
- **R2 - chi phi:** A320 dung proxy kinh te `M` cua Bang 3 Huang: 2916/h + 150 nguoi * 50/h = **10416 don vi/h**; ATR72 dung proxy kinh te `L`: 208/h + 30 * 50/h = **1708 don vi/h**. **ATR72 KHONG phai wake-category Light; ca A320 va ATR72 thuoc Medium trong he phan loai nhiễu dong thong thuong.**
- **R3:** `F_ctl_proxy_TS N` co dinh **113 ID** truoc toi uu, gom 108 chuyen yeu cau tu phut 120 tro di va 5 chuyen `TSNF032...TSNF036` ton tu truoc theo lich tham chieu nang luc binh thuong. `Cost_ctl` dung de tinh J; `Cost_all` cho du 144 chuyen chi de bao cao. **Khong xung la `F_ctl` dong hoan toan cua Huang.**
- **R4:** `L` theo Eq. (12) cho hai ky suy giam va buoc vao ky phuc hoi dau: `sum_g[(q4-q3)^2+(K_g-q4)^2]`. Khong cong buoc truoc suy giam.
- **R5:** `J = Cost_ctl + L`, alpha=beta=1 cho ca chinh; nhay beta can tach rieng.
- **R6:** khong sua cong thuc, quy uoc TSN `(q<=K)`, tach MIT Eq (5) voi slot Eq (8), va ghi ro bien 'admission delay' KHONG phai CTOT that.

## 2. Hai baseline Huang va van de lam tron so nguyen

Muc 6.2 cua Huang (trang in 9) viet:

- **Rate-based**: `lambda_j = C_w_j / C_normal`, va `K_w^(i,j) = lambda_j * K_normal_i`. Trong TSN: `lambda=12/23`; K=(5,5,5,4,4). Ket qua thuc se co phan le. **Paper khong cho mot quy tac Hamilton ro rang**. TSN su dung `floor` roi phan bo ghe con lai theo phan du lon nhat; neu bang nhau, uu tien ten nhom tang dan. Muc dich la ra quota nguyen, khong vuot C=12 va K_i.
- **Need-based - bieu thuc in trong paper**: `beta_i,j = demand_i,j / sum demand_j`, va **bieu thuc in** `K_w^(i,j) = beta_i,j * K_normal_i`. Voi TSN D=(4,4,4,3,3), gia tri lien tuc cho ra (1.111,1.111,1.111,0.667,0.667). Neu lam tron nearest-half-up doc lap, quota = **(1,1,1,1,1)**, tong **5/12**, bo trong 7 slot. **Paper khong quy dinh cach lam tron, day chi la phien ban CHAN DOAN cong thuc in**. Khong duoc tinh la baseline cong bang da nghiem thu.
- **Need-based* - ban chuyen the TSN**: `K_w^(i,j) = beta_i,j * C_w_j` (thay **K_normal_i** bang **C_w_j**), dung Hamilton, ap dung gioi han nhom. Tren E1, quota = **(3,3,2,2,2)**. **Day KHONG PHAI bieu thuc in trong paper, phai co chu thich `TSN adaptation`.**

**He qua:** Nhu cau E1 can doi cung K=(5,5,5,4,4) nen Rate-based va Need-based* TSN cho **cung quota o ca hai ky suy giam**. Khong duoc bien ket qua bi trung nhau thanh 'hai phuong phap doi chung doc lap co hieu qua khac nhau'. Can thiet ke E2 nhu cau lech de phan biet cac heuristic truoc khi bao cao chinh thuc.

## 3. Cac nguyen tac so sanh

1. Bốn phuong an `EMIT_HUANG_THREE_STAGE_RESTRICTED`, `RATE_HUANG_INTEGERIZED`, `NEED_SECTOR_SHARE_TSN_STAR`, `NEED_PAPER_LITERAL_ROUNDING_DIAGNOSTIC` dung **cung 144 a_f**, cung chi phi V2, cohort 113, `schedule()` va 12 ky. Khong duoc su dung E0 slot-aligned de so sanh.
2. Giữ nang luc sector 23 normal, 12 giam o ky 3-4, gioi han G1..G5 = 5,5,5,4,4; G4+G5<=8 la rang buoc du khi 4+4=8.
3. Thoi gian duoc tiep nhan la **abstract research gate**, khong phai khang dinh phan cach ATS/tinh dung CTOT.
4. Ket qua duoc gan nhan `ENGINEERING_PRELIMINARY_NOT_FINAL_HUANG_METHOD_COMPARISON`. Khong ket luan dinh luong chinh thuc truoc khi phe duyet **cach hieu Need-based** va kiem tra E2.
5. Neu co chuyen khong xong truoc phut 720 thi `Cost` va TD day du la `null`, khong coi nhu bang 0.
6. Thu nghiem Huan E-MIT 3 pha **chi toi uu trong tap ung vien voi tong quota pha 1**, khong tuyen bo toi uu toan cuc ham muc tieu (6).

## 4. Thay doi ma nguon

Khong sua `tsn_sim/emit.py`, `tsn_sim/scheduler.py`, `tsn_sim/research_trial.py`, cac file dau vao khoa, hay S06.

Them:
- `data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv` (144 chuyen, ban phan bo R2 moi)
- `config/research_contract_v2_BALANCED_REVIEW.json` (quyet dinh R1-R6, tham chieu file chi phi moi va quy tac doi chung)
- `scripts/generate_balanced_cost.py` (tao lai bang R2 co the kiem tra)
- `tsn_sim/baselines.py` (02 baseline + 01 bien the chan doan)
- `tsn_sim/research_step03.py` (chay E1 chung, tinh Cost hai lop, TD, L, J, quota va backlog; xuat JSON/CSV)
- `tests/test_step03_provisional.py` (test rang buoc, phan bo, khoa dau vao va so sanh)
- `results/step03_exploratory/` (ket qua THAM DO)

## 5. Nhung viec can duyet truoc khi khoa ket qua cho GVHD

1. **Can doi chieu lai Need-based** voi tac gia/paper va de xuat quy tac lam tron; chon mot phien ban cho bao cao chinh thuc, ghi ten khong nham lan.
2. Thuc hien E2 nhu cau lech voi cau truc input cung nguyen tac (khong thay doi du lieu E1 goc).
3. Kiem chung chinh sach F_ctl proxy 113 so voi dinh nghia thoi gian dieu tiet `T_fc=T_imb+T_rec` cua Huang, gia dinh no fixed la mot chuyen the TSN.
4. Ve do thi phan bo quota, cost, L, backlog va phan tich muc 0/qua lech quota; **khong tu dong them rang buoc cong bang** neu muon trung thanh voi paper.
5. Neu phat trien tiep tren Codex local ban 95 test, can merge ban PATCH va chay lai tat ca test, khong ghi de cac sua loi local.
