"""Funcs: 15 hàm chuyên môn, dùng để tính lại đáp án câu tính toán."""
from itertools import permutations
from math import ceil, log2

# --- C2_TT_04
def SoTienTrinh(k): return 2**k                       # k lệnh fork() mà mọi tiến trình đều chạy qua
# --- C3_CT_01
def ChiSoDinhThoi(AT, BT, ST, CT):
    TAT = {p: CT[p]-AT[p] for p in AT}
    return dict(TAT=TAT, WT={p: TAT[p]-BT[p] for p in AT}, RT={p: ST[p]-AT[p] for p in AT})
# --- C3_TT_01, thêm định thời theo độ ưu tiên
def LapLich(giai_thuat, AT, BT, uu_tien=None):
    """FCFS, SJF, SRTF, HRRN, UuTien (khong trung dung). Tra ve (ST, CT)."""
    t, con, ST, CT = 0, dict(BT), {}, {}
    while con:
        san = [p for p in con if AT[p] <= t]
        if not san: t = min(AT[p] for p in con); continue
        khoa = {'FCFS': lambda p: AT[p], 'SJF': lambda p: BT[p], 'SRTF': lambda p: con[p],
                'HRRN': lambda p: -((t-AT[p])+BT[p])/BT[p], 'UuTien': lambda p: uu_tien[p]}[giai_thuat]
        p = min(san, key=lambda x: (khoa(x), AT[x], x)); ST.setdefault(p, t)
        buoc = 1 if giai_thuat == 'SRTF' else con[p]
        t += buoc; con[p] -= buoc
        if con[p] == 0: CT[p] = t; del con[p]
    return ST, CT
# --- C3_QD_02
def ChoToiDaRR(n, q): return (n-1)*q
# --- C5_TT_01
def _le(a, b): return all(x <= y for x, y in zip(a, b))
def LaChuoiAnToan(chuoi, Available, Allocation, Need):
    W = list(Available)
    for p in chuoi:
        if not _le(Need[p], W): return False
        W = [w+a for w, a in zip(W, Allocation[p])]
    return True
def DemChuoiAnToan(Available, Allocation, Need):
    return sum(LaChuoiAnToan(c, Available, Allocation, Need) for c in permutations(Allocation))
def LaAnToan(Available, Allocation, Need):
    W, xong = list(Available), set()
    while True:
        p = next((p for p in Allocation if p not in xong and _le(Need[p], W)), None)
        if p is None: return len(xong) == len(Allocation)
        W = [w+a for w, a in zip(W, Allocation[p])]; xong.add(p)
def DuocCapPhat(p, Request, Available, Allocation, Need):
    if not _le(Request, Need[p]) or not _le(Request, Available): return False
    Av = [a-r for a, r in zip(Available, Request)]
    Al = {**Allocation, p: [a+r for a, r in zip(Allocation[p], Request)]}
    Ne = {**Need, p: [n-r for n, r in zip(Need[p], Request)]}
    return LaAnToan(Av, Al, Ne)
# --- C6_TT_01
def ChonVungNho(chien_luoc, kich_thuoc, S, da_cap=(), con_tro=1):
    n = len(kich_thuoc); trong = lambda i: i not in da_cap and kich_thuoc[i-1] >= S
    if chien_luoc == 'first-fit': ds = range(1, n+1)
    elif chien_luoc == 'next-fit': ds = [(con_tro-1+k) % n+1 for k in range(n)]
    else: ds = sorted(range(1, n+1), key=lambda i: kich_thuoc[i-1])      # best-fit
    return next((i for i in ds if trong(i)), None)
# --- C6_CT_01 (phần phân trang)
def DiaChiVatLy(LA, P, bang): return bang[LA//P]*P + LA % P
def DiaChiLuanLy(PA, P, bang): return {f: p for p, f in bang.items()}[PA//P]*P + PA % P
# --- C6_CT_02: EAT = alpha(eps+x)+(1-alpha)(eps+2x) = (2-alpha)x+eps; ẩn là biến để None
def EAT(alpha=None, eps=None, x=None, eat=None):
    if eat is None: return (2-alpha)*x+eps
    if x is None: return (eat-eps)/(2-alpha)
    if eps is None: return eat-(2-alpha)*x
    return 2-(eat-eps)/x
def GiaiEAT(a1, eat1, a2, eat2):
    x = (eat2-eat1)/(a1-a2); return x, eat1-(2-a1)*x
# --- C7_TT_02
def ThayTrang(giai_thuat, chuoi, so_khung):
    """Trả về danh sách (trang, có lỗi, trang hy sinh)."""
    khung, nap, dung, kq = [], {}, {}, []
    for i, p in enumerate(chuoi):
        hy = None; loi = p not in khung
        if loi:
            if len(khung) == so_khung:
                sau = lambda q: next((j for j in range(i+1, len(chuoi)) if chuoi[j] == q), 10**9)
                hy = {'FIFO': lambda: min(khung, key=nap.get), 'LRU': lambda: min(khung, key=dung.get),
                      'OPT': lambda: max(khung, key=sau)}[giai_thuat]()
                khung.remove(hy)
            khung.append(p); nap[p] = i
        dung[p] = i; kq.append((p, loi, hy))
    return kq
# --- địa chỉ và bảng trang
def SoBitDiaChi(so_trang, kich_thuoc_trang): return ceil(log2(so_trang)) + ceil(log2(kich_thuoc_trang))
def KichThuocBangTrang(so_bit=None, kich_thuoc_trang=None, so_muc=None, byte_moi_muc=1):
    so_muc = so_muc or 2**so_bit // kich_thuoc_trang
    return so_muc, so_muc*byte_moi_muc
# --- giá trị semaphore sau một chuỗi thao tác
def GiaTriSemaphore(khoi_tao, chuoi):
    """chuoi: [(thao_tac, tien_trinh)] với thao_tac là 'wait' hoặc 'signal'. Trả về (giá trị, hàng đợi, nhật ký).
    wait: S giảm 1, S < 0 thì tiến trình bị blocked. signal: S tăng 1, S <= 0 thì đánh thức tiến trình đầu hàng đợi."""
    S, doi, nhat_ky = khoi_tao, [], []
    for tt, p in chuoi:
        if p in doi: raise ValueError(f'{p} đang bị blocked nên không gọi {tt}(S) được')
        if tt == 'wait':
            S -= 1
            if S < 0: doi.append(p)
            nhat_ky.append((p, tt, S, f'{p} bị blocked' if S < 0 else ''))
        elif tt == 'signal':
            S += 1; day = doi.pop(0) if S <= 0 and doi else None
            nhat_ky.append((p, tt, S, f'đánh thức {day}' if day else ''))
        else: raise ValueError(f'Thao tác lạ: {tt}')
    return S, doi, nhat_ky
# --- tập làm việc
def TapLamViec(chuoi, delta):
    """Tập các trang trong delta lần truy xuất gần nhất, tính tại cuối chuỗi. WSS là số phần tử."""
    return sorted(set(chuoi[-delta:]))
# --- xét hết các cách đan xen lệnh của nhiều tiến trình
def MoPhongDongBo(semaphore, tien_trinh, bien=None, gioi_han=200000):
    """tien_trinh: {tên: [[lệnh, đối số], ...]} với lệnh là in, wait, signal, load, add, store. wait, signal theo định nghĩa có hàng đợi FIFO.
    Trả về (tập chuỗi in ra, có thể deadlock hay không, tập giá trị cuối của biến chia sẻ)."""
    ten = list(tien_trinh); sem = sorted(semaphore); bien = bien or {}; ten_bien = sorted(bien)
    dau = (tuple([0]*len(ten)), tuple(semaphore[s] for s in sem), tuple(() for _ in sem), tuple([0]*len(ten)), tuple(bien[b] for b in ten_bien), '')
    ngan, da, in_ra, cuoi, deadlock = [dau], {dau}, set(), set(), False
    while ngan:
        pc, gt, doi, reg, var, ra = ngan.pop()
        if len(da) > gioi_han: raise ValueError('Bài có quá nhiều cách đan xen để xét hết.')
        treo = {i for h in doi for i in h}; chay = [i for i, p in enumerate(ten) if i not in treo and pc[i] < len(tien_trinh[p])]
        if not chay:
            if treo: deadlock = True
            else: in_ra.add(ra); cuoi.add(var)
            continue
        for i in chay:
            lenh, x = tien_trinh[ten[i]][pc[i]]; pc2 = pc[:i]+(pc[i]+1,)+pc[i+1:]; g, d, r, v, o = list(gt), list(doi), list(reg), list(var), ra
            if lenh == 'in': o += str(x)
            elif lenh == 'wait':
                k = sem.index(x); g[k] -= 1
                if g[k] < 0: d[k] = d[k]+(i,)
            elif lenh == 'signal':
                k = sem.index(x); g[k] += 1
                if g[k] <= 0 and d[k]: d[k] = d[k][1:]
            elif lenh == 'load': r[i] = v[ten_bien.index(x)]
            elif lenh == 'add': r[i] += int(x)
            elif lenh == 'store': v[ten_bien.index(x)] = r[i]
            else: raise ValueError(f'Lệnh lạ: {lenh}')
            s = (pc2, tuple(g), tuple(d), tuple(r), tuple(v), o)
            if s not in da: da.add(s); ngan.append(s)
    return in_ra, deadlock, {v[0] if len(v) == 1 else v for v in cuoi}
