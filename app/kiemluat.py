"""Kiểm tra tập luật bằng bao đóng: luật thừa, điều kiện thừa, mâu thuẫn, vòng lặp, phủ kín."""
import itertools
from . import suydien as S
from .suydien import SO, THAMSO, Known, suy_dien

def _gan(r):
    """Gán giá trị cụ thể cho biến so sánh sao cho mọi điều kiện so sánh đều thỏa."""
    vs = sorted({x for c in r['gt'] if c[0] in SO for x in c[1:] if isinstance(x, str) and x[0] == '?'})
    for t in itertools.product([0, 1, 2, 3, 4, 5, .1, .4, .6, .9], repeat=len(vs)):
        b = dict(zip(vs, t))
        if all(SO[c[0]](S._gt(c[1], b), S._gt(c[2], b)) for c in r['gt'] if c[0] in SO): return b
def _the(c, b): return tuple([c[0]]+[(b[x] if x in b else 'c'+x[1:]) if isinstance(x, str) and x[0] == '?' else x for x in c[1:]])
def bao_dong(sk, luat):
    K = Known(); [K.them(s) for s in sk]; cu = S.RULES; S.RULES = luat
    try: suy_dien(K, set('ABCDEF') | {'D2'}, [])
    finally: S.RULES = cu
    return set(K.f)

def kiem_tra():
    R = S.RULES; thua, rut, vong, sai_loai, sai_nl, mau_thuan = [], [], [], 0, 0, 0
    for r in R:
        b = _gan(r); dk = [c for c in r['gt'] if c[0] not in SO]; X = [_the(c, b) for c in dk]; Y = [_the(c, b) for c in r['kl']]; con = [x for x in R if x is not r]
        if set(Y) <= bao_dong(X, con): thua.append(r['ma'])
        for a in X:
            if a in bao_dong([x for x in X if x != a], con): rut.append(r['ma'])
        if set(X) <= bao_dong(Y, R): vong.append(r['ma'])
    for i in range(0, 1001): sai_loai += len([f for f in bao_dong([('DoKho', 'q', i/1000)], R) if f[0] == 'Loai']) != 1
    for n in range(21):
        for d in range(n+1):
            K = bao_dong([('SoDaLam', 's', 'X', n)]+([('TiLeDung', 's', 'X', d/n)] if n else []), R); t = {f[0] for f in K}
            sai_nl += len([f for f in K if f[0] == 'NangLuc']) != 1
            mau_thuan += {'TangTanSuat', 'GiamTanSuat'} <= t or {'UuTienDe', 'UuTienKho'} <= t
    noi = lambda ds: 'Không có' if not ds else ', '.join(ds)
    return [dict(ten='Luật thừa', cach='kl(r) ⊆ bao đóng của gt(r) trên các luật còn lại', kq=noi(thua), dat=not thua),
            dict(ten='Điều kiện thừa', cach='bỏ từng sự kiện ở vế trái rồi so bao đóng', kq=noi(rut), dat=not rut),
            dict(ten='Vòng lặp', cach='gt(r) xuất hiện trong bao đóng của kl(r)', kq=noi(vong), dat=not vong),
            dict(ten='Mâu thuẫn', cach='bao đóng chứa hai kết luận loại trừ nhau, thử 231 kết quả làm bài', kq='Không có' if not mau_thuan else f'{mau_thuan} trường hợp', dat=not mau_thuan),
            dict(ten='Phủ kín độ khó', cach='1.001 giá trị từ 0 đến 1, mỗi giá trị khớp đúng một luật L01-L03', kq='Đạt' if not sai_loai else f'{sai_loai} giá trị sai', dat=not sai_loai),
            dict(ten='Phủ kín năng lực', cach='mọi kết quả từ 0 đến 20 câu khớp đúng một luật L08-L11', kq='Đạt' if not sai_nl else f'{sai_nl} kết quả sai', dat=not sai_nl)]
