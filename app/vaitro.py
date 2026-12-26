"""Hai vai trò: người dùng (không cần đăng nhập) và kỹ sư tri thức (có mật khẩu).
Nhóm tự đặt mật khẩu ở lần đầu, không có mật khẩu mặc định. File dulieu/mat-khau.json chỉ giữ bản băm. Quên mật khẩu thì xóa file này rồi đặt lại."""
import hashlib, hmac, json, secrets
from . import csdl

COOKIE = 'phien_ky_su'; THANH_VIEN = ('TV1', 'TV2', 'TV3', 'TV4'); LAN = 200_000; DAI_NHAT = 6
CHAN = ('/api/llm', '/api/tri-thuc', '/api/kiem-tra-luat', '/api/cau-hoi')   # chỉ kỹ sư tri thức gọi được
PHIEN = {}   # mã phiên -> thành viên, mất khi tắt máy chủ

def tep(): return csdl.DULIEU/'mat-khau.json'
def bam(mat_khau, muoi): return hashlib.pbkdf2_hmac('sha256', mat_khau.encode('utf-8'), bytes.fromhex(muoi), LAN).hex()
def da_dat(): return tep().exists()

def dat(mat_khau):
    if len(mat_khau) < DAI_NHAT: raise ValueError(f'Mật khẩu cần ít nhất {DAI_NHAT} ký tự.')
    muoi = secrets.token_hex(16)
    tep().write_text(json.dumps(dict(muoi=muoi, bam=bam(mat_khau, muoi))), encoding='utf-8')

def dung(mat_khau):
    try: d = json.loads(tep().read_text(encoding='utf-8')); return hmac.compare_digest(d['bam'], bam(mat_khau, d['muoi']))
    except (OSError, ValueError, KeyError, TypeError): raise ValueError('File dulieu/mat-khau.json bị hỏng. Xóa file này rồi đặt lại mật khẩu.')

def vao(nguoi):
    if nguoi not in THANH_VIEN: raise ValueError('Chọn thành viên trước.')
    ma = secrets.token_urlsafe(32); PHIEN[ma] = nguoi; return ma
def ra(ma): PHIEN.pop(ma, None)
def ai(ma): return PHIEN.get(ma) if ma else None
def can_quyen(duong): return any(duong == c or duong.startswith(c + '/') for c in CHAN)
