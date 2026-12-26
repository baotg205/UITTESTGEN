"""Tạo đề, lưu đề cùng lời giải thích, đọc lại đề."""
import json, random
from collections import Counter
from . import giaithich, hocvien
from .csdl import KHOA, hoi, mot, ghi, ghi_nhieu, bay_gio
from .giaithich import ten
from .sinhde import CSDL, sinh_de, TILE
KHO_TOI_DA = 40

def tao_de(so_cau=30, muc='Trung bình', chu_de=None, sv=None, hat=None):
    chu_de = sorted(chu_de) if chu_de else [f'CD{i}' for i in range(1, 9)]
    hat = random.randrange(1, 10**6) if hat is None else hat
    with KHOA: r = sinh_de(so_cau, muc, chu_de, hocvien.cho_sinh_de(sv), hat)
    if not r['de']: return None, giaithich.canh_bao(r)
    tg = {x['ma']: x['thoi_gian'] for x in hoi('SELECT ma, thoi_gian FROM cau_hoi')}
    ds = sorted(r['de'], key=lambda d: (d[1], CSDL[d[0]]['dk'], d[0]))
    dem = Counter(d[2] for d in ds); X = sorted(r['n'], key=lambda x: x)
    tom_tat = dict(yeu_cau=r['yc'], thuc_te={m: dem[m] for m in r['yc']}, n=r['n'], so_lan=r['lan'])
    luat = Counter(s[0] for s in r['S'])
    de = ghi('INSERT INTO de_thi(sv,so_cau,muc,chu_de,hat,thoi_gian,tom_tat,canh_bao,giai_thich_chu_de,khong_chon,luat_da_dung,tao_luc) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
        sv, r['N'], muc, json.dumps(chu_de), hat, sum(tg[d[0]] for d in ds), *[json.dumps(x, ensure_ascii=False) for x in (tom_tat, giaithich.canh_bao(r),
        {x: giaithich.vi_sao_chu_de(r, x) for x in X}, giaithich.vi_sao_loai(r), dict(sorted(luat.items())))], bay_gio())
    ghi_nhieu('INSERT INTO cau_trong_de VALUES(?,?,?,?,?,?,?)', [(de, i+1, q, x, mt, mm, json.dumps(giaithich.vi_sao_chon(r, q), ensure_ascii=False)) for i, (q, x, mt, mm) in enumerate(ds)])
    return de, None

def doc_de(de, dap_an=False):
    d = mot('SELECT * FROM de_thi WHERE id=?', de)
    if not d: return None
    for k in ('chu_de', 'tom_tat', 'canh_bao', 'giai_thich_chu_de', 'luat_da_dung'): d[k] = json.loads(d[k])
    truoc = mot('SELECT id, tom_tat FROM de_thi WHERE sv=? AND id<? ORDER BY id DESC LIMIT 1', d['sv'], de) if d['sv'] else None
    d['de_truoc'] = dict(id=truoc['id'], n=json.loads(truoc['tom_tat'])['n']) if truoc else None
    d.pop('khong_chon'); d['sinh_vien'] = mot('SELECT * FROM sinh_vien WHERE id=?', d['sv']) if d['sv'] else None
    d['cau'] = hoi("""SELECT t.thu_tu, t.ma, t.chu_de, t.muc, t.muc_yeu_cau, t.giai_thich, c.noi_dung, c.du_lieu_kem, c.hinh, c.lua_chon, c.dap_an, c.loi_giai, c.kien_thuc,
        c.dang, c.do_kho, c.thoi_gian, c.de_nguon, c.nguon, c.slide FROM cau_trong_de t JOIN cau_hoi c ON c.ma=t.ma WHERE t.de=? ORDER BY t.thu_tu""", de)
    for c in d['cau']:
        c['lua_chon'] = json.loads(c['lua_chon']); c['giai_thich'] = json.loads(c['giai_thich']); c['ten_kt'] = ten(c['kien_thuc'])
        if not dap_an: c.pop('dap_an'); c.pop('loi_giai')
    d['bai'] = hoi('SELECT id, diem, nop_luc FROM bai_lam WHERE de=? ORDER BY id', de)
    return d

def vi_sao_khong(de, ma):
    """Vì sao câu này không có trong đề?"""
    d = mot('SELECT khong_chon FROM de_thi WHERE id=?', de); c = mot('SELECT ma, noi_dung, trang_thai_cau, ghi_chu, chu_de FROM cau_hoi WHERE ma=?', ma)
    if not d or not c: return None
    if mot('SELECT 1 FROM cau_trong_de WHERE de=? AND ma=?', de, ma): return dict(cau=c, trong_de=True, buoc=[], them=['Câu này có trong đề.'])
    b = json.loads(d['khong_chon']).get(ma)
    if b: return dict(cau=c, buoc=b, them=[])
    if c['trang_thai_cau'] in ('trùng', 'thiếu dữ kiện', 'loại'):
        return dict(cau=c, buoc=[], them=[f"Câu có trạng thái \"{c['trang_thai_cau']}\" nên không được nạp vào bộ suy diễn. {c['ghi_chu'] or ''}".strip()])
    cd = json.loads(mot('SELECT chu_de FROM de_thi WHERE id=?', de)['chu_de'])
    if c['chu_de'] not in cd: return dict(cau=c, buoc=[], them=[f"Đề này không gồm {ten(c['chu_de'])}."])
    return dict(cau=c, buoc=[], them=['Không luật nào chặn câu này. Câu chưa được chọn đến vì đề đã đủ câu ở mức độ khó và chủ đề tương ứng.'])
