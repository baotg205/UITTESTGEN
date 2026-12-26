"""Phần dùng chung của bộ kiểm thử: chép dữ liệu ra thư mục tạm để không đụng tới dulieu/ thật."""
import atexit, shutil, sys, tempfile
from pathlib import Path
GOC = Path(__file__).resolve().parent.parent
if str(GOC) not in sys.path: sys.path.insert(0, str(GOC))
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

def ban_sao(ca_ma=False):
    """Bản sao tạm từ dữ liệu mẫu, không có cstt.db và mat-khau.json đang dùng. ca_ma: chép cả app/ và web/ để chạy máy chủ riêng."""
    T = Path(tempfile.mkdtemp(prefix='uittestgen-')); atexit.register(shutil.rmtree, T, ignore_errors=True)
    for ten in ('app', 'web', 'dulieu') if ca_ma else ('dulieu',):
        shutil.copytree(GOC/ten, T/ten, ignore=shutil.ignore_patterns('__pycache__', 'cstt.db*', 'cstt-truoc*', 'mat-khau.json'))
    return T

def dung_ban_sao():
    """Cho gói app trong tiến trình này dùng bản sao tạm."""
    from app import csdl
    T = ban_sao(); csdl.DULIEU = T/'dulieu'; csdl.FILE_CSDL = T/'dulieu'/'cstt.db'
    return T
