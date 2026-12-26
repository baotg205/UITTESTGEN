"""API của demo. Chạy: .venv\\Scripts\\python -m uvicorn app.main:app"""
import asyncio, json, mimetypes
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import csdl, de, giaithich, hocvien, kiemluat, llm, mophong, nhapfile, sinhcau, vaitro
from .csdl import hoi, mot, ghi, bay_gio
from .giaithich import ten
from .quanhe import LOAI
from .sinhde import SOCAU, TILE, CSDL
from .suydien import RULES, THAMSO, GOC

for duoi, loai_ in (('.js', 'text/javascript'), ('.css', 'text/css'), ('.svg', 'image/svg+xml'), ('.woff2', 'font/woff2')): mimetypes.add_type(loai_, duoi)   # Windows có thể khai báo sai kiểu file

def mo(file=None):
    moi = csdl.khoi_dong(file)
    giaithich.TEN.clear(); giaithich.TEN.update((r['ma'], r['ten']) for t in ('chu_de', 'kien_thuc') for r in hoi(f'SELECT ma, ten FROM {t}'))
    if moi: mophong.tao_mau()
    sinhcau.cap_nhat_cu()

@asynccontextmanager
async def vong_doi(app):
    mo(); yield
app = FastAPI(title='UITTESTGEN', lifespan=vong_doi)

@app.middleware('http')
async def khong_luu_dem(yc, tiep):
    r = await tiep(yc); r.headers['Cache-Control'] = 'no-store'; return r
def loi(cau, ma=400): raise HTTPException(ma, cau)

# ---------- vai trò: người dùng không cần đăng nhập, kỹ sư tri thức có mật khẩu
@app.middleware('http')
async def phan_quyen(yc, tiep):   # chặn ở máy chủ, không chỉ ẩn thẻ trên giao diện
    if vaitro.can_quyen(yc.scope['path']) and not vaitro.ai(yc.cookies.get(vaitro.COOKIE)):
        return JSONResponse(dict(detail='Phần này dành cho kỹ sư tri thức. Đăng nhập để tiếp tục.'), 401)
    return await tiep(yc)
def ky_su(yc): return vaitro.ai(yc.cookies.get(vaitro.COOKIE))
def cho_vao(nguoi):
    try: ma = vaitro.vao(nguoi)
    except ValueError as e: loi(str(e))
    r = JSONResponse(dict(ky_su=nguoi)); r.set_cookie(vaitro.COOKIE, ma, httponly=True, samesite='strict'); return r
class DangNhap(BaseModel): nguoi: str = ''; mat_khau: str = Field('', max_length=200)
@app.post('/api/vai-tro/dat')
def dat_mat_khau(x: DangNhap):
    if vaitro.da_dat(): loi('Mật khẩu đã được đặt từ trước.', 409)
    if x.nguoi not in vaitro.THANH_VIEN: loi('Chọn thành viên trước.')
    try: vaitro.dat(x.mat_khau)
    except ValueError as e: loi(str(e))
    return cho_vao(x.nguoi)
@app.post('/api/vai-tro/vao')
async def dang_nhap(x: DangNhap):
    if not vaitro.da_dat(): loi('Chưa đặt mật khẩu.', 409)
    try: dung = vaitro.dung(x.mat_khau)
    except ValueError as e: loi(str(e))
    if not dung: await asyncio.sleep(.6); loi('Mật khẩu chưa đúng.', 403)
    return cho_vao(x.nguoi)
@app.post('/api/vai-tro/ra')
def dang_xuat(yc: Request):
    vaitro.ra(yc.cookies.get(vaitro.COOKIE)); r = JSONResponse(dict(duoc=True)); r.delete_cookie(vaitro.COOKIE); return r
class DoiMatKhau(BaseModel): cu: str = Field('', max_length=200); moi: str = Field('', max_length=200)
@app.post('/api/vai-tro/doi')
def doi_mat_khau(x: DoiMatKhau, yc: Request):
    nguoi = ky_su(yc) or loi('Đăng nhập lại rồi đổi mật khẩu.', 401)
    try:
        if not vaitro.dung(x.cu): loi('Mật khẩu hiện tại chưa đúng.', 403)
        vaitro.dat(x.moi)
    except ValueError as e: loi(str(e))
    vaitro.PHIEN.clear(); return cho_vao(nguoi)   # các phiên cũ phải đăng nhập lại

# ---------- dữ liệu chung
def dem_muc():
    d = {}
    for c in CSDL.values():
        if c['ngoai'] or c.get('thieu') or c.get('chua_duyet') or SOCAU[c['cd']] < THAMSO['so_cau_toi_thieu']: continue
        x = d.setdefault(c['cd'], {'dễ': 0, 'trung bình': 0, 'khó': 0}); x[sinhcau.xep_loai(c['dk'])] += 1
    return d
@app.get('/api/chung')
def chung(yc: Request):
    d = dem_muc(); ks = ky_su(yc)
    return dict(mon=hoi('SELECT * FROM mon_hoc'), muc=TILE, kho_toi_da=de.KHO_TOI_DA, tham_so=THAMSO,
        chu_de=[dict(r, dem=d.get(r['ma']), so_cau=SOCAU[r['ma']]) for r in hoi('SELECT * FROM chu_de ORDER BY ma')], sinh_vien=ds_sv(),
        ky_su=ks, da_dat_mat_khau=vaitro.da_dat(), thanh_vien=vaitro.THANH_VIEN,
        cho_duyet=mot("SELECT COUNT(*) n FROM cau_hoi WHERE nguon='LLM' AND trang_thai_cau='chờ duyệt'")['n'] if ks else 0)
def ds_sv(): return hoi('SELECT s.id, s.ten, s.nhan, COUNT(b.id) AS so_bai FROM sinh_vien s LEFT JOIN bai_lam b ON b.sv=s.id GROUP BY s.id ORDER BY s.id')
class SinhVien(BaseModel): ten: str
@app.post('/api/sinh-vien')
def them_sv(x: SinhVien):
    if not x.ten.strip(): loi('Nhập tên sinh viên.')
    return dict(id=ghi('INSERT INTO sinh_vien(ten,tao_luc) VALUES(?,?)', x.ten.strip()[:60], bay_gio()), sinh_vien=ds_sv())
@app.get('/api/sinh-vien/{sv}')
def nang_luc(sv: int):
    if not mot('SELECT id FROM sinh_vien WHERE id=?', sv): loi('Không có sinh viên này.', 404)
    return hocvien.nang_luc(sv)

# ---------- việc 1: sinh đề
class YeuCauDe(BaseModel):
    mon: str = 'HDH'; so_cau: int = Field(30, ge=1, le=150); muc: str = 'Trung bình'; chu_de: list[str] = []; sv: int | None = None; hat: int | None = None
@app.post('/api/de')
def tao_de(x: YeuCauDe):
    if x.muc not in TILE: loi('Mức đề phải là Dễ, Trung bình hoặc Khó.')
    if x.muc == 'Khó' and x.so_cau > de.KHO_TOI_DA: loi(f'Đề Khó tối đa {de.KHO_TOI_DA} câu vì ngân hàng còn ít câu khó.')
    if any(not mot('SELECT 1 FROM chu_de WHERE ma=?', c) for c in x.chu_de): loi('Có chủ đề không tồn tại.')
    if x.sv and not mot('SELECT 1 FROM sinh_vien WHERE id=?', x.sv): loi('Không có sinh viên này.')
    d, cb = de.tao_de(x.so_cau, x.muc, x.chu_de, x.sv, x.hat)
    if not d: loi('Không tạo được đề. ' + ' '.join(c['cau'] for c in cb))
    return de.doc_de(d, True)
@app.get('/api/de')
def ds_de(): return hoi("""SELECT d.id, d.so_cau, d.muc, d.thoi_gian, d.tao_luc, s.ten AS sinh_vien, COUNT(b.id) AS so_bai FROM de_thi d LEFT JOIN sinh_vien s ON s.id=d.sv
    LEFT JOIN bai_lam b ON b.de=d.id GROUP BY d.id ORDER BY d.id DESC""")
@app.get('/api/de/{d}')
def doc_de(d: int, dap_an: bool = False): return de.doc_de(d, dap_an) or loi('Không có đề này.', 404)
@app.get('/api/de/{d}/khong-chon/{ma}')
def khong_chon(d: int, ma: str): return de.vi_sao_khong(d, ma.strip().upper()) or loi(f'Không có câu mã {ma}.', 404)

# ---------- việc 2: làm bài
class BaiNop(BaseModel): tra_loi: dict[str, str | None] = {}; giay: int | None = None
@app.post('/api/de/{d}/nop')
def nop(d: int, x: BaiNop):
    if not mot('SELECT 1 FROM de_thi WHERE id=?', d): loi('Không có đề này.', 404)
    return hocvien.ket_qua(hocvien.cham(d, x.tra_loi, x.giay))
@app.post('/api/de/{d}/mo-phong')
def lam_mo_phong(d: int):
    b = mophong.lam_de(d)
    return hocvien.ket_qua(b) if b else loi('Chỉ sinh viên có nhãn "mô phỏng" mới tự làm bài được.')
@app.get('/api/de/{d}/mau-ket-qua.xlsx')
def mau_ket_qua(d: int):
    return Response(nhapfile.file_mau(d) or loi('Không có đề này.', 404), media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', headers={'Content-Disposition': f'attachment; filename=mau-ket-qua-de-{d}.xlsx'})
@app.post('/api/de/{d}/nhap-ket-qua')
async def nhap_ket_qua(d: int, yc: Request, luu: bool = False):
    if int(yc.headers.get('content-length') or 0) > nhapfile.NANG_NHAT: loi('File lớn hơn 5 MB.', 413)
    du_lieu = await yc.body()
    try: return (nhapfile.luu if luu else nhapfile.kiem_tra)(d, du_lieu)
    except nhapfile.LoiFile as e: loi(str(e))
@app.get('/api/bai/{b}')
def doc_bai(b: int):
    if not mot('SELECT 1 FROM bai_lam WHERE id=?', b): loi('Không có bài làm này.', 404)
    return hocvien.ket_qua(b)

# ---------- việc 3: câu do LLM sinh
class YeuCauSinh(BaseModel): chu_de: str; muc: str = 'trung bình'; so_cau: int = Field(5, ge=1, le=8); kien_thuc: str | None = None; kieu: str | None = None
@app.get('/api/llm/ket-noi')
def ket_noi(): return llm.thu_ket_noi()
@app.get('/api/llm/cau')
def cau_llm(trang_thai: str = 'chờ duyệt'): return dict(cau=sinhcau.ds_cau(trang_thai), da_duyet=[dict(ma=c['ma'], noi_dung=c['noi_dung'], muc=c['muc'], do_kho=c['do_kho'], ten_kt=c['ten_kt'], slide=c['slide'], nguoi_duyet=c['nguoi_duyet']) for c in sinhcau.ds_cau('đạt')], dem={r['t']: r['n'] for r in hoi("SELECT trang_thai_cau t, COUNT(*) n FROM cau_hoi WHERE nguon='LLM' GROUP BY 1")},
    kieu=[dict(ma=k, cd=v['cd'], ten=v['ten'], so=n) for (k, v), n in zip(sinhcau.KIEU.items(), sinhcau.dem_kieu().values())], gioi_han_kieu=sinhcau.GIOI_HAN_KIEU, nhat_ky=hoi('SELECT * FROM nhat_ky_llm ORDER BY id DESC LIMIT 8'))
@app.post('/api/llm/sinh')
def sinh_cau(x: YeuCauSinh):
    if x.muc not in sinhcau.MUC: loi('Mức độ khó không hợp lệ.')
    if x.kieu and sinhcau.KIEU.get(x.kieu, {}).get('cd') != x.chu_de: loi('Kiểu bài không thuộc chủ đề này.')
    if x.muc == 'khó' and x.chu_de not in ('CD5', 'CD8'): loi('Câu khó cần từ 3 bước tính nên hiện chỉ sinh cho CD5 (semaphore) và CD8 (thay trang).')
    try: return sinhcau.sinh(x.chu_de, x.muc, x.so_cau, x.kien_thuc, x.kieu if x.muc == 'khó' else None)
    except llm.LoiLLM as e: loi(str(e), 502)
@app.post('/api/llm/nap-san')
def nap_san():
    ds = sinhcau.nap_san(); return dict(moi=ds, loi=sinhcau.kiem_tra(ds) if ds else None)
class DanhSach(BaseModel): ma: list[str]
@app.post('/api/llm/kiem-tra')
def kiem_tra(x: DanhSach):
    ds = [m for m in x.ma if mot("SELECT 1 FROM cau_hoi WHERE ma=? AND trang_thai_cau='chờ duyệt'", m)]
    if not ds: loi('Không có câu nào đang chờ duyệt.')
    return dict(loi=sinhcau.kiem_tra(ds))
@app.post('/api/llm/{ma}/sua')
def sua(ma: str, x: dict):
    try: return dict(can_kiem_tra=sinhcau.sua(ma, x))
    except (ValueError, TypeError) as e: loi(str(e))
@app.post('/api/llm/{ma}/sua-theo-ham')
def sua_theo_ham(ma: str):
    try: return dict(loi=sinhcau.sua_theo_ham(ma))
    except (ValueError, KeyError, TypeError, IndexError) as e: loi(str(e))
@app.post('/api/llm/{ma}/tra-lai')
def tra_lai(ma: str):
    try: sinhcau.tra_lai(ma); return dict(loi=sinhcau.kiem_tra([ma]))
    except ValueError as e: loi(str(e))
class Duyet(BaseModel): khong_trung: bool = False; nhom: str | None = None
@app.post('/api/llm/{ma}/duyet')
def duyet(ma: str, x: Duyet, yc: Request):   # người duyệt là người đang đăng nhập
    try: sinhcau.duyet(ma, ky_su(yc), x.khong_trung, x.nhom); return dict(duoc=True)
    except ValueError as e: loi(str(e))
@app.post('/api/llm/{ma}/loai')
def bo_cau(ma: str, yc: Request): sinhcau.bo(ma, ky_su(yc)); return dict(duoc=True)
@app.get('/api/llm/xuat.csv')
def xuat(): return Response('\ufeff'+sinhcau.xuat_csv(), media_type='text/csv', headers={'Content-Disposition': 'attachment; filename=cau-hoi-llm.csv'})

# ---------- tri thức và luật
@app.get('/api/tri-thuc')
def tri_thuc():
    luat = [dict(ma=r['ma'], nhom=r['nhom'], phat_bieu=r['phat_bieu'], ly_do=r['ly_do'], json=json.dumps({k: r[k] for k in ('gt', 'kl')}, ensure_ascii=False)) for r in RULES]
    return dict(luat=luat, tham_so=THAMSO, chu_de=hoi('SELECT * FROM chu_de ORDER BY ma'), kien_thuc=hoi('SELECT * FROM kien_thuc ORDER BY rowid'), khai_niem=hoi('SELECT * FROM khai_niem ORDER BY id'),
        quan_he=[dict(r, ten=LOAI[r['loai']]) for r in hoi('SELECT * FROM quan_he ORDER BY id')], loai_quan_he=LOAI,
        dem=dict(cau=mot("SELECT COUNT(*) n FROM cau_hoi WHERE trang_thai_cau='đạt'")['n'], vao_de=sum(sum(x.values()) for x in dem_muc().values()), tong=mot("SELECT COUNT(*) n FROM cau_hoi WHERE nguon<>'LLM'")['n']))
@app.get('/api/kiem-tra-luat')
def kiem_tra_luat(): return kiemluat.kiem_tra()
@app.get('/api/cau-hoi')
def cau_hoi(tim: str = '', chu_de: str = '', muc: str = '', gioi_han: int = 60):
    kq = []
    for r in hoi("SELECT ma, noi_dung, chu_de, kien_thuc, dang, do_kho, dap_an, lua_chon, du_lieu_kem, loi_giai, slide, trang_thai_cau, trang_thai_dap_an, nguon, de_nguon, ghi_chu, hinh, thoi_gian FROM cau_hoi ORDER BY rowid"):
        r['muc'] = sinhcau.xep_loai(r['do_kho']) if r['do_kho'] is not None else None
        if chu_de and r['chu_de'] != chu_de or muc and r['muc'] != muc or tim and tim.lower() not in f"{r['ma']} {r['noi_dung']} {r['lua_chon']}".lower(): continue
        r['lua_chon'] = json.loads(r['lua_chon']); r['ten_kt'] = ten(r['kien_thuc']); kq.append(r)
    return dict(tong=len(kq), cau=kq[:gioi_han])

app.mount('/hinh', StaticFiles(directory=csdl.DULIEU/'hinh'), name='hinh')
@app.get('/')
def trang(): return FileResponse(GOC/'web'/'index.html')
app.mount('/', StaticFiles(directory=GOC/'web'), name='web')
