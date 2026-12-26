"""Cơ sở tri thức và dữ liệu trên SQLite."""
import csv, json, shutil, sqlite3, threading
from datetime import datetime
from pathlib import Path
from . import sinhde
from .quanhe import R as QUAN_HE
from .suydien import GOC

DULIEU = GOC/'dulieu'
FILE_CSDL = GOC/'dulieu'/'cstt.db'
KHOA = threading.RLock()

CHUONG = {'CD1': '1', 'CD2': '2', 'CD3': '3', 'CD4': '4.1, 4.2, 4.3', 'CD5': '5.1, 5.2, 5.3', 'CD6': '6', 'CD7': '7', 'CD8': '8', 'CD9': '9'}
KT_CHUA_CO_CAU = {'KT1.4': 'Hoạt động bên trong máy tính và ngắt', 'KT1.8': 'Chế độ hoạt động và timer'}
DANG = {'D1': 'Khái niệm, nhận biết', 'D2': 'Phát biểu đúng/sai', 'D3': 'Tính toán', 'D4': 'Đọc code', 'D5': 'Tổ hợp mệnh đề', 'D6': 'Đọc hình, đồ thị'}

LUOC_DO = """
CREATE TABLE mon_hoc(ma TEXT PRIMARY KEY, ten TEXT);
CREATE TABLE chu_de(ma TEXT PRIMARY KEY, mon TEXT REFERENCES mon_hoc(ma), ten TEXT, chuong TEXT);
CREATE TABLE kien_thuc(ma TEXT PRIMARY KEY, chu_de TEXT REFERENCES chu_de(ma), ten TEXT);
CREATE TABLE khai_niem(id INTEGER PRIMARY KEY, ma TEXT, ten TEXT, dinh_nghia TEXT, kien_thuc TEXT REFERENCES kien_thuc(ma));
CREATE TABLE quan_he(id INTEGER PRIMARY KEY, a TEXT, kt_a TEXT, loai TEXT, b TEXT, kt_b TEXT);
CREATE TABLE cau_hoi(
  ma TEXT PRIMARY KEY, mon TEXT, nguon TEXT, de_nguon TEXT, so_cau_goc TEXT, noi_dung TEXT, du_lieu_kem TEXT, hinh TEXT,
  lua_chon TEXT, dap_an TEXT, trang_thai_dap_an TEXT, loi_giai TEXT, nguoi_duyet TEXT, chu_de TEXT, kien_thuc TEXT, slide TEXT,
  dang TEXT, muc_nhan_thuc REAL, so_buoc_tinh REAL, so_khai_niem REAL, co_code_hinh REAL, do_kho REAL, thoi_gian INTEGER,
  trang_thai_cau TEXT, nhom TEXT, ghi_chu TEXT,
  buoc_dap_an TEXT, buoc_trung TEXT, buoc_nguoi TEXT, kiem_tra TEXT, muc_yeu_cau TEXT, tao_luc TEXT);
CREATE TABLE sinh_vien(id INTEGER PRIMARY KEY, ten TEXT, nhan TEXT DEFAULT '', nang_luc_mo_phong TEXT, tao_luc TEXT);
CREATE TABLE de_thi(id INTEGER PRIMARY KEY, sv INTEGER, so_cau INTEGER, muc TEXT, chu_de TEXT, hat INTEGER, thoi_gian INTEGER,
  tom_tat TEXT, canh_bao TEXT, giai_thich_chu_de TEXT, khong_chon TEXT, luat_da_dung TEXT, tao_luc TEXT);
CREATE TABLE cau_trong_de(de INTEGER, thu_tu INTEGER, ma TEXT, chu_de TEXT, muc TEXT, muc_yeu_cau TEXT, giai_thich TEXT, PRIMARY KEY(de, ma));
CREATE TABLE bai_lam(id INTEGER PRIMARY KEY, de INTEGER, sv INTEGER, so_dung INTEGER, so_cau INTEGER, diem REAL, thoi_gian_lam INTEGER, nop_luc TEXT);
CREATE TABLE tra_loi(bai INTEGER, ma TEXT, tra_loi TEXT, dung INTEGER, PRIMARY KEY(bai, ma));
CREATE TABLE nhat_ky_llm(id INTEGER PRIMARY KEY, luc TEXT, viec TEXT, nha_cung_cap TEXT, mo_hinh TEXT, ket_qua TEXT, giay REAL);
"""

def bay_gio(): return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

_KN = {}
def ket_noi():
    k = str(FILE_CSDL)
    if k not in _KN:
        c = sqlite3.connect(k, check_same_thread=False); c.row_factory = sqlite3.Row
        _KN[k] = c
    return _KN[k]

def hoi(sql, *a):
    with KHOA: return [dict(r) for r in ket_noi().execute(sql, a)]
def mot(sql, *a):
    r = hoi(sql, *a); return r[0] if r else None
def ghi(sql, *a):
    with KHOA:
        c = ket_noi(); r = c.execute(sql, a); c.commit(); return r.lastrowid
def ghi_nhieu(sql, ds):
    with KHOA:
        c = ket_noi(); c.executemany(sql, ds); c.commit()

def them_cau(d):
    cot = [r['name'] for r in hoi('PRAGMA table_info(cau_hoi)') if r['name'] in d]
    ghi(f"INSERT INTO cau_hoi({','.join(cot)}) VALUES({','.join('?'*len(cot))})", *[d[c] for c in cot])

def so(x): return float(x) if str(x).strip() else None

def tao_moi():
    """Tạo CSDL từ các file trong dulieu/. Nhập đủ 314 dòng, cột trang_thai_cau cho biết câu nào dùng được."""
    with KHOA:
        ket_noi().executescript(LUOC_DO)
        ghi('INSERT INTO mon_hoc VALUES(?,?)', 'HDH', 'Hệ điều hành')
        dong = list(csv.DictReader(open(DULIEU/'cau-hoi.csv', encoding='utf-8-sig')))
        cd = {}; kt = dict(KT_CHUA_CO_CAU)
        for r in dong:
            a, _, b = r['chu_de'].partition(' '); cd[a] = b
            a, _, b = r['kien_thuc_lien_quan'].partition(' '); kt[a] = b
        ghi_nhieu('INSERT INTO chu_de VALUES(?,?,?,?)', [(k, 'HDH', cd[k], CHUONG[k]) for k in sorted(cd)])
        ghi_nhieu('INSERT INTO kien_thuc VALUES(?,?,?)', [(k, 'CD'+k[2], kt[k]) for k in sorted(kt, key=lambda k: [int(x) for x in k[2:].split('.')])])
        ghi_nhieu('INSERT INTO khai_niem(ma,ten,dinh_nghia,kien_thuc) VALUES(?,?,?,?)',
                  [(k['ma'], k['ten'], k['dinh_nghia'], k['kt']) for k in json.loads((DULIEU/'khai_niem.json').read_text(encoding='utf-8'))])
        ghi_nhieu('INSERT INTO quan_he(a,kt_a,loai,b,kt_b) VALUES(?,?,?,?,?)', [(A, ka, t, B, kb) for _, t, A, ka, B, kb in QUAN_HE])
        them = Path(FILE_CSDL).with_name('cau-hoi-llm.csv') if str(FILE_CSDL) != ':memory:' else None     # câu LLM đã duyệt từ lần trước
        if them and them.exists(): dong += list(csv.DictReader(them.open(encoding='utf-8-sig')))
        phu = Path(FILE_CSDL).with_name('cau-hoi-llm-kiem-tra.json') if them else None     # tham số hàm và kết quả ba bước kiểm tra, CSV không chứa được
        KT = json.loads(phu.read_text(encoding='utf-8')) if phu and phu.exists() else {}
        for r in dong:
            llm = r['ma_cau'].startswith('LLM-'); lc = {x.upper(): r['lua_chon_'+x] for x in 'abcdef' if r['lua_chon_'+x]}
            them_cau(dict(ma=r['ma_cau'], mon='HDH', nguon='LLM' if llm else 'đề thi', buoc_dap_an='đạt' if llm else None, buoc_trung='đạt' if llm else None, buoc_nguoi='đạt' if llm else None, de_nguon=r['de_nguon'], so_cau_goc=r['so_cau_goc'], noi_dung=r['noi_dung'],
                du_lieu_kem=r['du_lieu_kem'], hinh=r['hinh'], lua_chon=json.dumps(lc, ensure_ascii=False), dap_an=r['dap_an'],
                trang_thai_dap_an=r['trang_thai_dap_an'], loi_giai=r['loi_giai'], nguoi_duyet=r['nguoi_duyet'], chu_de=r['chu_de'].split()[0],
                kien_thuc=r['kien_thuc_lien_quan'].split()[0], slide=r['slide_doi_chieu'], dang=r['dang_cau'][:2], muc_nhan_thuc=so(r['muc_nhan_thuc']),
                so_buoc_tinh=so(r['so_buoc_tinh']), so_khai_niem=so(r['so_khai_niem']), co_code_hinh=so(r['co_code_hinh']), do_kho=so(r['do_kho']),
                thoi_gian=so(r['thoi_gian_uoc_luong']), trang_thai_cau=r['trang_thai_cau'], nhom=r['nhom_tuong_duong'] or r['ma_cau'], ghi_chu=r['ghi_chu'],
                kiem_tra=json.dumps(KT[r['ma_cau']], ensure_ascii=False) if r['ma_cau'] in KT else None))

def nap_suy_dien():
    """Nạp câu trạng thái 'đạt' và câu LLM chờ duyệt vào bộ suy diễn. Gọi lại mỗi khi duyệt xong một câu."""
    ds = []
    for r in hoi("SELECT * FROM cau_hoi WHERE trang_thai_cau IN ('đạt','chờ duyệt') AND do_kho IS NOT NULL ORDER BY rowid"):
        llm = r['nguon'] == 'LLM'
        ds.append(dict(ma=r['ma'], kt=r['kien_thuc'], cd=r['chu_de'], dk=round(r['do_kho'], 3), nh=r['nhom'], ngoai=r['slide'] == 'Ngoài slide',
            nguon=r['nguon'], thieu=llm and not (r['buoc_dap_an'] == 'đạt' and r['buoc_trung'] == 'đạt' and r['buoc_nguoi'] == 'đạt'),
            chua_duyet=not llm and r['trang_thai_dap_an'] != 'nhóm đã duyệt', hinh=r['hinh'], co_hinh=bool(r['hinh']) and (DULIEU/'hinh'/r['hinh']).exists()))
    with KHOA: sinhde.nap_csdl(ds)

def khoi_dong(file=None):
    """Mở CSDL. Chưa có thì chép từ cstt-mau.db, không có cả file mẫu thì tạo mới từ các file CSV, JSON. Trả về True nếu vừa tạo mới."""
    global FILE_CSDL
    if file: FILE_CSDL = file
    mau = None if str(FILE_CSDL) == ':memory:' else Path(FILE_CSDL).with_name('cstt-mau.db')
    if mau and not Path(FILE_CSDL).exists() and mau.exists(): shutil.copyfile(mau, FILE_CSDL)
    moi = str(file) == ':memory:' or not FILE_CSDL.exists()
    if moi: tao_moi()
    ghi('CREATE TABLE IF NOT EXISTS cau_hong(id INTEGER PRIMARY KEY, luc TEXT, mo_hinh TEXT, chu_de TEXT, ly_do TEXT, noi_dung TEXT)')   # câu LLM trả về nhưng sai định dạng
    nap_suy_dien()
    return moi

def cau(ma):
    r = mot('SELECT * FROM cau_hoi WHERE ma=?', ma)
    if r: r['lua_chon'] = json.loads(r['lua_chon'] or '{}'); r['kiem_tra'] = json.loads(r['kiem_tra'] or '{}')
    return r
