"""Chạy cả bộ kiểm thử rồi in bảng tổng kết. Thêm --mo-phong để chạy cả phần 200 sinh viên mô phỏng (vài phút)."""
import os, subprocess, sys, time
import chung
VIEC = ['kt_ham.py', 'kt_luat.py', 'kt_de.py', 'kt_cham.py', 'may_chu.py', 'giao_dien.py', 'danh_gia_do_kho.py'] + (['mo_phong.py'] if '--mo-phong' in sys.argv else [])
kq = []
for f in VIEC:
    print(f'\n=== {f}', flush=True); t = time.time()
    r = subprocess.run([sys.executable, str(chung.GOC/'kiem_thu'/f)], cwd=chung.GOC, env={**os.environ, 'PYTHONUTF8': '1'}, capture_output=True, text=True, encoding='utf-8')
    print((r.stdout+(r.stderr if r.returncode else '')).rstrip()); kq.append((f, r.returncode == 0, time.time()-t))
print('\n=== Tổng kết')
for f, dat, giay in kq: print(f"{'ĐẠT' if dat else 'SAI'}  {f}  ({giay:.0f} giây)")
raise SystemExit(not all(k[1] for k in kq))
