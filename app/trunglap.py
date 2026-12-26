"""Bước kiểm tra trùng lặp: độ tương tự cosine trên TF-IDF của từ đơn và từ đôi (nội dung, dữ liệu kèm, lựa chọn)."""
import math, re
from collections import Counter
NGUONG_NGHI = 0.50    # đo trên CSDL: 23/25 cặp câu trùng đã biết vượt mức này, chỉ 31/33.991 cặp khác nhóm vượt
NGUONG_TRUNG = 0.90   # không cặp khác nhóm nào vượt mức này, xem là trùng và không cho duyệt

def tach(s):
    w = re.findall(r'\w+', (s or '').lower())
    return w + [a+' '+b for a, b in zip(w, w[1:])]
def van_ban(c):
    lc = c['lua_chon'].values() if isinstance(c['lua_chon'], dict) else []
    return ' '.join([c['noi_dung'] or '', c.get('du_lieu_kem') or '', *sorted(lc)])

class ChiMuc:
    def __init__(s, ds):
        """ds: các câu {ma, noi_dung, du_lieu_kem, lua_chon}."""
        s.ds = ds; tf = [Counter(tach(van_ban(c))) for c in ds]; df = Counter(w for t in tf for w in t); s.N = len(ds)
        s.idf = lambda w: math.log((s.N+1)/(df.get(w, 0)+1))+1
        s.v = [s._chuan(t) for t in tf]
    def _chuan(s, t):
        v = {w: (1+math.log(n))*s.idf(w) for w, n in t.items()}; d = math.sqrt(sum(x*x for x in v.values())) or 1
        return {w: x/d for w, x in v.items()}
    def gan_nhat(s, c, k=3, bo=()):
        v = s._chuan(Counter(tach(van_ban(c))))
        kq = [(sum(x*u.get(w, 0) for w, x in v.items()), d['ma']) for u, d in zip(s.v, s.ds) if d['ma'] != c.get('ma') and d['ma'] not in bo]
        return [(round(a, 3), m) for a, m in sorted(kq, reverse=True)[:k]]
