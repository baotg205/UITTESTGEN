"""Chấm điểm, đánh giá năng lực (L08-L11) và gợi ý ôn tập (L19)."""
import json, re
from collections import defaultdict
from . import csdl
from .csdl import hoi, mot, ghi, ghi_nhieu, bay_gio
from .giaithich import chuoi, loai, so_vn, ten
from .sinhde import CSDL, lien_quan
from .suydien import Known, suy_dien, THAMSO

def thong_ke(sv, bai=None):
    """Số liệu cộng dồn qua các lần thi: {X: (đúng, đã làm)} cho cả chủ đề và kiến thức. Có bai thì chỉ tính trên bài đó."""
    d = defaultdict(lambda: [0, 0])
    for r in hoi('SELECT c.chu_de, c.kien_thuc, t.dung FROM tra_loi t JOIN bai_lam b ON b.id=t.bai JOIN cau_hoi c ON c.ma=t.ma WHERE ' + ('b.id=?' if bai else 'b.sv=?'), bai or sv):
        for X in (r['chu_de'], r['kien_thuc']): d[X][0] += r['dung']; d[X][1] += 1
    return {X: tuple(v) for X, v in d.items()}

def cho_sinh_de(sv):
    """Trạng thái sinh viên theo dạng thuật giải sinh đề cần."""
    if not sv: return None
    lam = [r['ma'] for r in hoi('SELECT DISTINCT t.ma FROM tra_loi t JOIN bai_lam b ON b.id=t.bai WHERE b.sv=? ORDER BY t.ma', sv)]
    return dict(ten='sv', ket_qua=thong_ke(sv), da_lam=[q for q in lam if q in CSDL])

def nap_nang_luc(kq):
    K = Known()
    for X, (dung, lam) in kq.items():
        K.them(('SoDaLam', 'sv', X, lam))
        if lam: K.them(('TiLeDung', 'sv', X, round(dung/lam, 4)))
    S = []; suy_dien(K, ('C',), S); suy_dien(K, ('D',), S)
    return K, S
def muc_nang_luc(K, X): return next((f[3] for f in K.vt.get(('NangLuc', 1, X), [])), 'chưa đủ dữ liệu')

def theo_chu_de(kq, K):
    cd = []
    for r in hoi("SELECT * FROM chu_de WHERE ma<>'CD9' ORDER BY ma"):
        dung, lam = kq.get(r['ma'], (0, 0)); nl = muc_nang_luc(K, r['ma'])
        if lam: b = chuoi(K, *K.vt.get(('NangLuc', 1, r['ma']), []))
        else: b = []
        cd.append(dict(ma=r['ma'], ten=r['ten'], dung=dung, lam=lam, nang_luc=nl, buoc=b, tac_dong=chuoi(K, ('TangTanSuat', r['ma']), ('GiamTanSuat', r['ma']))[-1:],
            kien_thuc=[dict(ma=k['ma'], ten=k['ten'], dung=kq[k['ma']][0], lam=kq[k['ma']][1], nang_luc=muc_nang_luc(K, k['ma']))
                       for k in hoi('SELECT * FROM kien_thuc WHERE chu_de=? ORDER BY rowid', r['ma']) if k['ma'] in kq]))
    return cd

def nang_luc_bai(bai):
    """Bài làm thử, không thuộc sinh viên nào: chạy L08-L11 và L19 trên riêng bài đó, không cộng dồn."""
    kq = thong_ke(None, bai); K, _ = nap_nang_luc(kq)
    return dict(chu_de=theo_chu_de(kq, K), goi_y=goi_y(None, kq, K, bai))

def nang_luc(sv):
    kq = thong_ke(sv); K, S = nap_nang_luc(kq); cd = theo_chu_de(kq, K)
    bai = hoi("""SELECT b.id, b.de, b.diem, b.so_dung, b.so_cau, b.nop_luc, b.thoi_gian_lam, d.muc, d.thoi_gian FROM bai_lam b JOIN de_thi d ON d.id=b.de WHERE b.sv=? ORDER BY b.id""", sv)
    return dict(sinh_vien=mot('SELECT * FROM sinh_vien WHERE id=?', sv), chu_de=cd, bai=bai, theo_muc=theo_muc(sv), goi_y=goi_y(sv, kq, K))

def theo_muc(sv=None, bai=None):
    d = {m: [0, 0] for m in ('dễ', 'trung bình', 'khó')}
    dk = 'b.sv=?' if bai is None else 'b.id=?'
    for r in hoi(f'SELECT c.do_kho, t.dung FROM tra_loi t JOIN bai_lam b ON b.id=t.bai JOIN cau_hoi c ON c.ma=t.ma WHERE {dk}', sv if bai is None else bai):
        m = 'khó' if r['do_kho'] > THAMSO['kho'] else 'dễ' if r['do_kho'] < THAMSO['de'] else 'trung bình'
        d[m][0] += r['dung']; d[m][1] += 1
    return [dict(muc=m, dung=v[0], lam=v[1]) for m, v in d.items()]

def goi_y(sv, kq, K, bai=None):
    """L19: IF NangLuc(sv, X) = yếu AND LienQuan(X, Y) THEN GoiYOn(sv, Y). X là chủ đề hoặc kiến thức yếu."""
    vung = {X[2:] for X in kq if X.startswith('KT') and muc_nang_luc(K, X) == 'vững'}
    sai = defaultdict(set); trang = defaultdict(list)
    for r in hoi(f"""SELECT DISTINCT c.kien_thuc, c.chu_de, c.slide FROM tra_loi t JOIN bai_lam b ON b.id=t.bai JOIN cau_hoi c ON c.ma=t.ma
                    WHERE {'b.id' if bai else 'b.sv'}=? AND t.dung=0 ORDER BY c.rowid""", bai or sv):
        sai[r['chu_de']].add(r['kien_thuc'][2:])
        for s in (r['slide'] or '').split('; '):
            if s and s not in trang[r['kien_thuc']]: trang[r['kien_thuc']].append(s)
    yeu = sorted((X for X in kq if muc_nang_luc(K, X) == 'yếu'), key=lambda X: (X[:2], kq[X][0]/kq[X][1], X)); kg = []
    for X in yeu:
        nguon = sai[X] if X.startswith('CD') else {X[2:]}
        lq = lien_quan(nguon, vung)
        for y, _, _ in lq: K.them(('LienQuan', X, 'KT'+y))
        kg.append((X, nguon, lq))
    suy_dien(K, ('F',), [])
    kq_ = []
    for X, nguon, lq in kg:
        on = []
        for y, _, vd in lq:
            Y = 'KT'+y
            l19 = [dict(ma='L19', cau=f'Bạn nên ôn thêm {ten(Y)} vì có liên quan đến {ten(X)}.', gt=[f'NangLuc(sv, {X}) = yếu', f'LienQuan({X}, {Y})'],
                        kl=f'GoiYOn(sv, {Y})')] if ('GoiYOn', 'sv', Y) in K else []
            on.append(dict(ma=Y, ten=ten(Y), lien_ket=vd, buoc=chuoi(K, ('NangLuc', 'sv', X, 'yếu')) + l19,
                           khai_niem=hoi('SELECT ten, dinh_nghia FROM khai_niem WHERE kien_thuc=? LIMIT 2', Y)))
        kq_.append(dict(ma=X, ten=ten(X), dung=kq[X][0], lam=kq[X][1],
            on_lai=[dict(ma='KT'+k, ten=ten('KT'+k), slide=trang['KT'+k][:4]) for k in sorted(nguon)], on_them=on))
    return kq_

def tinh(de, tra_loi):
    """Diem = 10 · số câu đúng / N, làm tròn 2 chữ số. Bỏ trống tính là sai, mỗi câu bằng điểm nhau. Chỉ tính, không ghi."""
    ds = hoi('SELECT t.ma, c.dap_an FROM cau_trong_de t JOIN cau_hoi c ON c.ma=t.ma WHERE t.de=? ORDER BY t.thu_tu', de)
    kq = [(r['ma'], tra_loi.get(r['ma']) or '', int((tra_loi.get(r['ma']) or '') == r['dap_an'])) for r in ds]
    dung = sum(k[2] for k in kq)
    return kq, dung, round(10*dung/len(kq), 2)

def cham(de, tra_loi, thoi_gian_lam=None):
    d = mot('SELECT * FROM de_thi WHERE id=?', de); kq, dung, diem = tinh(de, tra_loi)
    bai = ghi('INSERT INTO bai_lam(de,sv,so_dung,so_cau,diem,thoi_gian_lam,nop_luc) VALUES(?,?,?,?,?,?,?)', de, d['sv'], dung, len(kq), diem, thoi_gian_lam, bay_gio())
    ghi_nhieu('INSERT INTO tra_loi VALUES(?,?,?,?)', [(bai, *k) for k in kq])
    return bai

def ket_qua(bai):
    b = mot('SELECT b.*, d.muc, d.thoi_gian, d.chu_de AS ds_chu_de FROM bai_lam b JOIN de_thi d ON d.id=b.de WHERE b.id=?', bai)
    ds = hoi("""SELECT t.ma, t.tra_loi, t.dung, k.thu_tu, k.muc, c.noi_dung, c.du_lieu_kem, c.hinh, c.lua_chon, c.dap_an, c.loi_giai, c.slide, c.chu_de, c.kien_thuc, c.de_nguon, c.nguon
                FROM tra_loi t JOIN bai_lam b ON b.id=t.bai JOIN cau_trong_de k ON k.de=b.de AND k.ma=t.ma JOIN cau_hoi c ON c.ma=t.ma WHERE t.bai=? ORDER BY k.thu_tu""", bai)
    cd = {}
    for r in ds:
        r['lua_chon'] = json.loads(r['lua_chon']); r['ten_kt'] = ten(r['kien_thuc'])
        x = cd.setdefault(r['chu_de'], dict(ma=r['chu_de'], ten=ten(r['chu_de']), dung=0, lam=0)); x['dung'] += r['dung']; x['lam'] += 1
    return dict(bai=b, cau=ds, chu_de=sorted(cd.values(), key=lambda x: x['ma']), theo_muc=theo_muc(bai=bai), nang_luc=None if b['sv'] else nang_luc_bai(bai))
