"""LLM sinh câu mới, ba bước kiểm tra và duyệt câu. Câu chưa đủ ba bước bị L18 và L04 giữ ngoài đề thi."""
import csv, io, json, random, re
from collections import defaultdict
from . import csdl, llm, trunglap
from .csdl import DANG, DULIEU, hoi, mot, ghi, them_cau, bay_gio, cau
from .kieubai import DANG_CHUNG, KIEU, GIOI_HAN_KIEU, cac_so, cau_hoi, dung_cau, ma_kieu, tinh, ve
from .suydien import THAMSO
SLIDE = json.loads((DULIEU/'slide.json').read_text(encoding='utf-8'))
MUC = {'dễ': 'dưới 0,3', 'trung bình': 'từ 0,3 đến 0,8', 'khó': 'trên 0,8'}

# ---------- độ khó và thời gian theo thang nhóm đã chốt
def do_kho(nhan_thuc, buoc, khai_niem, code):
    b = 0 if buoc <= 0 else .5 if buoc < 3 else 1; k = 0 if khai_niem <= 1 else .5 if khai_niem < 3 else 1
    return round(.4*nhan_thuc/4 + .4*b + .05*k + .15*code, 3)
def xep_loai(d): return 'khó' if d > THAMSO['kho'] else 'dễ' if d < THAMSO['de'] else 'trung bình'
def thoi_gian(dang, buoc): return {'D1': 45, 'D2': 75, 'D5': 90, 'D6': 90}.get(dang) or (180 if buoc >= 3 else 120)

# ---------- soạn lời nhắc
def _trang_theo_kt():
    d = defaultdict(list)
    for r in hoi("SELECT kien_thuc, slide FROM cau_hoi WHERE slide<>'Ngoài slide'"):
        for ch, ds in re.findall(r'(C\d(?:\.\d)?) tr\.([\d, -]+)', r['slide'] or ''):
            for a, b in re.findall(r'(\d+)(?:-(\d+))?', ds):
                for t in range(int(a), int(b or a)+1):
                    if str(t) in SLIDE[ch] and (ch, t) not in d[r['kien_thuc']]: d[r['kien_thuc']].append((ch, t))
    return {k: sorted(v) for k, v in d.items()}

BOI_CANH = ['máy bán vé tàu', 'ứng dụng xử lý ảnh', 'máy chủ web', 'hệ thống đặt món', 'trình phát nhạc', 'bộ đếm lượt truy cập', 'máy in dùng chung', 'kho hàng tự động', 'hệ thống điểm danh', 'trò chơi nhiều người', 'trình soạn thảo văn bản', 'cảm biến trong nhà kính', 'ngân hàng câu hỏi trực tuyến', 'trạm thu phí', 'ứng dụng bản đồ']
DANG_TINH_HUONG = ['chẩn đoán: hệ thống có một triệu chứng, hỏi nguyên nhân', 'chọn thiết kế: có hai hoặc ba yêu cầu ràng buộc, hỏi phương án thỏa hết', 'thứ tự: hỏi các bước xảy ra lần lượt thế nào trong một tình huống cụ thể',
    'tìm lỗi: một sinh viên lập luận ba bước, hỏi bước nào sai', 'dự đoán: thay đổi một điều kiện, hỏi kết quả thay đổi ra sao', 'phân loại: cho mô tả một hệ thống không nêu tên, hỏi nó thuộc loại nào và vì sao', 'tổ hợp: cho bốn mệnh đề đánh số về một tình huống, hỏi những mệnh đề nào đúng']

def dem_kieu(truoc=None):
    """Số câu LLM của mỗi kiểu bài đang có trong ngân hàng hoặc đang chờ duyệt (truoc: chỉ đếm câu sinh trước mã này)."""
    d = {k: 0 for k in KIEU}
    for r in hoi("SELECT ma, kiem_tra FROM cau_hoi WHERE nguon='LLM' AND trang_thai_cau IN ('đạt','chờ duyệt')"):
        k = ma_kieu(json.loads(r['kiem_tra'] or '{}').get('ham'))
        if k in d and (truoc is None or r['ma'] < truoc): d[k] += 1
    return d
def chon_kieu(cd, n):
    """n kiểu bài khác nhau của chủ đề, kiểu ít câu nhất trước, bỏ kiểu đã đủ số câu."""
    d = dem_kieu(); ds = [k for k in KIEU if KIEU[k]['cd'] == cd and d[k] < GIOI_HAN_KIEU]; random.shuffle(ds)
    return sorted(ds, key=lambda k: d[k])[:n]
def nhac_kho(kieu):
    """Lời nhắc cho câu tính được bằng hàm: LLM chỉ viết tình huống và số liệu."""
    bc = random.sample(BOI_CANH, len(kieu)); viec = '\n'.join(f"Câu {i}. kieu \"{k}\", bối cảnh gợi ý: {b}. Yêu cầu: {KIEU[k]['y']}.\n   Mẫu kiem_tra: {KIEU[k]['mau']}" for i, (k, b) in enumerate(zip(kieu, bc), 1))
    return f"""Bạn soạn đề môn Hệ điều hành bằng tiếng Việt. Soạn {len(kieu)} câu khó, mỗi câu một kiểu bài khác nhau theo danh sách dưới đây.
Với mỗi câu bạn chỉ viết ba trường kieu, tinh_huong, kiem_tra. Hệ thống sẽ tự in số liệu, đặt câu hỏi, tính đáp án, tạo các lựa chọn và lời giải.

{viec}

QUY TẮC
- tinh_huong: 1 đến 3 câu tiếng Việt có dấu đầy đủ, viết hoa đúng chính tả, kể một bối cảnh cụ thể và nói các tiến trình hoặc trang nhớ ứng với việc gì trong bối cảnh đó. Mỗi câu một bối cảnh khác nhau. Không ghi số liệu, không đặt câu hỏi, không gợi ý đáp án, không dùng Markdown.
- kiem_tra: đúng tên trường như mẫu, tự nghĩ số liệu hoặc đoạn mã mới, không chép lại số liệu trong mẫu. Số liệu phải làm cho câu hỏi thật sự cần suy luận.
- Lệnh trong tien_trinh chỉ gồm: ["in","A"] in một chữ cái, ["wait","S"], ["signal","S"], ["load","x"], ["add",3], ["store","x"].

Trả về đúng một đối tượng JSON: {{"cau_hoi":[{{"kieu":"...","tinh_huong":"...","kiem_tra":{{...}}}}]}}"""
TRUNG_BINH = """Mỗi câu đặt ra một tình huống mới, có chi tiết cụ thể, mà sinh viên phải áp dụng ít nhất một quy tắc hoặc tính chất ghi trong slide để suy ra kết luận.
Không hỏi định nghĩa. Không bọc định nghĩa trong một câu chuyện: nếu chỉ cần nhớ tên khái niệm là trả lời được thì câu đó chưa đạt, hãy soạn câu khác."""

def soan_nhac(cd, muc, n, kt=None, gioi_han=9000):
    """Lời nhắc gồm kiến thức, khái niệm, trích slide của chủ đề và các câu đã có để tránh trùng. Trả về (lời nhắc, các trang đã đưa vào)."""
    trang = _trang_theo_kt(); ds = [r for r in hoi('SELECT ma, ten FROM kien_thuc WHERE chu_de=? ORDER BY rowid', cd) if trang.get(r['ma'])]
    if kt: ds = [r for r in ds if r['ma'] == kt]
    elif len(ds) > 4: ds = sorted(random.sample(ds, 4), key=lambda r: r['ma'])
    phan, dua, con = [], [], gioi_han
    for r in ds:
        p = [f"## {r['ma']} {r['ten']}"]
        for k in hoi('SELECT ten, dinh_nghia FROM khai_niem WHERE kien_thuc=? LIMIT 3', r['ma']): p.append(f"- {k['ten']}: {k['dinh_nghia'][:300]}")
        han = gioi_han//len(ds)
        for ch, t in trang[r['ma']]:
            s = f'[{ch} tr.{t}] {SLIDE[ch][str(t)][:900]}'
            if len('\n'.join(p))+len(s) > han: break
            p.append(s); dua.append(f'{ch} tr.{t}')
        phan.append('\n'.join(p))
    co = [r['noi_dung'][:110].replace('\n', ' ') for r in hoi("SELECT noi_dung FROM cau_hoi WHERE chu_de=? AND trang_thai_cau IN ('đạt','chờ duyệt') ORDER BY RANDOM() LIMIT 15", cd)]
    yc = TRUNG_BINH if muc != 'dễ' else 'Mỗi câu kiểm tra việc nhớ và hiểu một khái niệm trong slide.'
    if muc != 'dễ': yc += '\nMỗi câu một kiến thức khác nhau và một dạng khác nhau, lần lượt: ' + '; '.join(f'câu {i} {d}' for i, d in enumerate(random.sample(DANG_TINH_HUONG, min(n, 7)), 1)) + '.'
    return f"""Bạn soạn câu hỏi trắc nghiệm môn Hệ điều hành bằng tiếng Việt cho trường Đại học Công nghệ Thông tin.
Soạn {n} câu mức {muc} (độ khó {MUC[muc]}) thuộc chủ đề {cd}.

YÊU CẦU
- Chỉ dùng nội dung trong phần TÀI LIỆU. Không dùng kiến thức ngoài slide, không nhắc hệ thống phân tán, phân đoạn, giải thuật Bakery, CreateProcess.
- Mỗi câu có đúng 4 lựa chọn A, B, C, D và chỉ một lựa chọn đúng. Lựa chọn sai phải hợp lý, độ dài gần bằng lựa chọn đúng. Không dùng "tất cả đều đúng".
- {yc}
- Lời giải nêu rõ vì sao lựa chọn đúng là đúng và các lựa chọn khác sai. Không bịa câu trích slide.
- "slide" ghi đúng trang chứa căn cứ, chép y nguyên nhãn trong ngoặc vuông ở phần TÀI LIỆU, ví dụ "C1 tr.46". Không có trang nào chứa căn cứ thì không soạn câu đó.
- Viết tiếng Việt có dấu đầy đủ, viết hoa đúng chính tả. Không dùng ký hiệu Markdown.
- Không lặp ý các câu đã có.

THANG ĐỘ KHÓ: độ khó = 0,4 x nhận thức + 0,4 x bước tính + 0,05 x khái niệm + 0,15 x code/hình.
nhan_thuc: 1 nhớ, 2 hiểu, 3 vận dụng, 4 phân tích. Chấm đúng thực chất, không chấm cao để cho đủ mức. so_buoc: số bước tính toán bằng số, câu lý thuyết và câu tình huống luôn là 0. so_khai_niem: số kiến thức khác nhau cần biết. code_hinh: 1 nếu có code, bảng số liệu hoặc chuỗi trang, không thì 0.
dang: D1 khái niệm, D2 đúng/sai, D3 tính toán, D4 đọc code, D5 tổ hợp mệnh đề.

CÂU ĐÃ CÓ
{chr(10).join('- '+c for c in co)}

TÀI LIỆU
{chr(10).join(phan)}

Trả về đúng một đối tượng JSON:
{{"cau_hoi":[{{"noi_dung":"...","du_lieu_kem":"","lua_chon":{{"A":"...","B":"...","C":"...","D":"..."}},"dap_an":"A","loi_giai":"...","kien_thuc":"KTx.y","slide":"C1 tr.46","dang":"D1","nhan_thuc":3,"so_buoc":0,"so_khai_niem":1,"code_hinh":0,"ly_do_do_kho":"..."}}]}}""", dua

# ---------- sinh câu
def _so(x, a, b):
    try: return min(b, max(a, float(x)))
    except (TypeError, ValueError): return a

def _chuan(c):
    """Đưa các cách viết hay gặp của mô hình về đúng định dạng: lựa chọn dạng danh sách, đáp án "C. 9", kiến thức kèm tên."""
    if not isinstance(c, dict): return {}
    c = dict(c); lc = c.get('lua_chon')
    if isinstance(lc, list): lc = {k: (v.get('noi_dung') or v.get('text') or '') if isinstance(v, dict) else v for k, v in zip('ABCD', lc)}
    if not isinstance(lc, dict): lc = {}
    c['lua_chon'] = {str(k).strip().upper()[:1]: re.sub(r'^[A-D][.)]\s+', '', str(v).strip()) for k, v in lc.items()}
    c['lua_chon'] = {k: v for k, v in c['lua_chon'].items() if k in 'ABCD' and v}
    d = str(c.get('dap_an') if c.get('dap_an') is not None else '').strip(); m = re.match(r'([A-Da-d])(?:\b|$)', d)
    c['dap_an'] = m[1].upper() if m else next((k for k, v in c['lua_chon'].items() if v == d), d)
    m = re.search(r'KT\s*(\d\.\d+)', str(c.get('kien_thuc') or '')); c['kien_thuc'] = 'KT'+m[1] if m else c.get('kien_thuc')
    if isinstance(c.get('du_lieu_kem'), list): c['du_lieu_kem'] = '\n'.join(map(str, c['du_lieu_kem']))
    c['dang'] = str(c.get('dang') or '').strip().upper()[:2]
    for k in ('noi_dung', 'loi_giai'): c[k] = str(c.get(k) or '').replace('**', '').strip()
    return c
def trang_slide(s):
    """Các trang slide hợp lệ trong một trích dẫn, ví dụ "C5.2 tr.37-38; C5.3 tr.10"."""
    kq = []
    for ch, ds in re.findall(r'(C\d(?:\.\d)?) tr\.\s*([\d, -]+)', s or ''):
        for a, b in re.findall(r'(\d+)(?:-(\d+))?', ds):
            for t in range(int(a), min(int(b or a), int(a)+9)+1):
                if str(t) in SLIDE.get(ch, {}): kq.append((ch, str(t)))
    return kq

def co_dau(s):
    """Văn bản có dấu tiếng Việt hay không, để loại câu mô hình viết mất dấu."""
    chu = [x for x in s.lower() if x.isalpha()]
    return len(chu) < 15 or sum(x in 'àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ' for x in chu)/len(chu) > .08

def _loi(c, kts, cd):
    lc = c.get('lua_chon', {})
    return 'thiếu nội dung' if not c.get('noi_dung') else 'mất dấu tiếng Việt' if not co_dau(c['noi_dung']) else 'không đủ 4 lựa chọn' if len(lc) != 4 else \
        'có hai lựa chọn giống nhau' if len({x.lower() for x in lc.values()}) < 4 else 'đáp án không hợp lệ' if c.get('dap_an') not in lc else \
        'thiếu lời giải' if not c.get('loi_giai') else f"kiến thức {c.get('kien_thuc')} không thuộc {cd}" if c.get('kien_thuc') not in kts else ''

def _them(c, cd, muc, ncc, mh, san=None):
    """Ghi một câu mới ở trạng thái chờ duyệt."""
    stt = (mot("SELECT MAX(CAST(SUBSTR(ma,5) AS INTEGER)) AS n FROM cau_hoi WHERE nguon='LLM'")['n'] or 0)+1; ma = f'LLM-{stt:03d}'; p = c.get('kiem_tra') if isinstance(c.get('kiem_tra'), dict) else None
    dang = c['dang'] if c.get('dang') in DANG else 'D1'; nt, b, k, h = _so(c.get('nhan_thuc'), 1, 4), _so(c.get('so_buoc'), 0, 9), _so(c.get('so_khai_niem'), 1, 9), _so(c.get('code_hinh'), 0, 1)
    if dang in ('D1', 'D2', 'D5') and not p: b = 0      # câu lý thuyết không có bước tính
    kt = dict(mo_hinh=mh, nha_cung_cap=ncc, ly_do=str(c.get('ly_do_do_kho') or ''), ham=p, de_xuat=[nt, b, k, h])
    if san: kt['san'] = san
    them_cau(dict(ma=ma, mon='HDH', nguon='LLM', de_nguon=f'LLM ({mh})', noi_dung=c['noi_dung'], du_lieu_kem=str(c.get('du_lieu_kem') or '').strip(), hinh='',
        lua_chon=json.dumps(c['lua_chon'], ensure_ascii=False), dap_an=c['dap_an'], trang_thai_dap_an='AI đề xuất', loi_giai=c['loi_giai'], nguoi_duyet='', chu_de=cd, kien_thuc=c['kien_thuc'],
        slide=str(c.get('slide') or '').strip(), dang=dang, muc_nhan_thuc=nt, so_buoc_tinh=b, so_khai_niem=k, co_code_hinh=h, do_kho=do_kho(nt, b, k, h), thoi_gian=thoi_gian(dang, b),
        trang_thai_cau='chờ duyệt', nhom=ma, ghi_chu='', buoc_dap_an='chưa', buoc_trung='chưa', buoc_nguoi='chưa', kiem_tra=json.dumps(kt, ensure_ascii=False), muc_yeu_cau=muc, tao_luc=bay_gio()))
    return ma

def sinh(cd, muc, n, kt=None, kieu=None):
    kho = muc == 'khó'
    if kho:
        ds_kieu = [kieu] if kieu else chon_kieu(cd, n)
        if not ds_kieu: raise llm.LoiLLM(f'Mọi kiểu bài của {cd} đã đủ {GIOI_HAN_KIEU} câu. Loại bớt câu cũ hoặc chọn chủ đề khác.')
        nhac, ngan = nhac_kho(ds_kieu), nhac_kho(ds_kieu[:3])
    else: nhac, _ = soan_nhac(cd, muc, n, kt); ngan, _ = soan_nhac(cd, muc, min(n, 3), kt, 4500)
    d, ncc, mh = llm.goi('sinh_cau', nhac, ngan)
    ds = d if isinstance(d, list) else next((v for v in [d.get('cau_hoi'), *d.values()] if isinstance(v, list)), [d] if d.get('noi_dung') or d.get('tinh_huong') else None)
    if not isinstance(ds, list) or not ds: raise llm.LoiLLM('Mô hình trả lời nhưng không có câu hỏi nào.')
    kts = {r['ma'] for r in hoi('SELECT ma FROM kien_thuc WHERE chu_de=?', cd)}; moi, bo, da = [], [], set()
    for goc in ds[:n]:
        try:
            if kho:
                p = goc.get('kiem_tra'); k = ma_kieu(p); th = re.sub(r'\s+', ' ', str(goc.get('tinh_huong') or '').replace('**', '')).strip()
                if k not in ds_kieu: raise ValueError('sai kiểu bài được giao')
                if k in da: raise ValueError('lặp lại kiểu bài')
                if not th or not co_dau(th): raise ValueError('thiếu tình huống hoặc mất dấu tiếng Việt')
                c = dung_cau(p, th); da.add(k)
            else: c = _chuan(goc)
            loi = _loi(c, kts, cd)
        except (KeyError, TypeError, ValueError, IndexError, AttributeError) as e: loi = str(e) if isinstance(e, ValueError) else f'tham số thiếu hoặc sai ({type(e).__name__})'
        if loi: bo.append(loi.rstrip('.')); ghi('INSERT INTO cau_hong(luc,mo_hinh,chu_de,ly_do,noi_dung) VALUES(?,?,?,?,?)', bay_gio(), mh, cd, loi, json.dumps(goc, ensure_ascii=False)[:4000]); continue
        moi.append(_them(c, cd, muc, ncc, mh))
    csdl.nap_suy_dien()
    ghi_chu = f'Còn {len(ds_kieu)} kiểu bài chưa đủ câu nên mỗi lượt chỉ sinh {len(ds_kieu)} câu.' if kho and not kieu and len(ds_kieu) < n else 'Groq giới hạn độ dài nên mỗi lượt tối đa 3 câu.' if ncc == 'groq' and n > 3 else ''
    return dict(moi=moi, bo=bo, mo_hinh=mh, ghi_chu=ghi_chu)

def nap_san():
    """Nạp các câu soạn sẵn trong dulieu/cau-soan-san.json vào danh sách chờ duyệt. Câu đã nạp trước đó thì bỏ qua."""
    co = {json.loads(r['kiem_tra'] or '{}').get('san') for r in hoi("SELECT kiem_tra FROM cau_hoi WHERE nguon='LLM'")}; moi = []; f = json.loads((DULIEU/'cau-soan-san.json').read_text(encoding='utf-8'))
    for q in f['cau']:
        if q['id'] in co: continue
        c = dung_cau(q['kiem_tra'], q['tinh_huong']) if q.get('kiem_tra') else _chuan(q); moi.append(_them(c, q['chu_de'], q['muc'], 'claude', f['mo_hinh'], q['id']))
    csdl.nap_suy_dien(); return moi

def cap_nhat_cu():
    """Các lần cập nhật dữ liệu, mỗi lần chỉ chạy một lần trên một CSDL."""
    ghi('CREATE TABLE IF NOT EXISTS cap_nhat(ma TEXT PRIMARY KEY, luc TEXT)')
    for ma, viec in (('2026-12-23', _cap_nhat_1), ('2026-12-23b', _cap_nhat_2)):
        if mot('SELECT 1 FROM cap_nhat WHERE ma=?', ma): continue
        viec(); ghi('INSERT INTO cap_nhat VALUES(?,?)', ma, bay_gio()); csdl.nap_suy_dien(); luu_csv()

def _cap_nhat_1():
    """(1) LLM-007: nhóm đã đồng ý tính dãy wait, signal là có code. (2) Câu thay trang bị mất dấu tiếng Việt:
    viết lại phần chữ, giữ nguyên số liệu, lựa chọn và đáp án, rồi đưa về chờ duyệt."""
    for r in hoi("SELECT ma FROM cau_hoi WHERE nguon='LLM' AND trang_thai_cau='đạt'"):
        c = cau(r['ma']); p = c['kiem_tra'].get('ham')
        if c['ma'] == 'LLM-007' and c['co_code_hinh'] == 0: ghi('UPDATE cau_hoi SET co_code_hinh=1, do_kho=? WHERE ma=?', do_kho(c['muc_nhan_thuc'], c['so_buoc_tinh'], c['so_khai_niem'], 1), c['ma'])
        elif ma_kieu(p) in KIEU and not co_dau(c['noi_dung']):
            t = tinh(p); g = t['loi_giai']; ghi('UPDATE cau_hoi SET noi_dung=?, du_lieu_kem=?, loi_giai=? WHERE ma=?', f"Một tiến trình được cấp {p['so_khung']} khung trang trong bộ nhớ vật lý. {cau_hoi(p)}", ve(p), g(c['lua_chon'], c['dap_an']) if callable(g) else g, c['ma'])
            tra_lai(c['ma']); kiem_tra([c['ma']])

def _cap_nhat_2():
    """Người duyệt yêu cầu đổi "cờ hiệu" thành "semaphore" cho khớp slide. Chỉ đổi chữ trong nội dung, số liệu và đáp án giữ nguyên nên câu vẫn ở trạng thái đã duyệt."""
    for r in hoi("SELECT ma, noi_dung FROM cau_hoi WHERE nguon='LLM' AND ma IN ('LLM-032','LLM-033') AND de_nguon LIKE '%gemini-3.6-flash%'"):
        ghi('UPDATE cau_hoi SET noi_dung=? WHERE ma=?', r['noi_dung'].replace('cờ hiệu', 'semaphore').replace('Cờ hiệu', 'Semaphore'), r['ma'])

# ---------- bước 1: kiểm tra đáp án
def _khop_de(c, p):
    """Tham số của hàm có đúng là số liệu ghi trong đề hay không."""
    if (c['du_lieu_kem'] or '').strip() == ve(p).strip() and cau_hoi(p) in c['noi_dung']: return True
    de = f"{c['noi_dung']}\n{c['du_lieu_kem'] or ''}"
    if p['ham'] == 'ThayTrang' and p.get('hoi') in ('so_loi_trang', 'trang_hy_sinh', 'khung_trang'):
        ds, ch = [int(x) for x in re.findall(r'\d+', de)], [int(x) for x in p['chuoi']]; i = next((i for i in range(len(ds)-len(ch)+1) if ds[i:i+len(ch)] == ch), None)
        return i is not None and int(p['so_khung']) in ds[:i]+ds[i+len(ch):] and str(p['giai_thuat']).upper() in de.upper()
    if p['ham'] == 'GiaTriSemaphore':
        ten = '|'.join(sorted({re.escape(str(b)) for _, b in p['chuoi']}, key=len, reverse=True)); tt = list(re.finditer(rf'\b({ten})\b[^\n]{{0,12}}?\b(wait|signal)\s*\(', de, re.I))
        return bool(tt) and [(m[2].lower(), m[1].upper()) for m in tt][-len(p['chuoi']):] == [(str(a).lower(), str(b).upper()) for a, b in p['chuoi']] and int(p['khoi_tao']) in cac_so(re.sub(r'\d+[.)]\s*$', '', de[:tt[0].start()]))
    return False

def tinh_lai(c, p):
    """Trả về (đạt, câu giải thích, sửa được theo hàm hay không). Đạt là None khi không có hàm cho câu này."""
    if ma_kieu(p) not in KIEU: return None, '', False
    try:
        if not _khop_de(c, p): return False, 'Số liệu ghi trong đề không khớp với tham số đã đưa cho hàm, nên chưa kết luận được đáp án. Loại câu này hoặc sửa lại phần dữ liệu kèm.', False
        r = tinh(p); khop = [k for k, s in c['lua_chon'].items() if r['hop'](s)]
    except (KeyError, TypeError, ValueError, IndexError) as e: return False, str(e) if isinstance(e, ValueError) else f'Tham số kiểm tra không hợp lệ ({type(e).__name__}).', False
    dau = f"Hàm {r['ten']} cho kết quả: {r['noi']}. "
    if khop == [c['dap_an']]: return True, dau+f"Chỉ lựa chọn {c['dap_an']} đúng.", False
    return False, dau + (f"Lựa chọn đúng là {', '.join(khop)} chứ không phải {c['dap_an']}." if khop else 'Không lựa chọn nào đúng.'), len(khop) < 2

def sua_theo_ham(ma):
    """Người duyệt bấm nút này: đổi đáp án (hoặc nội dung lựa chọn đang là đáp án) và lời giải theo kết quả của hàm."""
    c = cau(ma)
    if not c or c['trang_thai_cau'] != 'chờ duyệt' or not c['kiem_tra'].get('ham'): raise ValueError('Câu này không sửa theo hàm được.')
    r = tinh(c['kiem_tra']['ham']); khop = [k for k, s in c['lua_chon'].items() if r['hop'](s)]; lc = dict(c['lua_chon']); da = c['dap_an']
    if len(khop) > 1: raise ValueError('Có hai lựa chọn cùng đúng, phải sửa bằng tay.')
    if khop: da = khop[0]
    else: lc[da] = r['dung']
    sua(ma, dict(lua_chon=lc, dap_an=da, loi_giai=r['loi_giai'](lc, da) if callable(r['loi_giai']) else r['loi_giai'])); return kiem_tra([ma])

def _ghi_dap_an(ma, kt, dat, muc):
    """Lưu cả các lần kiểm tra trước. Đạt khi số lần đạt nhiều hơn số lần không đạt, để không bấm lại đến khi đạt."""
    truoc = kt.get('dap_an_truoc', [])
    if kt.get('dap_an') and kt['dap_an'].get('cach') != 'hàm' and muc['cach'] != 'hàm': truoc = truoc+[kt['dap_an']]
    muc['dat'] = dat; kt['dap_an_truoc'] = truoc if muc['cach'] != 'hàm' else []; kt['dap_an'] = muc
    n = sum(1 if x.get('dat') else -1 for x in kt['dap_an_truoc']+[muc])
    _luu(ma, 'buoc_dap_an', 'đạt' if n > 0 else 'không đạt', kt)

def kiem_dap_an(ds):
    """Câu có hàm thì tính lại. Câu còn lại cho một LLM giải lại mà không thấy đáp án, ưu tiên bên khác bên đã sinh câu.
    LLM này còn trả lời trang slide được dẫn có chứa căn cứ hay không, và tự chấm mức nhận thức."""
    con = []
    for ma in ds:
        c = cau(ma); kt = c['kiem_tra']; dat, noi, sua_duoc = tinh_lai(c, kt['ham']) if kt.get('ham') else (None, '', False)
        if dat is not None: _ghi_dap_an(ma, kt, dat, dict(cach='hàm', cau=noi, sua_duoc=sua_duoc))
        elif not trang_slide(c['slide']): _ghi_dap_an(ma, dict(kt, dap_an_truoc=[], dap_an=None), False, dict(cach='slide', cau=f"Trích dẫn \"{c['slide'] or 'trống'}\" không phải trang slide có thật nên chưa giải lại. Sửa ô Trang slide theo dạng C2 tr.37 rồi kiểm tra lại."))
        else: con.append(c)
    if not con: return
    de = '\n\n'.join(f"### {c['ma']}\n{c['noi_dung']}\n{c['du_lieu_kem'] or ''}\n" + '\n'.join(f'{k}. {v}' for k, v in c['lua_chon'].items())
        + '\nĐOẠN SLIDE: ' + ' / '.join(SLIDE[a][b][:700] for a, b in trang_slide(c['slide'])[:3]) for c in con)
    nhac = f"""Giải các câu trắc nghiệm môn Hệ điều hành dưới đây. Với mỗi câu trả lời ba ý:
- dap_an: lựa chọn đúng nhất. Có từ hai lựa chọn đúng, hoặc không có lựa chọn nào đúng, thì ghi "0".
- can_cu: true nếu ĐOẠN SLIDE đi kèm thật sự chứa thông tin đủ để suy ra đáp án, false nếu phải dùng kiến thức không có trong đoạn đó. Xét chặt, nghi ngờ thì ghi false.
- nhan_thuc: 1 nếu chỉ cần nhớ định nghĩa hoặc tên gọi, 2 nếu cần hiểu và so sánh, 3 nếu phải áp dụng quy tắc vào số liệu hoặc tình huống mới, 4 nếu phải phân tích nhiều yếu tố.
Trả về đúng một đối tượng JSON: {{"tra_loi":[{{"ma":"LLM-001","dap_an":"A","can_cu":true,"nhan_thuc":2,"ly_do":"một câu ngắn"}}]}}

{de}"""
    d, ncc, mh = llm.goi('giai_lai', nhac, tranh=con[0]['kiem_tra'].get('nha_cung_cap'))
    tl = {x.get('ma'): x for x in ((d if isinstance(d, list) else d.get('tra_loi')) or []) if isinstance(x, dict)}
    for c in con:
        x = tl.get(c['ma'])
        if not x: continue
        dap = str(x.get('dap_an') or '').strip().upper()[:1]; khop = dap == c['dap_an']; cc = x.get('can_cu') is True
        _ghi_dap_an(c['ma'], c['kiem_tra'], khop and cc, dict(cach='LLM giải lại', mo_hinh=mh, cung_ben=ncc == c['kiem_tra'].get('nha_cung_cap'), can_cu=cc, nhan_thuc=int(_so(x.get('nhan_thuc'), 1, 4)),
            cau=f"{mh} giải lại mà không thấy đáp án, chọn {dap if dap in c['lua_chon'] else 'không lựa chọn nào'}, " + ('khớp' if khop else 'KHÔNG khớp') + f" đáp án {c['dap_an']}. "
                + ('Trang slide có căn cứ.' if cc else 'Trang slide KHÔNG đủ căn cứ.') + f" {str(x.get('ly_do') or '')}".rstrip()))

# ---------- bước 2: kiểm tra trùng lặp
def kiem_trung(ds):
    kho = hoi("SELECT ma, noi_dung, du_lieu_kem, lua_chon FROM cau_hoi WHERE NOT (nguon='LLM' AND trang_thai_cau='loại')")
    for k in kho: k['lua_chon'] = json.loads(k['lua_chon'] or '{}')
    ix = trunglap.ChiMuc(kho)
    for ma in ds:
        sau = {k['ma'] for k in kho if k['ma'].startswith('LLM-') and k['ma'] > ma}    # chỉ so với câu có trước, để câu sinh sau mới bị xem là trùng
        c = cau(ma); gan = ix.gan_nhat(c, bo=sau); kt = c['kiem_tra']; d = gan[0][0]
        k = ma_kieu(kt.get('ham')); cung, goc, gan_dang = [], [], []; kieu = ''
        if k in KIEU:      # cùng kiểu bài thì chỉ khác số liệu, dù chữ viết khác nhau
            cung = [r['ma'] for r in hoi("SELECT ma, kiem_tra FROM cau_hoi WHERE nguon='LLM' AND trang_thai_cau IN ('đạt','chờ duyệt') AND ma<? ORDER BY ma", ma) if ma_kieu(json.loads(r['kiem_tra'] or '{}').get('ham')) == k]
            goc = [KIEU[k]['goc']] if KIEU[k].get('goc') else []
            gan_dang = [] if cung or goc or k not in DANG_CHUNG else [r['ma'] for r in hoi("SELECT ma, kiem_tra FROM cau_hoi WHERE nguon='LLM' AND trang_thai_cau IN ('đạt','chờ duyệt') AND ma<? ORDER BY ma", ma) if DANG_CHUNG.get(ma_kieu(json.loads(r['kiem_tra'] or '{}').get('ham'))) == DANG_CHUNG[k]]
            if cung or goc: kieu = f"Cùng kiểu bài \"{KIEU[k]['ten']}\" với {', '.join(goc+cung)}, chỉ khác số liệu."
            if gan_dang: kieu = f"Cùng dạng {DANG_CHUNG[k]} với {', '.join(gan_dang)}, nên để chung nhóm."
            if len(cung) >= GIOI_HAN_KIEU: kieu += f' Kiểu này đã đủ {GIOI_HAN_KIEU} câu nên không nhận thêm.'
            gan = [g for g in gan if g[1] not in goc+cung+gan_dang]; gan = [(next((x for x, m in ix.gan_nhat(c, len(kho), sau) if m == q), 0), q) for q in (goc+cung+gan_dang)[:2]] + gan; gan = gan[:3]
        kt['trung'] = dict(gan=[dict(ma=m, diem=x, noi_dung=(cau(m)['noi_dung'] or '')[:220]) for x, m in gan], kieu=kieu, nhom=((goc+cung+gan_dang)[0] if goc+cung+gan_dang else '') if k in KIEU else None)
        _luu(ma, 'buoc_trung', 'trùng' if d >= trunglap.NGUONG_TRUNG and not kieu or len(cung) >= GIOI_HAN_KIEU else 'nghi trùng' if d >= trunglap.NGUONG_NGHI or kieu else 'đạt', kt)

def _luu(ma, cot, gt, kt): ghi(f'UPDATE cau_hoi SET {cot}=?, kiem_tra=? WHERE ma=?', gt, json.dumps(kt, ensure_ascii=False), ma)

def kiem_tra(ds):
    """Chạy bước 2 trước vì không cần mạng, rồi bước 1. Lỗi LLM ở bước 1 không làm mất kết quả bước 2."""
    kiem_trung(ds); loi = None
    try: kiem_dap_an(ds)
    except llm.LoiLLM as e: loi = str(e)
    csdl.nap_suy_dien(); return loi

# ---------- bước 3: người duyệt
def ds_cau(trang_thai='chờ duyệt'):
    from .giaithich import ten
    kq = []
    for r in hoi("SELECT ma FROM cau_hoi WHERE nguon='LLM' AND trang_thai_cau=? ORDER BY rowid DESC", trang_thai):
        c = cau(r['ma']); c['muc'] = xep_loai(c['do_kho']); c['ten_kt'] = ten(c['kien_thuc']); c['thieu'] = buoc_thieu(c); c['slide_chu'] = [dict(trang=f'{a} tr.{b}', chu=SLIDE[a][b]) for a, b in trang_slide(c['slide'])[:4]]; kq.append(c)
    return kq
def buoc_thieu(c): return [t for t, k in (('kiểm tra đáp án', 'buoc_dap_an'), ('kiểm tra trùng lặp', 'buoc_trung'), ('người duyệt', 'buoc_nguoi')) if c[k] != 'đạt']

def sua(ma, d):
    """Sửa nội dung thì bước 1 và 2 phải chạy lại. Sửa tiêu chí thì chỉ tính lại độ khó và thời gian."""
    c = cau(ma); noi = False
    if not c or c['trang_thai_cau'] != 'chờ duyệt': raise ValueError('Chỉ sửa được câu đang chờ duyệt.')
    for k in ('noi_dung', 'du_lieu_kem', 'lua_chon', 'dap_an'):
        if k in d and d[k] != c[k]: noi = True; ghi(f'UPDATE cau_hoi SET {k}=? WHERE ma=?', json.dumps(d[k], ensure_ascii=False) if k == 'lua_chon' else d[k], ma)
    if 'slide' in d and d['slide'] != c['slide'] and not c['kiem_tra'].get('ham'): noi = True
    for k in ('loi_giai', 'slide'):
        if k in d: ghi(f'UPDATE cau_hoi SET {k}=? WHERE ma=?', d[k], ma)
    if 'tieu_chi' in d:
        nt, b, k, h = [float(x) for x in d['tieu_chi']]; nt, b, k, h = _so(nt, 1, 4), _so(b, 0, 9), _so(k, 1, 9), _so(h, 0, 1); dang = d.get('dang') if d.get('dang') in DANG else c['dang']
        ghi('UPDATE cau_hoi SET muc_nhan_thuc=?, so_buoc_tinh=?, so_khai_niem=?, co_code_hinh=?, do_kho=?, dang=?, thoi_gian=? WHERE ma=?', nt, b, k, h, do_kho(nt, b, k, h), dang, thoi_gian(dang, b), ma)
    if noi: _lam_lai(ma)
    csdl.nap_suy_dien(); return noi

def _lam_lai(ma):
    kt = {k: v for k, v in cau(ma)['kiem_tra'].items() if k not in ('dap_an', 'dap_an_truoc', 'trung')}
    ghi("UPDATE cau_hoi SET buoc_dap_an='chưa', buoc_trung='chưa', buoc_nguoi='chưa', kiem_tra=? WHERE ma=?", json.dumps(kt, ensure_ascii=False), ma)
def tra_lai(ma):
    """Đưa câu đã duyệt về chờ duyệt, phải qua lại đủ ba bước. Đề đã ra trước đó không đổi."""
    c = cau(ma)
    if not c or c['nguon'] != 'LLM' or c['trang_thai_cau'] != 'đạt': raise ValueError('Chỉ đưa về chờ duyệt được câu LLM đã duyệt.')
    ghi("UPDATE cau_hoi SET trang_thai_cau='chờ duyệt', trang_thai_dap_an='AI đề xuất', nguoi_duyet='', nhom=ma WHERE ma=?", ma)
    _lam_lai(ma); csdl.nap_suy_dien(); luu_csv()

def duyet(ma, nguoi, khong_trung=False, nhom=None):
    c = cau(ma)
    if not c or c['trang_thai_cau'] != 'chờ duyệt': raise ValueError('Câu này không ở trạng thái chờ duyệt.')
    if not (nguoi or '').strip(): raise ValueError('Chọn người duyệt trước.')
    if c['buoc_dap_an'] != 'đạt': raise ValueError('Chưa qua bước kiểm tra đáp án nên chưa duyệt được.')
    if c['buoc_trung'] in ('trùng', 'chưa'): raise ValueError('Chưa qua bước kiểm tra trùng lặp nên chưa duyệt được.')
    if not trang_slide(c['slide']): raise ValueError('Ô Trang slide chưa ghi đúng trang có thật, ví dụ C2 tr.37.')
    if nhom is None: raise ValueError('Chọn nhóm tương đương: câu này hỏi ý mới hay cùng ý với một câu đã có?')
    kt = c['kiem_tra']
    if c['buoc_trung'] == 'nghi trùng':
        if not khong_trung: raise ValueError('Câu này giống một câu đã có. Đánh dấu ô xác nhận ở mục Kiểm tra trùng lặp nếu vẫn muốn giữ.')
        kt['trung']['xac_nhan'] = nguoi
    n = mot("SELECT nhom FROM cau_hoi WHERE ma=?", nhom) if nhom else None
    ghi("""UPDATE cau_hoi SET buoc_trung='đạt', buoc_nguoi='đạt', trang_thai_cau='đạt', trang_thai_dap_an='nhóm đã duyệt', nguoi_duyet=?, nhom=?, kiem_tra=? WHERE ma=?""",
        f"{nguoi} ({bay_gio()[:10]})", n['nhom'] if n else ma, json.dumps(kt, ensure_ascii=False), ma)
    csdl.nap_suy_dien(); luu_csv()
def bo(ma, nguoi=''):
    """Loại câu, rồi so trùng lại những câu đang chờ mà câu gần nhất chính là câu vừa loại."""
    ghi("UPDATE cau_hoi SET trang_thai_cau='loại', nguoi_duyet=? WHERE ma=? AND nguon='LLM' AND trang_thai_cau='chờ duyệt'", nguoi, ma)
    lai = [r['ma'] for r in hoi("SELECT ma FROM cau_hoi WHERE nguon='LLM' AND trang_thai_cau='chờ duyệt'") if ma in [g['ma'] for g in cau(r['ma'])['kiem_tra'].get('trung', {}).get('gan', [])]]
    if lai: kiem_trung(lai)
    csdl.nap_suy_dien()

# ---------- xuất câu LLM đã duyệt
def xuat_csv():
    """Câu LLM đã duyệt, cùng cột với cau-hoi.csv để ghép vào project."""
    from .giaithich import ten
    cot = (DULIEU/'cau-hoi.csv').open(encoding='utf-8-sig').readline().strip().split(','); f = io.StringIO(); w = csv.writer(f, lineterminator='\n'); w.writerow(cot)
    for r in hoi("SELECT * FROM cau_hoi WHERE nguon='LLM' AND trang_thai_cau='đạt' ORDER BY rowid"):
        lc = json.loads(r['lua_chon'])
        w.writerow([r['ma'], 'Hệ điều hành', r['de_nguon'], '', r['noi_dung'], r['du_lieu_kem'], '', *[lc.get(k, '') for k in 'ABCDEF'], r['dap_an'], r['trang_thai_dap_an'], r['loi_giai'], r['nguoi_duyet'],
            ten(r['chu_de']), ten(r['kien_thuc']), r['slide'], f"{r['dang']} {DANG[r['dang']]}", r['muc_nhan_thuc'], r['so_buoc_tinh'], r['so_khai_niem'], r['co_code_hinh'], r['do_kho'], r['thoi_gian'],
            'đạt', r['nhom'], 'Câu do LLM sinh, đã qua ba bước kiểm tra', ''])
    return f.getvalue()
def luu_csv():
    """Ghi ngay ra file cạnh CSDL, để tạo lại CSDL thì các câu đã duyệt không mất. File JSON giữ tham số hàm, nhờ đó vẫn đếm được số câu của mỗi kiểu bài."""
    if str(csdl.FILE_CSDL) == ':memory:': return
    csdl.FILE_CSDL.with_name('cau-hoi-llm.csv').write_text(xuat_csv(), encoding='utf-8-sig', newline='')
    kt = {r['ma']: json.loads(r['kiem_tra'] or '{}') for r in hoi("SELECT ma, kiem_tra FROM cau_hoi WHERE nguon='LLM' AND trang_thai_cau='đạt' ORDER BY rowid")}
    csdl.FILE_CSDL.with_name('cau-hoi-llm-kiem-tra.json').write_text(json.dumps(kt, ensure_ascii=False, indent=1), encoding='utf-8')
