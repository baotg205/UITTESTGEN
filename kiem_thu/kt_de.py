"""540 đề: 3 mức x 6 cỡ đề x 6 trạng thái năng lực x 5 hạt giống. Trạng thái năng lực là giả định để thử, không phải số liệu đo.
Mỗi đề phải đủ câu, không có hai câu cùng nhóm tương đương, không có câu bị cấm, đủ 8 chủ đề, đúng tỉ lệ độ khó hoặc có cảnh báo L15."""
import time
from collections import Counter
import chung; chung.dung_ban_sao()
from app import csdl, hocvien
from app.sinhde import CSDL, MUC, SOCAU, TILE, sinh_de
csdl.khoi_dong(); ALL = [f'CD{i}' for i in range(1, 9)]
nl = lambda **k: dict(ten='giả định', ket_qua=k)
NANG_LUC = {'chưa có dữ liệu': None, '2 yếu, 2 vững': nl(CD3=(1, 4), CD7=(1, 4), CD4=(2, 4), CD6=(2, 4), CD8=(2, 4), CD5=(3, 4), CD1=(4, 4), CD2=(4, 4)),
    'yếu cả 8': nl(**{c: (1, 4) for c in ALL}), 'vững cả 8': nl(**{c: (4, 4) for c in ALL}), 'yếu CD1, CD5': nl(**{**{c: (3, 4) for c in ALL}, 'CD1': (1, 4), 'CD5': (1, 4)}),
    'đã làm 100 câu': dict(ten='giả định', ket_qua={}, da_lam=sorted(m for m in CSDL if not CSDL[m]['ngoai'])[:100])}

def kiem(r):
    loi = []; de = [d[0] for d in r['de']]; K = r['K']; muc = Counter(next(f[2] for f in K.vt['Loai', 0, q]) for q in de)
    if len(de) != r['N'] or len(set(de)) != len(de): loi.append('thiếu câu hoặc lặp câu')
    if len({CSDL[q]['nh'] for q in de}) != len(de): loi.append('hai câu cùng nhóm')
    if any(('KhongVaoDe', q) in K for q in de): loi.append('có câu bị cấm')
    if any(r['n'].get(c, 0) < 1 for c in ALL): loi.append('có chủ đề không câu nào')
    if any(muc[m] != r['yc'][m] for m in MUC) and not any(x[0] == 'L15' for x in r['NK']): loi.append('lệch tỉ lệ độ khó mà không cảnh báo')
    return loi

so = sai = 0; lau = 0
for muc in TILE:
    for N in (10, 30, 40, 46, 60, 100):
        for ten, sv in NANG_LUC.items():
            for hat in range(5):
                t = time.time(); r = sinh_de(N, muc, sv=sv, hat=hat); lau = max(lau, time.time()-t); so += 1; loi = kiem(r)
                if loi: sai += 1; print('SAI', muc, N, ten, hat, loi)
print(f'{so-sai}/{so} đề đạt, chọn từ {sum(n for c, n in SOCAU.items() if c in ALL) - sum(c["ngoai"] for c in CSDL.values() if c["cd"] in ALL)} câu, đề chậm nhất {lau:.2f} giây')

dem = Counter(tuple(sinh_de(30, 'Trung bình', ALL, hocvien.cho_sinh_de(1), h)['n'][c] for c in ALL) for h in range(100))
print('Sinh viên MÔ PHỎNG 1, 100 lần sinh đề 30 câu, số câu CD1 đến CD8:', dict(dem)); assert dem == {(2, 4, 2, 2, 8, 2, 8, 2): 100}
r = sinh_de(10, 'Khó', ['CD1', 'CD2'], None, 1); from app.giaithich import canh_bao
print('Đề Khó 10 câu chỉ gồm CD1, CD2:', len([c for c in canh_bao(r) if c['loai'] == 'L15']), 'cảnh báo L15')
raise SystemExit(sai > 0)
