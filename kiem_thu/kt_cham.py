"""60 bài trả lời ngẫu nhiên: điểm hệ thống chấm phải bằng điểm tính lại từ đáp án trong CSDL."""
import random
import chung; chung.dung_ban_sao()
from app import csdl, de, hocvien, main
main.mo(); rd = random.Random(60); lech = 0
for i in range(60):
    d, _ = de.tao_de(rd.choice([10, 20, 30, 40]), rd.choice(['Dễ', 'Trung bình', 'Khó']), None, None, i+1); x = de.doc_de(d, True)
    tl = {c['ma']: rd.choice([*c['lua_chon'], None]) for c in x['cau']}; b = hocvien.ket_qua(hocvien.cham(d, tl))
    dung = 0
    for c in x['cau']:
        if tl[c['ma']] == csdl.mot('SELECT dap_an FROM cau_hoi WHERE ma=?', c['ma'])['dap_an']: dung += 1
    lech += b['bai']['so_dung'] != dung or abs(b['bai']['diem'] - 10*dung/len(x['cau'])) > .005001 or sum(t['dung'] for t in b['chu_de']) != dung
print(f'{60-lech}/60 bài chấm đúng'); raise SystemExit(lech > 0)
