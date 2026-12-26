"""Kiểm tra tập luật: luật thừa, điều kiện thừa, vòng lặp, mâu thuẫn, phủ kín."""
import chung
from app import kiemluat
from app.suydien import RULES
kq = kiemluat.kiem_tra()
for k in kq: print(f"{'ĐẠT' if k['dat'] else 'SAI'}  {k['ten']}: {k['kq']}")
assert len(RULES) == 19 and len({r['ma'] for r in RULES}) == 19
print(f"{sum(k['dat'] for k in kq)}/{len(kq)} phép kiểm tra đạt trên {len(RULES)} luật")
raise SystemExit(not all(k['dat'] for k in kq))
