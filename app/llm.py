"""Gọi LLM: Gemini, hết hạn mức hoặc lỗi thì chuyển sang mô hình kế tiếp trong dulieu/cau-hinh-llm.json (Groq là dự phòng).
Khóa API đọc từ file .env trên máy, chỉ gửi trong header tới đúng nhà cung cấp, không ghi vào CSDL, nhật ký hay trang web."""
import json, os, re, time
import requests
from dotenv import load_dotenv
from .csdl import DULIEU, bay_gio, ghi
from .suydien import GOC
load_dotenv(GOC/'.env')
CAU_HINH = json.loads((DULIEU/'cau-hinh-llm.json').read_text(encoding='utf-8'))
GEMINI = 'https://generativelanguage.googleapis.com/v1beta/models'
GROQ = 'https://api.groq.com/openai/v1'
KHOA_API = {'gemini': 'GEMINI_API_KEY', 'groq': 'GROQ_API_KEY'}
TEN_NCC = {'gemini': 'Gemini', 'groq': 'Groq'}
class LoiLLM(Exception):
    def __init__(s, cau, ma=0): super().__init__(cau); s.ma = ma

def _khoa(ncc): return (os.getenv(KHOA_API[ncc]) or '').strip()
def _loi(m):
    """Đổi mã lỗi HTTP thành câu dễ hiểu. Không đưa nội dung trả về vào thông báo, để khóa không lọt ra ngoài."""
    return {400: 'yêu cầu không hợp lệ hoặc khóa sai', 401: 'khóa không đúng', 403: 'khóa không có quyền', 404: 'không có mô hình này', 413: 'nội dung quá dài',
            429: 'hết hạn mức', 500: 'máy chủ lỗi', 503: 'máy chủ quá tải'}.get(m, f'lỗi HTTP {m}')

def _ma_loi(r):
    """Chỉ lấy mã lỗi ngắn (ví dụ json_validate_failed), không lấy nội dung."""
    try: m = str(r.json()['error'].get('code') or '')
    except (ValueError, KeyError, TypeError, AttributeError): return ''
    return f' ({m})' if re.fullmatch(r'[a-z_]{3,40}', m) else ''

def _goi(ncc, mo_hinh, nhac):
    cho = CAU_HINH['cho_toi_da_giay']
    if ncc == 'gemini':
        r = requests.post(f'{GEMINI}/{mo_hinh}:generateContent', headers={'x-goog-api-key': _khoa(ncc)}, timeout=cho,
            json={'contents': [{'parts': [{'text': nhac}]}], 'generationConfig': {'responseMimeType': 'application/json'}})
    else:
        r = requests.post(f'{GROQ}/chat/completions', headers={'Authorization': 'Bearer '+_khoa(ncc)}, timeout=cho,
            json={'model': mo_hinh, 'messages': [{'role': 'user', 'content': nhac}], 'reasoning_effort': 'low'})    # không ép JSON ở phía Groq, vì hay bị trả lỗi 400
    if r.status_code != 200: raise LoiLLM(_loi(r.status_code)+_ma_loi(r), r.status_code)
    d = r.json()
    if ncc == 'gemini':
        phan = (d.get('candidates') or [{}])[0].get('content', {}).get('parts', [])
        return ''.join(p.get('text', '') for p in phan if not p.get('thought'))
    return d['choices'][0]['message']['content']

def doc_json(s):
    s = re.sub(r'^```(?:json)?|```$', '', (s or '').strip(), flags=re.M).strip()
    try: return json.loads(s)
    except ValueError:
        i, j = s.find('{'), s.rfind('}')
        if i < 0 or j < i: raise LoiLLM('câu trả lời không phải JSON')
        try: return json.loads(s[i:j+1], strict=False)
        except ValueError: raise LoiLLM('câu trả lời không phải JSON')

def goi(viec, nhac, nhac_ngan=None, tranh=None):
    """Thử lần lượt các mô hình của một việc. Trả về (dữ liệu JSON, nhà cung cấp, mô hình).
    nhac_ngan: bản ngắn dùng cho Groq vì hạn mức token mỗi phút thấp. tranh: nhà cung cấp xếp sau cùng (để giải lại độc lập)."""
    ds = sorted(CAU_HINH[viec], key=lambda x: x[0] == tranh); loi = []
    for ncc, mh in ds:
        if not _khoa(ncc): loi.append(f'{TEN_NCC[ncc]}: chưa có khóa'); continue
        for lan in range(CAU_HINH['thu_lai_khi_qua_tai']+1):
            t = time.time(); lai = False
            try:
                d = doc_json(_goi(ncc, mh, nhac_ngan if ncc == 'groq' and nhac_ngan else nhac)); kq = 'được'
                return d, ncc, mh
            except LoiLLM as e: kq = str(e); lai = e.ma in (500, 503)     # quá tải thì chờ rồi thử lại
            except requests.Timeout: kq = 'quá thời gian chờ'
            except requests.RequestException as e: kq = f'không kết nối được ({type(e).__name__})'; lai = True
            except (KeyError, IndexError, TypeError): kq = 'câu trả lời thiếu dữ liệu'
            finally: ghi('INSERT INTO nhat_ky_llm(luc,viec,nha_cung_cap,mo_hinh,ket_qua,giay) VALUES(?,?,?,?,?,?)', bay_gio(), viec, ncc, mh, kq, round(time.time()-t, 1))
            if not lai: break
            if lan < CAU_HINH['thu_lai_khi_qua_tai']: time.sleep(4)
        loi.append(f'{TEN_NCC[ncc]} {mh}: {kq}')
    raise LoiLLM('Không mô hình nào trả lời. '+'; '.join(dict.fromkeys(loi)))

def thu_ket_noi():
    """Kiểm tra khóa bằng cách hỏi danh sách mô hình, không tốn lượt sinh câu."""
    kq = []
    for ncc in ('gemini', 'groq'):
        x = dict(ten=TEN_NCC[ncc], co_khoa=bool(_khoa(ncc)), duoc=False, cau='')
        if not x['co_khoa']: x['cau'] = f'Chưa có {KHOA_API[ncc]} trong file .env'
        else:
            try:
                if ncc == 'gemini': r = requests.get(GEMINI, params={'pageSize': 1000}, headers={'x-goog-api-key': _khoa(ncc)}, timeout=20)
                else: r = requests.get(GROQ+'/models', headers={'Authorization': 'Bearer '+_khoa(ncc)}, timeout=20)
                if r.status_code != 200: x['cau'] = _loi(r.status_code)
                else:
                    d = r.json(); co = {m['name'].split('/', 1)[-1] for m in d.get('models', [])} if ncc == 'gemini' else {m['id'] for m in d.get('data', [])}
                    dung = [m for n, m in CAU_HINH['sinh_cau'] if n == ncc]; thieu = [m for m in dung if m not in co]
                    x['duoc'] = len(thieu) < len(dung)
                    x['cau'] = 'Khóa dùng được, có ' + ', '.join(m for m in dung if m in co) if x['duoc'] else 'Khóa dùng được nhưng không có mô hình đã cấu hình'
            except requests.RequestException as e: x['cau'] = f'Không kết nối được ({type(e).__name__}), thường do mạng chập chờn. Thử lại sau vài giây.'
        kq.append(x)
    return kq
