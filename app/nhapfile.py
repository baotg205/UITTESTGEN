"""Nhập kết quả làm bài trên giấy từ file Excel hoặc CSV, chấm bằng đúng hàm chấm của bài làm trên web.
Mỗi dòng là một sinh viên, mỗi cột Câu 1..N là lựa chọn đã tô. Có lỗi ở bất kỳ dòng nào thì không lưu dòng nào."""
import csv, io, json, re, unicodedata, zipfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from . import csdl, hocvien, mophong
from .csdl import KHOA, hoi, mot, bay_gio

NANG_NHAT = 5 * 1024 * 1024; NHIEU_NHAT = 500
class LoiFile(ValueError): pass

# ---------- đọc file thành bảng chữ: [(số dòng trong file, [ô, ô, ...])]
def _xml(z, ten):
    b = z.read(ten)
    if b'<!DOCTYPE' in b[:2000] or b'<!ENTITY' in b: raise LoiFile('File Excel có nội dung lạ nên không đọc.')
    return ET.fromstring(b)
def _ten(e): return e.tag.rsplit('}', 1)[-1]
def _con(e, *ten): return [x for x in e.iter() if _ten(x) in ten]
def _chu(si): # nối các đoạn chữ của một ô, bỏ phần phiên âm
    return ''.join(t.text or '' for x in si for t in ([x] if _ten(x) == 't' else [y for y in x if _ten(y) == 't'] if _ten(x) == 'r' else []))
def _so(v): # 24520001 hoặc 2.4520001E7 đều thành 24520001
    try: f = float(v); return str(int(f)) if f.is_integer() and abs(f) < 1e15 else v
    except (ValueError, OverflowError): return v
def _cot(o):
    n = 0
    for c in re.match(r'[A-Z]+', o)[0]: n = n * 26 + ord(c) - 64
    return n - 1

def doc_xlsx(du_lieu):
    try:
        z = zipfile.ZipFile(io.BytesIO(du_lieu))
        if sum(i.file_size for i in z.infolist()) > 60 * 1024 * 1024: raise LoiFile('File Excel quá lớn sau khi giải nén.')
        wb = _xml(z, 'xl/workbook.xml'); rel = {r.get('Id'): r.get('Target') for r in _con(_xml(z, 'xl/_rels/workbook.xml.rels'), 'Relationship')}
        trang = [(s.get('name') or '', next(v for k, v in s.attrib.items() if k.endswith('}id'))) for s in _con(wb, 'sheet')]
        rid = next((r for t, r in trang if chuan(t) == 'ketqua'), trang[0][1]); dich = rel[rid].lstrip('/')
        sh = _xml(z, dich if dich.startswith('xl/') else 'xl/' + dich)
        chung = [_chu(si) for si in _con(_xml(z, 'xl/sharedStrings.xml'), 'si')] if 'xl/sharedStrings.xml' in z.namelist() else []
        bang = []
        for i, r in enumerate(_con(sh, 'row'), 1):
            o = {}
            for k, c in enumerate(x for x in r if _ten(x) == 'c'):
                v = next((x.text or '' for x in c if _ten(x) == 'v'), ''); t = c.get('t')
                if t == 's': v = chung[int(v)] if v else ''
                elif t == 'inlineStr': v = ''.join(_chu(x) for x in c if _ten(x) == 'is')
                elif t in (None, 'n'): v = _so(v)
                o[_cot(c.get('r')) if c.get('r') else k] = v
            if o and max(o) < 1000: bang.append((int(r.get('r') or i), [o.get(k, '') for k in range(max(o) + 1)]))
        return bang
    except LoiFile: raise
    except (zipfile.BadZipFile, KeyError, IndexError, StopIteration, ValueError, TypeError, ET.ParseError, RuntimeError, NotImplementedError, EOFError):
        raise LoiFile('Không đọc được file Excel này. Mở bằng Excel, lưu lại dạng .xlsx rồi thử lại.')

def doc_csv(du_lieu):
    try: s = du_lieu.decode('utf-16' if du_lieu[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8-sig')
    except UnicodeDecodeError: raise LoiFile('Không đọc được file này. Chọn file .xlsx, hoặc file .csv lưu với mã UTF-8.')
    if '\x00' in s: raise LoiFile('Không đọc được file này. Chọn file .xlsx, hoặc file .csv lưu với mã UTF-8.')
    dau = next((d for d in s.splitlines() if d.strip()), '')
    if re.fullmatch(r'sep=.', dau.strip()): dau, s = '', s.split('\n', 1)[1] if '\n' in s else ''
    dau = max(s.splitlines()[:10], key=lambda d: max(d.count(k) for k in ',;\t'), default='')
    cach = max(',;\t', key=dau.count)   # Excel tiếng Việt lưu CSV bằng dấu chấm phẩy
    rd = csv.reader(io.StringIO(s, newline=''), delimiter=cach); bang = []
    try:
        for r in rd: bang.append((rd.line_num, r))
    except csv.Error: raise LoiFile('File CSV bị hỏng. Lưu lại dạng .xlsx rồi thử lại.')
    return bang

def doc_bang(du_lieu):
    if not du_lieu: raise LoiFile('File rỗng.')
    if len(du_lieu) > NANG_NHAT: raise LoiFile('File lớn hơn 5 MB.')
    if du_lieu[:4] == b'\xd0\xcf\x11\xe0': raise LoiFile('File .xls đời cũ hoặc file có mật khẩu. Mở bằng Excel, lưu lại dạng .xlsx không đặt mật khẩu.')
    b = doc_xlsx(du_lieu) if du_lieu[:2] == b'PK' else doc_csv(du_lieu)
    return [(n, [re.sub(r'\s+', ' ', unicodedata.normalize('NFC', str(x))).strip() for x in r]) for n, r in b]

# ---------- hiểu tiêu đề cột
def chuan(s):
    s = unicodedata.normalize('NFD', str(s).lower().replace('đ', 'd'))
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))
TIEU_DE = dict(ten=('hoten', 'hovaten', 'ten', 'tensinhvien', 'hotensinhvien', 'hovatensinhvien', 'sinhvien'), ho=('ho', 'holot', 'hodem', 'hovatenlot', 'hovatendem', 'hotenlot'),
               mssv=('mssv', 'masosinhvien', 'masinhvien', 'masv', 'msv'), de=('made', 'madethi', 'de', 'dethi'))
def doc_tieu_de(r):
    c = {}; cau = {}; la = []; lap = []
    for i, t in enumerate(r):
        k = chuan(t)
        if not k: continue
        m = re.fullmatch(r'(?:cauhoi|cau|c|q)?(\d{1,3})', k); loai = next((a for a, ds in TIEU_DE.items() if k in ds), None)
        if m: (lap.append(t) if int(m[1]) in cau else cau.__setitem__(int(m[1]), i))
        elif loai: (lap.append(t) if loai in c else c.__setitem__(loai, i))
        else: la.append(t)
    return c, cau, la, lap

# ---------- kiểm tra và chấm
MS = re.compile(r'\(([A-Za-z0-9.\-]{3,15})\)$')
def khoa(ten): return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', ten)).strip().casefold()

def kiem_tra(de, du_lieu):
    """Trả về mọi thứ cần để xem trước. Không ghi gì vào CSDL."""
    ds = hoi('SELECT t.thu_tu, t.ma, c.lua_chon FROM cau_trong_de t JOIN cau_hoi c ON c.ma=t.ma WHERE t.de=? ORDER BY t.thu_tu', de)
    if not ds: raise LoiFile('Không có đề này.')
    cau = {r['thu_tu']: (r['ma'], list(json.loads(r['lua_chon']))) for r in ds}; N = len(cau); bang = doc_bang(du_lieu)
    co = lambda t: 'ten' in t[0] and t[1]
    vt = next((i for i, (_, r) in enumerate(bang[:15]) if co(doc_tieu_de(r))), None)
    if vt is None: raise LoiFile('Không thấy dòng tiêu đề có cột "Họ tên" và các cột "Câu 1", "Câu 2"... Dùng file mẫu của đề này để điền.')
    c, cot, la, lap = doc_tieu_de(bang[vt][1])
    if lap: raise LoiFile(f'Tiêu đề bị lặp: {", ".join(lap)}. Mỗi cột chỉ có một lần.')
    if set(cot) != set(cau):
        thieu = sorted(set(cau) - set(cot)); thua = sorted(set(cot) - set(cau)); lk = lambda x: ', '.join(f'Câu {i}' for i in x[:8]) + (f' và {len(x) - 8} cột khác' if len(x) > 8 else '')
        raise LoiFile(f'File không khớp đề {de}: đề có {N} câu.' + (f' File thiếu {lk(thieu)}.' if thieu else '') + (f' File thừa {lk(thua)}.' if thua else '') + ' Kiểm tra lại đã chọn đúng đề chưa.')
    sv = hoi('SELECT id, ten, nhan FROM sinh_vien ORDER BY id'); da_co = {r['sv'] for r in hoi('SELECT DISTINCT sv FROM bai_lam WHERE de=? AND sv IS NOT NULL', de)}
    theo_ms = {}; theo_ten = {}
    for s in sv:
        m = MS.search(s['ten'])
        if m and s['nhan'] != mophong.NHAN: theo_ms.setdefault(m[1].upper(), []).append(s)
        theo_ten.setdefault(khoa(s['ten']), []).append(s)
    o = lambda r, i: r[i] if i is not None and i < len(r) else ''
    dong = []; thay = {}
    for n, r in bang[vt + 1:]:
        ten = ' '.join(x for x in (o(r, c.get('ho')), o(r, c['ten'])) if x); ms = o(r, c.get('mssv')).upper(); tl = {k: o(r, i) for k, i in cot.items()}; loi = []
        if not ten and not ms and not any(tl.values()): continue   # dòng trống, hoặc dòng mẫu chỉ có mã đề
        if len(dong) >= NHIEU_NHAT: raise LoiFile(f'File có hơn {NHIEU_NHAT} sinh viên. Chia thành nhiều file.')
        md = re.sub(r'^(đề|de)\s*', '', o(r, c.get('de')).lower())
        if md and md != str(de): loi.append(f'Mã đề ghi {o(r, c["de"])}, đang nhập cho đề {de}.')
        if not ten: loi.append('Thiếu họ tên.')
        if ms and not re.fullmatch(r'[A-Z0-9.\-]{3,15}', ms): loi.append(f'MSSV "{ms}" không hợp lệ.'); ms = ''
        if len(ten) > 60: loi.append('Họ tên dài hơn 60 ký tự.')
        hien = f'{ten} ({ms})' if ms and ten else ten or ms; x = None
        if ten and not loi:
            if ms:
                g = theo_ms.get(ms, []); x = g[0] if g else None
                if len(g) > 1: loi.append(f'Có {len(g)} sinh viên cùng MSSV {ms} trong hệ thống.')
                elif x and khoa(MS.sub('', x['ten'])) != khoa(ten): loi.append(f'MSSV {ms} đang thuộc về {MS.sub("", x["ten"]).strip()}.')
            else:
                g = theo_ten.get(khoa(ten), []); x = g[0] if g else None
                if len(g) > 1: loi.append(f'Có {len(g)} sinh viên tên {ten} trong hệ thống, ghi thêm MSSV để phân biệt.')
                elif x and x['nhan'] == mophong.NHAN: loi.append('Đây là tên sinh viên mô phỏng, không nhập kết quả thật vào.')
            k = ms or khoa(ten)
            if k in thay: loi.append(f'Trùng với dòng {thay[k]}.')
            else: thay[k] = n
        ma = {}; trong = 0
        for i in sorted(cau):
            q, lc = cau[i]; v = tl[i].upper()
            if not v: trong += 1
            elif v in lc: ma[q] = v
            else: loi.append(f'Câu {i} ghi "{tl[i][:20]}", chỉ nhận {", ".join(lc)} hoặc để trống.')
        if trong == N: loi.append('Không có câu trả lời nào. Sinh viên vắng thì xóa dòng này.')
        _, dung, diem = hocvien.tinh(de, ma)
        dong.append(dict(dong=n, ten=hien, sv=x['id'] if x else None, trang_thai='lỗi' if loi else 'đã có' if x and x['id'] in da_co else 'cũ' if x else 'mới',
                         loi=loi, trong=trong, dung=dung, diem=diem, tra_loi=ma))
    if not dong: raise LoiFile('File chưa có sinh viên nào. Điền họ tên và câu trả lời vào các dòng dưới tiêu đề.')
    return dict(de=de, so_cau=N, dong=dong, bo_cot=la, so_loi=sum(d['trang_thai'] == 'lỗi' for d in dong), so_luu=sum(d['trang_thai'] in ('cũ', 'mới') for d in dong))

def luu(de, du_lieu):
    """Kiểm tra lại rồi lưu tất cả trong một lần ghi: hoặc đủ mọi sinh viên, hoặc không ai."""
    with KHOA:
        kq = kiem_tra(de, du_lieu)
        if kq['so_loi']: raise LoiFile(f"Còn {kq['so_loi']} dòng có lỗi nên chưa lưu.")
        if not kq['so_luu']: raise LoiFile('Mọi sinh viên trong file đều đã có kết quả của đề này.')
        k = csdl.ket_noi(); xong = []
        try:
            for d in kq['dong']:
                if d['trang_thai'] == 'đã có': continue
                sv = d['sv'] or k.execute('INSERT INTO sinh_vien(ten,tao_luc) VALUES(?,?)', (d['ten'], bay_gio())).lastrowid
                cau, dung, diem = hocvien.tinh(de, d['tra_loi'])
                bai = k.execute('INSERT INTO bai_lam(de,sv,so_dung,so_cau,diem,thoi_gian_lam,nop_luc) VALUES(?,?,?,?,?,?,?)', (de, sv, dung, len(cau), diem, None, bay_gio())).lastrowid
                k.executemany('INSERT INTO tra_loi VALUES(?,?,?,?)', [(bai, *c) for c in cau])
                xong.append(dict(bai=bai, sv=sv, ten=d['ten'], dung=dung, so_cau=len(cau), diem=diem, moi=d['trang_thai'] == 'mới'))
            k.commit()
        except BaseException: k.rollback(); raise
    return dict(de=de, xong=xong, bo_qua=[d['ten'] for d in kq['dong'] if d['trang_thai'] == 'đã có'])

# ---------- file mẫu của một đề, viết thẳng XML để không cần cài thêm thư viện
def _chu_cot(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s
def file_mau(de):
    N = mot('SELECT COUNT(*) n FROM cau_trong_de WHERE de=?', de)['n']
    if not N: return None
    o = lambda c, r, v, s=0: f'<c r="{_chu_cot(c)}{r}" s="{s}" t="inlineStr"><is><t xml:space="preserve">{escape(str(v))}</t></is></c>'
    dau = ['Mã đề', 'MSSV', 'Họ tên'] + [f'Câu {i}' for i in range(1, N + 1)]
    hang = '<row r="1" ht="22" customHeight="1">' + ''.join(o(i, 1, t, 1) for i, t in enumerate(dau, 1)) + '</row>' + ''.join(f'<row r="{r}">{o(1, r, de, 2)}</row>' for r in range(2, 62))
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'; X = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    s1 = f'{X}<worksheet {ns}><sheetViews><sheetView tabSelected="1" workbookViewId="0"><pane xSplit="3" ySplit="1" topLeftCell="D2" activePane="bottomRight" state="frozen"/></sheetView></sheetViews><cols><col min="1" max="1" width="8" style="2" customWidth="1"/><col min="2" max="2" width="13" style="2" customWidth="1"/><col min="3" max="3" width="28" style="2" customWidth="1"/><col min="4" max="{N + 3}" width="7.5" style="3" customWidth="1"/></cols><sheetData>{hang}</sheetData></worksheet>'
    hd = [f'Cách điền kết quả của đề {de} ({N} câu)', 'Mỗi dòng ở trang Kết quả là một sinh viên.', 'MSSV không bắt buộc, nên ghi để phân biệt các bạn trùng tên.', 'Ở mỗi cột Câu, ghi lựa chọn sinh viên đã tô: A, B, C, D... Viết thường cũng được.',
          'Để trống là sinh viên bỏ câu đó, tính là sai.', 'Sinh viên vắng thì không ghi vào file.', 'Không đổi tên các cột. Có thể thêm cột khác, ví dụ Lớp, hệ thống sẽ bỏ qua.', 'Hệ thống tự chấm, không cần ghi đáp án đúng hay điểm.']
    s2 = f'{X}<worksheet {ns}><cols><col min="1" max="1" width="90" customWidth="1"/></cols><sheetData>' + ''.join(f'<row r="{i}">{o(1, i, t, 4 if i == 1 else 0)}</row>' for i, t in enumerate(hd, 1)) + '</sheetData></worksheet>'
    kieu = f'{X}<styleSheet {ns}><fonts count="3"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font><font><b/><sz val="13"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF2350C8"/><bgColor indexed="64"/></patternFill></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="5"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf><xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyAlignment="1"><alignment horizontal="center"/></xf><xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'
    R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'; P = 'http://schemas.openxmlformats.org/package/2006/relationships'; T = 'application/vnd.openxmlformats-officedocument.spreadsheetml.'
    f = {'[Content_Types].xml': f'{X}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{T}sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="{T}worksheet+xml"/><Override PartName="/xl/worksheets/sheet2.xml" ContentType="{T}worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="{T}styles+xml"/></Types>',
         '_rels/.rels': f'{X}<Relationships xmlns="{P}"><Relationship Id="rId1" Type="{R}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
         'xl/workbook.xml': f'{X}<workbook {ns} xmlns:r="{R}"><sheets><sheet name="Kết quả" sheetId="1" r:id="rId1"/><sheet name="Hướng dẫn" sheetId="2" r:id="rId2"/></sheets></workbook>',
         'xl/_rels/workbook.xml.rels': f'{X}<Relationships xmlns="{P}"><Relationship Id="rId1" Type="{R}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="{R}/worksheet" Target="worksheets/sheet2.xml"/><Relationship Id="rId3" Type="{R}/styles" Target="styles.xml"/></Relationships>',
         'xl/worksheets/sheet1.xml': s1, 'xl/worksheets/sheet2.xml': s2, 'xl/styles.xml': kieu}
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
        for k, v in f.items(): z.writestr(k, v)
    return b.getvalue()
