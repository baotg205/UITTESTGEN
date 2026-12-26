"""Bộ suy diễn tiến trên tập luật JSON trong dulieu/luat.json.
Sự kiện là tuple (tên, đối số...). Biến bắt đầu bằng '?', tham số bắt đầu bằng '@'."""
import json
from collections import defaultdict
from pathlib import Path
GOC=Path(__file__).resolve().parent.parent
SO={'>':lambda a,b:a>b,'<':lambda a,b:a<b,'>=':lambda a,b:a>=b,'<=':lambda a,b:a<=b}
LUAT=json.loads((GOC/'dulieu'/'luat.json').read_text(encoding='utf-8')); THAMSO=LUAT['tham_so']; RULES=LUAT['luat']
class Known:
    def __init__(s): s.f={}; s.idx=defaultdict(list); s.vt=defaultdict(list)
    def them(s,sk,nguon=None):
        if sk in s.f: return False
        s.f[sk]=nguon; s.idx[sk[0]].append(sk)
        for i,a in enumerate(sk[1:]): s.vt[sk[0],i,a].append(sk)
        return True
    def __contains__(s,sk): return sk in s.f
    def lay(s,ten): return s.idx.get(ten,[])
def _gt(x,b): return THAMSO[x[1:]] if isinstance(x,str) and x[0]=='@' else b.get(x,x) if isinstance(x,str) and x[0]=='?' else x
def khop(K,gt,b,dung):
    if not gt: yield b,dung; return
    c,*con=gt
    if c[0] in SO:
        if SO[c[0]](_gt(c[1],b),_gt(c[2],b)): yield from khop(K,con,b,dung)
        return
    ds=K.lay(c[0])
    for i,x in enumerate(c[1:]):
        v=_gt(x,b)
        if not(isinstance(v,str) and v[:1]=='?'):
            e=K.vt.get((c[0],i,v),[])
            if len(e)<len(ds): ds=e
    for sk in list(ds):
        b2=dict(b); ok=len(sk)==len(c)
        for x,a in zip(c[1:],sk[1:]):
            v=_gt(x,b2)
            if isinstance(v,str) and v[:1]=='?': b2[v]=a
            elif v!=a: ok=False; break
        if ok: yield from khop(K,con,b2,dung+[sk])
def suy_dien(K,nhom,Solution):
    """Dừng khi không còn sự kiện mới (đạt bao đóng). Luật nhiều điều kiện hơn được xét trước. Solution giữ các bước suy diễn."""
    R=sorted((r for r in RULES if r['nhom'] in nhom),key=lambda r:(-len(r['gt']),r['ma']))
    moi=True
    while moi:
        moi=False
        for r in R:
            for b,dung in list(khop(K,r['gt'],{},[])):
                kl=[tuple(_gt(x,b) if i else x for i,x in enumerate(c)) for c in r['kl']]
                them=[k for k in kl if K.them(k,(r['ma'],dung,b))]
                if them: moi=True; Solution.append((r['ma'],dung,them))
def truy_nguoc(K,sk,da=None):
    """Các bước luật dẫn tới sự kiện sk, theo thứ tự, bỏ các bước không liên quan."""
    da=da if da is not None else []
    n=K.f.get(sk)
    if n:
        for g in n[1]: truy_nguoc(K,g,da)
        if (n[0],sk) not in da: da.append((n[0],sk))
    return da
