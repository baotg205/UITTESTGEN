"""Phần giải thích: đi ngược từ sự kiện về giả thiết, bỏ các bước thừa.
Trả lời ba câu hỏi: vì sao chọn câu này, vì sao chủ đề này có chừng đó câu, vì sao câu này không có trong đề."""
from .suydien import RULES, THAMSO, SO, truy_nguoc
from .sinhde import CSDL
LUAT = {r['ma']: r for r in RULES}
TEN = {}     # mã chủ đề, kiến thức -> tên, nạp từ CSDL khi khởi động
CO_GIA_TRI = {'DoKho', 'SoCau', 'SoDaLam', 'TiLeDung', 'NangLuc', 'Loai', 'Nguon'}

def so_vn(x): return (f'{x:.3f}'.rstrip('0').rstrip('.') if isinstance(x, float) else str(x)).replace('.', ',') if isinstance(x, (int, float)) else x
def ten(x): return f'{x} {TEN[x]}' if x in TEN else x
def su_kien(sk):
    """Viết sự kiện theo ký hiệu của tập luật: DoKho(q) = 0,4; NangLuc(sv, CD7) = yếu."""
    ten_sk, *ds = sk
    if ten_sk in CO_GIA_TRI:
        gt = f'{ds[-1]*100:.0f}%' if ten_sk == 'TiLeDung' else so_vn(ds[-1])
        return f"{ten_sk}({', '.join(map(str, ds[:-1]))}) = {gt}"
    return f"{ten_sk}({', '.join(map(str, ds))})"

def buoc(K, ma, sk):
    """Một bước suy diễn: mã luật, câu giải thích, giả thiết đã khớp, kết luận."""
    _, gt, b = K.f[sk]
    v = {k[1:]: x for k, x in b.items()}; v.update(THAMSO)
    if 't' in v and 'n' in v: v['dung'] = round(v['t']*v['n'])
    v = {k: ten(x) if k in ('X', 'Y') else so_vn(x) for k, x in v.items()}
    return dict(ma=ma, cau=LUAT[ma]['giai_thich'].format(**v), gt=[su_kien(g) for g in gt], kl=su_kien(sk))

def chuoi(K, *dich):
    """Các bước dẫn tới các sự kiện đích, theo thứ tự suy ra, không lặp lại câu."""
    ds = []
    for sk in dich:
        if sk in K:
            for b in truy_nguoc(K, sk):
                if b not in ds: ds.append(b)
    kq = []
    for b in ds:
        x = buoc(K, *b)
        if all(y['cau'] != x['cau'] for y in kq): kq.append(x)
    return kq

def loai(K, q): return next(f[2] for f in K.vt['Loai', 0, q])

def vi_sao_chon(r, q):
    K = r['K']; _, X, mt, mm = next(d for d in r['de'] if d[0] == q); kt = CSDL[q]['kt']
    dich = [('Loai', q, loai(K, q))]
    if ('TangTanSuat', kt) in K: dich.append(('TangTanSuat', kt))
    dich += [('TangTanSuat', X), ('GiamTanSuat', X), ('UuTienDe', X), ('UuTienKho', X)]
    if mt != mm: dich.append(('LayGanMoc', X, mm))
    nhlam = {CSDL[f[1]]['nh'] for f in K.lay('XepSau')}
    if ('XepSau', q) in K: dich.append(('XepSau', q)); moi = 'Bạn đã làm câu này ở lần trước, dùng lại vì không còn câu mới phù hợp hơn.'
    elif CSDL[q]['nh'] in nhlam: moi = 'Bạn chưa làm câu này, nhưng đã làm một câu cùng nhóm tương đương.'
    else: moi = 'Đây là câu mới, chưa có trong lịch sử làm bài.'
    return dict(buoc=chuoi(K, *dich), them=[
        f"Đề cần {r['yc'][mm]} câu {mm}, câu này lấp một chỗ trong chỉ tiêu đó" + (f' (là câu {mt} thay cho câu {mm}).' if mt != mm else '.'),
        f"{ten(X)} được chia {r['n'][X]}/{r['N']} câu của đề.", moi,
        f'Không luật nào suy ra KhongVaoDe({q}) hoặc BoQua({q}) trước khi chọn.'])

def vi_sao_chu_de(r, X):
    K = r['K']; w = 2 if ('TangTanSuat', X) in K else .5 if ('GiamTanSuat', X) in K else 1
    n0, n = r['n0'].get(X, 0), r['n'].get(X, 0); them = [f'Trọng số của chủ đề là {so_vn(float(w))}, chia theo tỉ lệ được {n0} câu.']
    if n != n0: them.append(f'Sau đó đổi thành {n} câu, vì phải chuyển chỗ giữa các chủ đề để đủ câu theo mức độ khó.')
    b = chuoi(K, ('TangTanSuat', X), ('GiamTanSuat', X))
    if not b:
        nl = [f for f in K.lay('NangLuc') if f[2] == X]
        b = chuoi(K, *nl)
        if not nl: them.append('Chưa có dữ liệu làm bài nên không luật nào tăng hay giảm tần suất chủ đề này.')
    return dict(buoc=b, them=them)

def vi_sao_loai(r):
    """{mã câu: các bước} cho mọi câu bị luật chặn. Câu không có ở đây thì chưa được chọn đến."""
    K = r['K']; chon = {d[0] for d in r['de']}
    return {f[1]: chuoi(K, *[(t, f[1]) for t in ('KhongVaoDe', 'BoQua')]) for t in ('KhongVaoDe', 'BoQua') for f in K.lay(t) if f[1] not in chon}

def canh_bao(r):
    """Đổi nhật ký của thuật giải thành câu cảnh báo cho người ra đề."""
    ds = []; l15 = {}; doi = 0
    for x in r['NK']:
        if x[0] == 'bo_chu_de': ds.append(dict(loai='chủ đề', cau=f'{ten(x[1])} không có câu nào được phép vào đề nên bị bỏ khỏi đề.'))
        elif x[0] == 'giam_so_cau': ds.append(dict(loai='số câu', cau=f'Chỉ đủ {x[2]} câu không trùng ý, nên đề giảm từ {x[1]} xuống {x[2]} câu.'))
        elif x[0] == 'L15': l15.setdefault((x[2], x[3]), []).append(x[1])
        elif x[0] == 'khong_du': ds.append(dict(loai='thiếu câu', cau=f'Còn thiếu {x[2]} câu mức {x[1]} mà không có câu thay.'))
        elif x[0] == 'doi_chu_de': doi += 1
    for (mm, mt), X in l15.items():
        ds.append(dict(loai='L15', cau=f"Thiếu {len(X)} câu {mm}, đã thay bằng câu {mt} có độ khó gần nhất (ở {', '.join(sorted(set(X)))})."))
    if doi: ds.append(dict(loai='đổi chủ đề', cau=f'Đã chuyển {doi} chỗ giữa các chủ đề để đủ câu theo mức độ khó.'))
    return ds
