"""Các kiểu bài tính được bằng hàm trong Funcs. LLM nghĩ tình huống và số liệu, hệ thống dựng câu hỏi, lựa chọn, đáp án và lời giải từ hàm.
Mỗi kiểu có mã "Hàm.kiểu hỏi". Hai câu cùng kiểu chỉ khác số liệu thì thuộc cùng nhóm tương đương."""
import random, re
from .ham import ThayTrang, GiaTriSemaphore, TapLamViec, MoPhongDongBo

GIOI_HAN_KIEU = 3    # mỗi kiểu bài giữ tối đa 3 câu LLM, để ngân hàng không đầy câu chỉ thay số
def cac_so(s): return [int(x) for x in re.findall(r'-?\d+', s.replace('−', '-'))]
def loi_trang(gt, ch, k): return sum(x[1] for x in ThayTrang(gt, ch, k))
CH = '"chuoi":[số trang, từ 10 đến 16 số]'
LENH = '"semaphore":{"S":0},"tien_trinh":{"P1":[["in","A"],["signal","S"]],"P2":[["wait","S"],["in","B"]]}'

KIEU = {
 'ThayTrang.so_loi_trang': dict(cd='CD8', kt='KT8.3', dang='D3', kn=1, slide={'FIFO': 'C8 tr.22', 'OPT': 'C8 tr.25', 'LRU': 'C8 tr.26'}, ten='đếm lỗi trang', y='đếm tổng số lỗi trang của một giải thuật', mau='{"ham":"ThayTrang","hoi":"so_loi_trang","giai_thuat":"FIFO, LRU hoặc OPT","so_khung":3,'+CH+'}', goc='CK-2223-2-16'),
 'ThayTrang.trang_hy_sinh': dict(cd='CD8', kt='KT8.3', dang='D3', kn=1, slide={'FIFO': 'C8 tr.22', 'OPT': 'C8 tr.25', 'LRU': 'C8 tr.26'}, ten='tìm trang hy sinh', y='tìm trang bị thay khi truy xuất trang tai_trang lần đầu', mau='{"ham":"ThayTrang","hoi":"trang_hy_sinh","giai_thuat":"FIFO, LRU hoặc OPT","so_khung":3,'+CH+',"tai_trang":5}', goc='CK-2223-2-15'),
 'ThayTrang.khung_trang': dict(cd='CD8', kt='KT8.3', dang='D3', kn=1, slide={'FIFO': 'C8 tr.22', 'OPT': 'C8 tr.25', 'LRU': 'C8 tr.26'}, ten='các trang còn trong khung', y='tìm các trang còn trong khung sau cả chuỗi', mau='{"ham":"ThayTrang","hoi":"khung_trang","giai_thuat":"FIFO, LRU hoặc OPT","so_khung":3,'+CH+'}'),
 'ThayTrang.so_sanh': dict(cd='CD8', kt='KT8.3', dang='D3', kn=3, slide='C8 tr.22, 25-26', ten='so sánh ba giải thuật', y='so số lỗi trang của FIFO, LRU, OPT trên cùng một chuỗi để chọn giải thuật. Chọn chuỗi sao cho ba kết quả khác nhau', mau='{"ham":"ThayTrang","hoi":"so_sanh","so_khung":3,'+CH+'}'),
 'ThayTrang.them_khung': dict(cd='CD8', kt='KT8.3', dang='D3', kn=2, slide='C8 tr.22, 24', ten='tăng số khung trang', y='cho biết số lỗi trang thay đổi ra sao khi tăng thêm khung trang, có thể gặp nghịch lý Belady', mau='{"ham":"ThayTrang","hoi":"them_khung","giai_thuat":"FIFO","so_khung":3,"so_khung_moi":4,'+CH+'}'),
 'ThayTrang.khung_nho_nhat': dict(cd='CD8', kt='KT8.4', dang='D3', kn=2, slide='C8 tr.26, 29', ten='số khung trang nhỏ nhất', y='tìm số khung trang ít nhất để số lỗi trang không vượt quá toi_da', mau='{"ham":"ThayTrang","hoi":"khung_nho_nhat","giai_thuat":"LRU hoặc OPT","toi_da":7,'+CH+'}'),
 'TapLamViec.thrashing': dict(cd='CD8', kt='KT8.5', dang='D3', kn=2, slide='C8 tr.35-37', ten='tập làm việc và thrashing', y='tính tổng kích thước tập làm việc D của 2 đến 3 tiến trình rồi so với số khung trang m để kết luận có thrashing hay không', mau='{"ham":"TapLamViec","hoi":"thrashing","delta":5,"so_khung":8,"tien_trinh":{"P1":[8 số trang],"P2":[8 số trang]}}'),
 'GiaTriSemaphore.gia_tri_va_so_doi': dict(cd='CD5', kt='KT5.6', dang='D4', kn=1, slide='C5.2 tr.31', ten='giá trị semaphore', y='tính giá trị cuối của S và số tiến trình đang đợi', mau='{"ham":"GiaTriSemaphore","hoi":"gia_tri_va_so_doi","khoi_tao":2,"chuoi":[["wait","P1"],["signal","P2"]]}'),
 'GiaTriSemaphore.tien_trinh_doi': dict(cd='CD5', kt='KT5.6', dang='D4', kn=1, slide='C5.2 tr.31', ten='tiến trình còn đợi', y='tìm các tiến trình còn nằm trong hàng đợi', mau='{"ham":"GiaTriSemaphore","hoi":"tien_trinh_doi","khoi_tao":1,"chuoi":[["wait","P1"],["signal","P2"]]}'),
 'GiaTriSemaphore.gia_tri': dict(cd='CD5', kt='KT5.6', dang='D4', kn=1, slide='C5.2 tr.31', ten='giá trị cuối của semaphore', y='tính giá trị cuối của S', mau='{"ham":"GiaTriSemaphore","hoi":"gia_tri","khoi_tao":1,"chuoi":[["wait","P1"],["signal","P2"]]}'),
 'MoPhongDongBo.khong_in_duoc': dict(cd='CD5', kt='KT5.6', dang='D4', kn=2, slide='C5.2 tr.34', ten='thứ tự in không thể xảy ra', y='2 đến 3 tiến trình in các chữ cái KHÁC NHAU (mỗi chữ một lần, tổng 4 đến 6 chữ), có semaphore ràng buộc một phần thứ tự; hỏi chuỗi nào không thể in ra', mau='{"ham":"MoPhongDongBo","hoi":"khong_in_duoc",'+LENH+'}'),
 'MoPhongDongBo.in_duoc': dict(cd='CD5', kt='KT5.6', dang='D4', kn=2, slide='C5.3 tr.14', ten='thứ tự in có thể xảy ra', y='2 đến 3 tiến trình in các chữ cái KHÁC NHAU (mỗi chữ một lần, tổng 4 đến 6 chữ), hai tiến trình chờ lẫn nhau tại một điểm hẹn; hỏi chuỗi nào có thể in ra', mau='{"ham":"MoPhongDongBo","hoi":"in_duoc",'+LENH+'}'),
 'MoPhongDongBo.khoi_tao': dict(cd='CD5', kt='KT5.6', dang='D4', kn=2, slide='C5.2 tr.34-35', ten='chọn giá trị khởi tạo', y='hai tiến trình phối hợp bằng 2 semaphore để luôn in đúng chuỗi "dich"; hỏi phải khởi tạo các semaphore bằng bao nhiêu (trường semaphore ghi giá trị đúng, chỉ dùng 0 và 1)', mau='{"ham":"MoPhongDongBo","hoi":"khoi_tao","dich":"ABAB",'+LENH+'}'),
 'MoPhongDongBo.gia_tri_cuoi': dict(cd='CD5', kt='KT5.1', dang='D4', kn=2, slide='C5.1 tr.11, 15', ten='race condition', y='2 tiến trình cùng cập nhật một biến chia sẻ mà không đồng bộ, mỗi phép cập nhật tách thành load, add, store; hỏi các giá trị cuối có thể có', mau='{"ham":"MoPhongDongBo","hoi":"gia_tri_cuoi","semaphore":{},"bien":{"ve":10},"tien_trinh":{"P1":[["load","ve"],["add",3],["store","ve"]],"P2":[["load","ve"],["add",-2],["store","ve"]]}}'),
 'MoPhongDongBo.het_deadlock': dict(cd='CD5', kt='KT5.6', dang='D4', kn=2, slide='C5.2 tr.40-41', ten='sửa thứ tự lệnh để hết deadlock', y='3 tiến trình giữ hai semaphore S = 1, Q = 1 theo thứ tự khác nhau nên có thể deadlock; hỏi đổi chỗ hai lệnh nào thì hết deadlock. Trường doi có 4 cách [tiến trình, vị trí lệnh, vị trí lệnh], đúng một cách làm hết deadlock', mau='{"ham":"MoPhongDongBo","hoi":"het_deadlock","semaphore":{"S":1,"Q":1},"tien_trinh":{"P1":[["wait","S"],["wait","Q"],["signal","Q"],["signal","S"]]},"doi":[["P1",0,1],["P2",0,1],["P3",0,1],["P2",2,3]]}'),
}
# Kiểu khác tên nhưng cùng một ý: gợi ý chung nhóm tương đương để L16 không lấy hai câu vào một đề
DANG_CHUNG = {'GiaTriSemaphore.gia_tri_va_so_doi': 'tính theo một dãy wait, signal', 'GiaTriSemaphore.tien_trinh_doi': 'tính theo một dãy wait, signal', 'GiaTriSemaphore.gia_tri': 'tính theo một dãy wait, signal',
    'MoPhongDongBo.khong_in_duoc': 'xét thứ tự in có thể xảy ra', 'MoPhongDongBo.in_duoc': 'xét thứ tự in có thể xảy ra'}
def ma_kieu(p): return f"{p.get('ham')}.{p.get('hoi')}" if isinstance(p, dict) else ''
def slide(p): s = KIEU[ma_kieu(p)]['slide']; return s if isinstance(s, str) else s[str(p['giai_thuat']).upper()]

def _lenh(l, x): return {'in': f'printf("{x}");', 'wait': f'wait({x});', 'signal': f'signal({x});', 'load': f'reg = {x};', 'store': f'{x} = reg;'}.get(l) or f"reg = reg {'+' if int(x) >= 0 else '-'} {abs(int(x))};"
def _tt(p): return {str(k): [[str(a), b] for a, b in v] for k, v in p['tien_trinh'].items()}
def ve(p):
    """Phần dữ liệu kèm theo câu hỏi, in ra từ tham số nên luôn khớp với phép tính."""
    if p['ham'] == 'ThayTrang':
        k = '' if p['hoi'] == 'khung_nho_nhat' else f"Số khung trang: {p['so_khung']}, ban đầu đều trống\n"
        return k+'Chuỗi truy xuất trang: '+', '.join(map(str, p['chuoi']))
    if p['ham'] == 'TapLamViec': return f"Số khung trang của hệ thống: m = {p['so_khung']}\nKhoảng thời gian tham chiếu: Δ = {p['delta']}\n" + '\n'.join(f"Chuỗi truy xuất của {k}: {', '.join(map(str, v))}" for k, v in p['tien_trinh'].items())
    if p['ham'] == 'GiaTriSemaphore': return f"S = {p['khoi_tao']}\n" + '\n'.join(f'{i}. {q}: {t}(S)' for i, (t, q) in enumerate(p['chuoi'], 1))
    d = []
    if p.get('semaphore'): d.append('semaphore '+', '.join(p['semaphore'] if p['hoi'] == 'khoi_tao' else [f'{k} = {v}' for k, v in p['semaphore'].items()])+';')
    if p.get('bien'): d.append('int '+', '.join(f'{k} = {v}' for k, v in p['bien'].items())+';   // biến chia sẻ, reg là thanh ghi riêng của mỗi tiến trình')
    return '\n'.join(d)+'\n\n'+'\n\n'.join(f'{k}:\n'+'\n'.join('    '+_lenh(*l) for l in v) for k, v in _tt(p).items())

def cau_hoi(p):
    h = ma_kieu(p); gt = str(p.get('giai_thuat', '')).upper()
    return {'ThayTrang.so_loi_trang': f'Dùng giải thuật {gt}, có tất cả bao nhiêu lỗi trang?', 'ThayTrang.trang_hy_sinh': f"Dùng giải thuật {gt}, khi truy xuất trang {p.get('tai_trang')} lần đầu tiên thì trang nào bị thay?",
        'ThayTrang.khung_trang': f'Dùng giải thuật {gt}, sau khi xong cả chuỗi thì trong các khung còn những trang nào?', 'ThayTrang.so_sanh': 'Số lỗi trang của ba giải thuật FIFO, LRU, OPT lần lượt là bao nhiêu?',
        'ThayTrang.them_khung': f"Dùng giải thuật {gt}. Nếu tăng số khung trang từ {p.get('so_khung')} lên {p.get('so_khung_moi')} thì số lỗi trang thay đổi như thế nào?",
        'ThayTrang.khung_nho_nhat': f"Dùng giải thuật {gt}, các khung ban đầu trống. Cần cấp ít nhất bao nhiêu khung trang để số lỗi trang không quá {p.get('toi_da')}?",
        'TapLamViec.thrashing': 'Xét tại thời điểm cuối chuỗi, tổng kích thước tập làm việc D bằng bao nhiêu và có xảy ra thrashing không?',
        'GiaTriSemaphore.gia_tri_va_so_doi': 'Sau dãy thao tác dưới đây, S bằng bao nhiêu và có mấy tiến trình đang đợi?', 'GiaTriSemaphore.tien_trinh_doi': 'Sau dãy thao tác dưới đây, những tiến trình nào còn đang đợi?', 'GiaTriSemaphore.gia_tri': 'Sau dãy thao tác dưới đây, S bằng bao nhiêu?',
        'MoPhongDongBo.khong_in_duoc': 'Chuỗi nào dưới đây KHÔNG thể được in ra?', 'MoPhongDongBo.in_duoc': 'Chuỗi nào dưới đây có thể được in ra?', 'MoPhongDongBo.khoi_tao': f"Phải khởi tạo các semaphore như thế nào để luôn in ra đúng chuỗi {p.get('dich')}?",
        'MoPhongDongBo.gia_tri_cuoi': f"Sau khi các tiến trình chạy xong, {next(iter(p.get('bien') or {'x': 0}))} có thể nhận những giá trị nào?", 'MoPhongDongBo.het_deadlock': 'Đoạn mã dưới đây có thể gây deadlock. Thay đổi nào làm hệ thống không còn khả năng deadlock?'}[h]

def _khung(gt, ch, k):
    ds = []
    for t, l, h in ThayTrang(gt, ch, k):
        if h is not None: ds.remove(h)
        if l: ds.append(t)
    return sorted(ds)
def _vet(gt, ch, k): return '; '.join(f'{t} ' + ('có sẵn' if not l else 'lỗi trang' + (f', thay {h}' if h is not None else '')) for t, l, h in ThayTrang(gt, ch, k))
def _doi_cho(tt, d): v = {k: list(x) for k, x in tt.items()}; q, i, j = str(d[0]), int(d[1]), int(d[2]); v[q][i], v[q][j] = v[q][j], v[q][i]; return v
def _truoc(ds):
    """Các cặp chữ (x, y) mà x luôn in trước y trong mọi chuỗi in được."""
    chu = next(iter(ds)); return {(x, y) for x in chu for y in chu if x != y and all(s.index(x) < s.index(y) for s in ds)}
def _pham(s, tr): return next((f'{y} đứng trước {x}, trong khi {x} luôn được in trước {y}' for x, y in sorted(tr) if s.index(y) < s.index(x)), '')

def tinh(p):
    """Trả về dict(ten, noi, dung, hop, nhieu, loi_giai): kết quả của hàm, chữ của lựa chọn đúng, hàm so một lựa chọn, các lựa chọn nhiễu, lời giải."""
    h = ma_kieu(p)
    if h not in KIEU: raise ValueError('Kiểu bài này không có hàm kiểm tra.')
    if p['ham'] == 'ThayTrang':
        ch = [int(x) for x in p['chuoi']]; gt = str(p.get('giai_thuat', 'FIFO')).upper(); k = int(p.get('so_khung') or 0)
        if gt not in ('FIFO', 'LRU', 'OPT') or not 8 <= len(ch) <= 20 or (h != 'ThayTrang.khung_nho_nhat' and not 2 <= k <= 6): raise ValueError('Số liệu thay trang không hợp lệ.')
        ten = f'ThayTrang({gt}, {k} khung)'; vet = f'Dùng {gt} với {k} khung trang, lần lượt: {_vet(gt, ch, k)}.' if k else ''
        if p['hoi'] == 'so_loi_trang':
            n = loi_trang(gt, ch, k); return dict(ten=ten, noi=f'{n} lỗi trang', dung=str(n), hop=lambda s: cac_so(s)[:1] == [n], nhieu=[str(x) for x in (*[loi_trang(g, ch, k) for g in ('FIFO', 'LRU', 'OPT')], n+1, n-1, n+2) if x != n and x > 0], loi_giai=f'{vet} Tổng cộng {n} lỗi trang.')
        if p['hoi'] == 'trang_hy_sinh':
            i = ch.index(int(p['tai_trang'])); hy = ThayTrang(gt, ch, k)[i][2]
            if hy is None: raise ValueError(f"Truy xuất trang {p['tai_trang']} lần đầu không phải thay trang nào.")
            return dict(ten=ten, noi=f'thay trang {hy}', dung=str(hy), hop=lambda s: cac_so(s)[:1] == [hy], nhieu=[str(x) for x in [*_khung(gt, ch[:i], k), *sorted(set(ch))] if x not in (hy, ch[i])], loi_giai=f'{vet} Khi truy xuất trang {ch[i]} lần đầu, trang {hy} bị thay.')
        if p['hoi'] == 'khung_trang':
            kh = _khung(gt, ch, k); v = lambda d: ', '.join(map(str, d)); tr = sorted(set(ch)); rd = random.Random(str(ch)); khac = [_khung(g, ch, k) for g in ('FIFO', 'LRU', 'OPT')]+[sorted(rd.sample(tr, len(kh))) for _ in range(12)]
            return dict(ten=ten, noi='còn các trang '+v(kh), dung=v(kh), hop=lambda s: sorted(cac_so(s)) == kh, nhieu=[v(x) for x in khac if x != kh], loi_giai=f'{vet} Các trang còn lại: {v(kh)}.')
        if p['hoi'] == 'so_sanh':
            a = [loi_trang(g, ch, k) for g in ('FIFO', 'LRU', 'OPT')]; v = lambda d: f'FIFO {d[0]}, LRU {d[1]}, OPT {d[2]}'
            if len(set(a)) < 2: raise ValueError('Ba giải thuật cho cùng số lỗi trang nên câu hỏi không phân biệt được.')
            return dict(ten=f'ThayTrang(FIFO, LRU, OPT, {k} khung)', noi=v(a), dung=v(a), hop=lambda s: cac_so(s)[:3] == a, nhieu=[v(x) for x in ([a[1], a[0], a[2]], [a[0], a[1]+1, a[2]], [a[0]+1, a[1], a[2]], [a[0], a[1], a[2]+1], [a[0]-1, a[1], a[2]]) if x != a],
                loi_giai=f'FIFO: {_vet("FIFO", ch, k)}, tổng {a[0]}. LRU: {_vet("LRU", ch, k)}, tổng {a[1]}. OPT: {_vet("OPT", ch, k)}, tổng {a[2]}.')
        if p['hoi'] == 'them_khung':
            k2 = int(p['so_khung_moi']); a = (loi_trang(gt, ch, k), loi_trang(gt, ch, k2))
            if not k < k2 <= 7: raise ValueError('Số khung mới phải lớn hơn số khung cũ.')
            v = lambda d: f'Không đổi, vẫn là {d[0]}' if d[0] == d[1] else f"{'Giảm' if d[1] < d[0] else 'Tăng'} từ {d[0]} {'xuống' if d[1] < d[0] else 'lên'} {d[1]}"
            return dict(ten=f'ThayTrang({gt}, {k} và {k2} khung)', noi=v(a).lower(), dung=v(a), hop=lambda s: (cac_so(s)*2)[:2] == list(a), nhieu=[v(x) for x in ((a[0], 2*a[0]-a[1]), (a[0], a[0]), (a[0], a[0]-2), (a[0], a[0]+2), (a[0], a[0]-3)) if x != a and x[1] > 0],
                loi_giai=f'Với {k} khung: {_vet(gt, ch, k)}, tổng {a[0]}. Với {k2} khung: {_vet(gt, ch, k2)}, tổng {a[1]}.' + (' Thêm khung mà lỗi trang tăng, đây là nghịch lý Belady.' if a[1] > a[0] else ''))
        m = int(p['toi_da']); bang = {i: loi_trang(gt, ch, i) for i in range(1, 8)}; n = next((i for i, x in bang.items() if x <= m), None)
        if not n or n == 1: raise ValueError('Giới hạn lỗi trang không hợp lý với chuỗi này.')
        return dict(ten=f'ThayTrang({gt}, 1 đến 7 khung)', noi=f'{n} khung trang', dung=str(n), hop=lambda s: cac_so(s)[:1] == [n], nhieu=[str(x) for x in (n+1, n-1, n+2, n+3) if x > 0], loi_giai='Số lỗi trang theo số khung: ' + '; '.join(f'{i} khung {x} lỗi' for i, x in bang.items() if i <= n+1) + f'. Ít nhất {n} khung thì không quá {m} lỗi trang.')
    if p['ham'] == 'TapLamViec':
        tt = {k: [int(x) for x in v] for k, v in p['tien_trinh'].items()}; dl, m = int(p['delta']), int(p['so_khung'])
        if not 2 <= dl <= 12 or any(len(v) < dl for v in tt.values()) or not 1 <= len(tt) <= 4: raise ValueError('Số liệu tập làm việc không hợp lệ.')
        ws = {k: TapLamViec(v, dl) for k, v in tt.items()}; D = sum(map(len, ws.values())); v = lambda d: f"D = {d}, {'có' if d > m else 'không'} thrashing"; n = lambda d: f"D = {d}, {'không' if d > m else 'có'} thrashing"
        tong = sum(len(set(x)) for x in tt.values())
        return dict(ten=f'TapLamViec(Δ = {dl})', noi=v(D), dung=v(D), hop=lambda s: cac_so(s)[:1] == [D] and ('không' in s.lower()) == (D <= m), nhieu=[*([v(tong)] if tong != D else []), n(D), v(D+1), v(D-1), v(D+2)],
            loi_giai='Mỗi tập làm việc gồm các trang khác nhau trong ' + f'{dl} lần truy xuất gần nhất: ' + '; '.join(f"{k} = {{{', '.join(map(str, x))}}}, WSS = {len(x)}" for k, x in ws.items()) + f". D = {D} {'>' if D > m else '≤'} m = {m} nên {'xảy ra' if D > m else 'không xảy ra'} thrashing.")
    if p['ham'] == 'GiaTriSemaphore':
        ch = [(str(a).lower(), str(b)) for a, b in p['chuoi']]; k = int(p['khoi_tao']); S, doi, nk = GiaTriSemaphore(k, ch); ke = '; '.join(f'{q} {t}: S = {x}' + (f' ({g})' if g else '') for q, t, x, g in nk); ten = f'GiaTriSemaphore(S = {k}, {len(ch)} thao tác)'
        if p['hoi'] == 'gia_tri_va_so_doi': v = lambda a, b: f'S = {a}, {b} tiến trình đang đợi'; r = dict(dung=v(S, len(doi)), hop=lambda s: cac_so(s)[:2] == [S, len(doi)], nhieu=[v(S+1, max(0, len(doi)-1)), v(S-1, len(doi)+1), v(S, len(doi)+1), v(S+2, 0)])
        elif p['hoi'] == 'gia_tri': r = dict(dung=f'S = {S}', hop=lambda s: cac_so(s)[:1] == [S], nhieu=[f'S = {x}' for x in (S+1, S-1, S+2)])
        else:
            v = lambda d: ', '.join(d) or 'Không có tiến trình nào'; cho = [q for t, q in ch if t == 'wait']; ten_tt = {q.upper() for _, q in ch}; r = dict(dung=v(doi), hop=lambda s: sorted(w for w in re.findall(r'\w+', s.upper()) if w in ten_tt or re.fullmatch(r'P\d+', w)) == sorted(q.upper() for q in doi), nhieu=[v(x) for x in (cho[-len(doi)-1:], doi[:-1], cho[:len(doi)], cho[1:len(doi)+1], []) if sorted(x) != sorted(doi)])
        noi = f'S = {S}' if p['hoi'] == 'gia_tri' else r['dung'] if p['hoi'] != 'tien_trinh_doi' else 'đang đợi: '+r['dung']
        return dict(r, ten=ten, noi=noi, loi_giai=f'Khởi tạo S = {k}. Lần lượt: {ke}. Kết quả: {noi}.')
    # ----- MoPhongDongBo
    tt = _tt(p); sem = {str(k): int(v) for k, v in (p.get('semaphore') or {}).items()}; bien = {str(k): int(v) for k, v in (p.get('bien') or {}).items()}
    if not 2 <= len(tt) <= 4 or sum(map(len, tt.values())) > 24: raise ValueError('Đoạn mã quá ngắn hoặc quá dài.')
    if any(l in ('wait', 'signal') and x not in sem for v in tt.values() for l, x in v): raise ValueError('Có semaphore chưa khai báo.')
    ra, dead, cuoi = MoPhongDongBo(sem, tt, bien); ten = f'MoPhongDongBo({len(tt)} tiến trình)'
    if p['hoi'] in ('khong_in_duoc', 'in_duoc'):
        if dead or not ra: raise ValueError('Đoạn mã có thể deadlock nên không hỏi thứ tự in được.')
        mau = sorted(ra)[0]
        if len(set(mau)) != len(mau) or len(mau) < 4 or len(ra) < 3: raise ValueError('Cần ít nhất 4 chữ cái khác nhau và 3 cách in khác nhau.')
        tr = _truoc(ra); rd = random.Random(mau+str(len(ra)))
        gan = sorted({s[:i]+s[i+1]+s[i]+s[i+2:] for s in ra for i in range(len(s)-1)} - ra); rd.shuffle(gan); duoc = sorted(ra); rd.shuffle(duoc)
        if not tr or not gan or (p['hoi'] == 'in_duoc' and len(gan) < 3): raise ValueError('Các tiến trình không có ràng buộc thứ tự nào nên bài quá đơn giản.')
        luat = 'Từ các lệnh wait, signal suy ra: ' + ', '.join(f'{x} trước {y}' for x, y in sorted(tr)) + '. '
        if p['hoi'] == 'khong_in_duoc': return dict(ten=ten, noi=f'{len(ra)} chuỗi in được', dung=gan[0], hop=lambda s: s.strip() not in ra, nhieu=duoc, loi_giai=lambda lc, d: luat+f'Chuỗi {lc[d].strip()} không thể có vì {_pham(lc[d].strip(), tr)}. Ba chuỗi còn lại đều có một cách chạy phù hợp.')
        return dict(ten=ten, noi=f'{len(ra)} chuỗi in được', dung=duoc[0], hop=lambda s: s.strip() in ra, nhieu=gan, loi_giai=lambda lc, d: luat+f'Chuỗi {lc[d].strip()} thỏa mọi ràng buộc. '+' '.join(f'{s.strip()} sai vì {_pham(s.strip(), tr)}.' for k, s in lc.items() if k != d))
    if p['hoi'] == 'gia_tri_cuoi':
        if len(bien) != 1 or len(cuoi) < 2: raise ValueError('Bài phải có một biến chia sẻ và ít nhất hai giá trị cuối khác nhau.')
        v = lambda d: ', '.join(map(str, sorted(d))) if len(d) > 1 else f'Chỉ {next(iter(d))}'; dau = next(iter(bien.values())); tuan = dau+sum(int(x) for q in tt.values() for l, x in q if l == 'add')
        return dict(ten=ten, noi='các giá trị '+v(cuoi), dung=v(cuoi), hop=lambda s: sorted(cac_so(s)) == sorted(cuoi), nhieu=[v(x) for x in ({tuan}, cuoi-{tuan}, cuoi|{dau}, cuoi|{tuan+1}, {dau, tuan}) if x and x != cuoi],
            loi_giai=f'Chạy lần lượt từng tiến trình thì được {tuan}. Nếu các tiến trình cùng đọc giá trị cũ trước khi ghi thì có phép cập nhật bị mất. Xét hết các cách đan xen lệnh, giá trị cuối có thể là {v(cuoi)}. Đây là race condition.')
    if p['hoi'] == 'khoi_tao':
        dich = str(p['dich']); doc = lambda s: {a: int(b) for a, b in re.findall(r'\b([A-Za-z]\w*)\s*=\s*(\d+)', s)}; xem = lambda g: MoPhongDongBo(g, tt, bien) if set(g) == set(sem) else (set(), True, set()); v = lambda g: ', '.join(f'{a} = {g[a]}' for a in sem)
        if ra != {dich} or dead or len(sem) != 2: raise ValueError(f'Giá trị khởi tạo đã cho không luôn in ra {dich}.')
        a, b = sem; khac = [{a: i, b: j} for i in (0, 1) for j in (0, 1) if {a: i, b: j} != sem]
        def ly(s):
            r, d, _ = xem(doc(s)); return 'luôn in đúng' if r == {dich} and not d else 'luôn bị deadlock' if d and not r else 'có thể in ' + ', '.join(sorted(r)[:2]) + (' hoặc deadlock' if d else '')
        return dict(ten=ten, noi=v(sem), dung=v(sem), hop=lambda s: (lambda r: r[0] == {dich} and not r[1])(xem(doc(s))), nhieu=[v(g) for g in khac], loi_giai=lambda lc, d: ' '.join(f'{s}: {ly(s)}.' for s in lc.values()))
    if p['hoi'] == 'het_deadlock':
        if not dead: raise ValueError('Đoạn mã đã cho không gây deadlock.')
        viet = lambda d: f"Trong {d[0]}, đổi chỗ {_lenh(*tt[d[0]][int(d[1])])[:-1]} và {_lenh(*tt[d[0]][int(d[2])])[:-1]}"; bang = {viet(d): not MoPhongDongBo(sem, _doi_cho(tt, d), bien)[1] for d in p['doi']}; dung = [s for s, x in bang.items() if x]
        if len(dung) != 1 or len(bang) != 4: raise ValueError('Phải có đúng một trong bốn cách đổi làm hết deadlock.')
        sau = _doi_cho(tt, next(d for d in p['doi'] if viet(d) == dung[0]))
        if len({tuple(x for l, x in v if l == 'wait') for v in sau.values()}) != 1: raise ValueError('Cách đổi đúng phải đưa mọi tiến trình về cùng một thứ tự xin semaphore.')
        return dict(ten=ten, noi='cách làm hết deadlock là '+dung[0][0].lower()+dung[0][1:], dung=dung[0], hop=lambda s: bang.get(s, False), nhieu=[s for s in bang if s != dung[0]], loi_giai=f'{dung[0]} thì mọi tiến trình xin hai semaphore theo cùng một thứ tự nên không còn vòng chờ. Ba cách còn lại vẫn có hai tiến trình xin theo thứ tự ngược nhau, nên vẫn có thể mỗi bên giữ một semaphore và chờ bên kia.')
    raise ValueError('Kiểu bài này không có hàm kiểm tra.')

def dung_cau(p, tinh_huong, hat=None):
    """Dựng câu hoàn chỉnh từ tình huống và tham số. Vị trí đáp án đúng xáo theo hạt giống."""
    r = tinh(p); nh = list(dict.fromkeys(s for s in r['nhieu'] if s != r['dung'] and (r['hop'](s) is False)))[:3]
    if len(nh) < 3: raise ValueError('Không đủ ba lựa chọn nhiễu hợp lý.')
    rd = random.Random(hat if hat is not None else str(p)); lc = [r['dung'], *nh]
    if all(re.fullmatch(r'-?\d+', s) for s in lc): lc.sort(key=int)
    else: rd.shuffle(lc)
    lua = dict(zip('ABCD', lc)); da = next(k for k, s in lua.items() if s == r['dung']); g = r['loi_giai']; k = KIEU[ma_kieu(p)]
    return dict(noi_dung=f'{tinh_huong.strip()} {cau_hoi(p)}'.strip(), du_lieu_kem=ve(p), lua_chon=lua, dap_an=da, loi_giai=g(lua, da) if callable(g) else g, kien_thuc=k['kt'], slide=slide(p), dang=k['dang'], nhan_thuc=3, so_buoc=5, so_khai_niem=k['kn'], code_hinh=1, kiem_tra=p)
