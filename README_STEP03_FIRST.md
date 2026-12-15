# TSN_SIM - Buoc 3 (BAO CAO THU NGHIEM, chua phai ket qua nghien cuu chinh thuc)

Ban nay giu nguyen TSN_SIM R3 v1 duoc dong goi truoc do, **chi them** cac file cho phan bo ATR72 can doi va 3 phien ban doi chung (2 phien ban Need co nhan khac nhau).

- Tai lieu can doc: `docs/STEP03_METHOD_DECISIONS.md`.
- Chi phi moi: `data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv`.
- Hop dong moi: `config/research_contract_v2_BALANCED_REVIEW.json`.
- Bao cao test va thu nghiem: `docs/STEP03_TRIAL_QA.md`.
- Ket qua: `results/step03_exploratory/`.
- Huong dan Codex: `docs/CODEX_PROMPT_STEP03_REVIEW.txt`.

Chay tu thu muc TSN_SIM:

```powershell
python -B tests/validate_inputs.py --root .
python -B -m unittest discover -s tests -p 'test_*.py' -q
python -B -m tsn_sim.research_step03 --root .
```

**Quan trong:** FULL ZIP dua tren snapshot truoc luc Codex tren may ban nang tu 86 -> 95 test; do do KHONG ghi de local snapshot 95. Neu muon giu local, trich **PATCH ONLY** va kiem tra thay doi (patch chi co file moi, khong de len code cu). S06 khong la mot phan cua du an TSN_SIM.
