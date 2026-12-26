"""Sinh viên MÔ PHỎNG theo mô hình IRT ba tham số, có đoán mò. Không phải người thật.
P(đúng) = c + (1 - c) / (1 + exp(-a(θ - b))), với b = 4 · độ khó - 2, a = 1, c = 1 / số lựa chọn (giả định, duyệt ngày 23/12/2026).
Chỉ dùng để kiểm thử chấm điểm, đánh giá năng lực và chọn câu. Không dùng để đánh giá độ khó."""
import json, math, random
from .csdl import ghi, bay_gio
NHAN = 'mô phỏng'; A = 1.0
def xac_suat(theta, do_kho, so_lua_chon, doan=True):
    c = 1/so_lua_chon if doan else 0
    return c + (1-c)/(1+math.exp(-A*(theta-(4*do_kho-2))))
def tra_loi(rd, theta, cau):
    """theta: năng lực theo chủ đề. cau: {ma, chu_de, do_kho, lua_chon, dap_an}."""
    if rd.random() < xac_suat(theta[cau['chu_de']], cau['do_kho'], len(cau['lua_chon'])): return cau['dap_an']
    return rd.choice([k for k in cau['lua_chon'] if k != cau['dap_an']])

MAU = [('Mô phỏng 1 (yếu CD5, CD7)', dict(CD5=-4.0, CD7=-4.5), 1.0, 11), ('Mô phỏng 2 (trung bình)', {}, -.4, 22), ('Mô phỏng 3 (khá, yếu CD8)', dict(CD8=-4.0), 1.8, 33)]
def lam_de(d):
    """Cho sinh viên mô phỏng của đề này làm bài. Chỉ dùng được với sinh viên có nhãn "mô phỏng"."""
    from . import de, hocvien
    x = de.doc_de(d, True); sv = x and x['sinh_vien']
    if not sv or sv['nhan'] != NHAN: return None
    theta = json.loads(sv['nang_luc_mo_phong']); rd = random.Random(f"{sv['id']}-{d}-{len(x['bai'])}")
    return hocvien.cham(d, {c['ma']: tra_loi(rd, theta, c) for c in x['cau']}, round(sum(c['thoi_gian'] for c in x['cau'])*rd.uniform(.5, .95)))

def tao_mau(so_de=3):
    """Ba sinh viên mô phỏng có sẵn vài lần thi để demo màn hình kết quả."""
    from . import de
    for ten, rieng, chung, hat in MAU:
        theta = {f'CD{i}': rieng.get(f'CD{i}', chung) for i in range(1, 9)}
        sv = ghi('INSERT INTO sinh_vien(ten,nhan,nang_luc_mo_phong,tao_luc) VALUES(?,?,?,?)', ten, NHAN, json.dumps(theta), bay_gio())
        for k in range(so_de): lam_de(de.tao_de(30, 'Trung bình', None, sv, hat*100+k)[0])
