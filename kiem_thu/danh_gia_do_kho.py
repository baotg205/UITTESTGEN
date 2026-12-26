"""Đánh giá việc gán độ khó từ số liệu thật trong danh-gia/: 4 thành viên chấm độc lập 50 câu và làm 36 câu có bấm giờ.
In ra mức thống nhất ICC, tương quan Spearman, độ lệch của AI, thời gian theo dạng câu và 5 cách chỉnh thang. Cần numpy, scipy."""
import csv, json, statistics as st, sys
from collections import Counter
import chung
import numpy as np
from scipy import stats
DG = chung.GOC/'danh-gia'; doc = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
TV = (1, 2, 3, 4); PHIEU = {i: {r['ma_cau']: r for r in doc(DG/f'phieu-TV{i}.csv')} for i in TV}; CAU = {r['ma_cau']: r for r in doc(chung.GOC/'dulieu'/'cau-hoi.csv')}
AI = {r['ma_cau']: r for r in doc(DG/'do-kho-AI-de-xuat.csv')}; TC = ('muc_nhan_thuc', 'so_buoc_tinh', 'so_khai_niem', 'co_code_hinh'); MA = list(PHIEU[1]); KQ = {}
# ---------- quy đổi 4 tiêu chí về 0 đến 1
buoc = lambda b: 0 if b <= 0 else .5 if b < 3 else 1
khai = lambda k: 0 if k <= 1 else .5 if k < 3 else 1
nhan_cu = lambda a: (a-1)/3       # mức 1 đến 4 thành 0, 1/3, 2/3, 1
nhan_moi = lambda a: a/4          # mức 1 đến 4 thành 0,25, 0,5, 0,75, 1
DAU = ((.4, .3, .2, .1), nhan_cu); CHOT = ((.4, .4, .05, .15), nhan_moi)
def so(r, goc=False):
    x = [r[('goc_' if goc else '')+k] for k in TC]; return [float(v) for v in x] if all(x) else None
def do_kho(x, cach): W, nhan = cach; return W[0]*nhan(x[0])+W[1]*buoc(x[1])+W[2]*khai(x[2])+W[3]*x[3]

def icc(M):
    """ICC hai yếu tố, đồng ý tuyệt đối (Shrout và Fleiss 1979): (ICC(2,1), cận dưới, cận trên 95% theo phân phối F, ICC(2,k))."""
    M = np.array(M, float); n, k = M.shape; g = M.mean(); cau, nguoi = M.mean(1), M.mean(0)
    R = k*((cau-g)**2).sum()/(n-1); C = n*((nguoi-g)**2).sum()/(k-1); E = ((M-cau[:, None]-nguoi[None]+g)**2).sum()/((n-1)*(k-1))
    i1 = (R-E)/(R+(k-1)*E+k*(C-E)/n); a = k*i1/(n*(1-i1)); b = 1+k*i1*(n-1)/(n*(1-i1)); v = (a*C+b*E)**2/((a*C)**2/(k-1)+(b*E)**2/((n-1)*(k-1)))
    f1, f2 = stats.f.ppf(.975, n-1, v), stats.f.ppf(.975, v, n-1); z = k*n-k-n
    return tuple(float(x) for x in (i1, n*(R-f1*E)/(f1*(k*C+z*E)+n*R), n*(f2*R-E)/(k*C+z*E+n*f2*R), (R-E)/(R+(C-E)/n)))

def bootstrap(M, lan=5000):
    """Khoảng tin cậy 95% của ICC(2,1) bằng cách lấy mẫu lại các câu hỏi."""
    M = np.array(M, float); r = np.random.default_rng(0); return tuple(float(x) for x in np.percentile([icc(M[r.integers(0, len(M), len(M))])[0] for _ in range(lan)], [2.5, 97.5]))

print('1. Mức thống nhất giữa 4 người'); KQ['icc'] = {}
for goc, ten in ((True, 'trước khi sửa phiếu'), (False, 'sau khi sửa phiếu')):
    X = {m: [so(PHIEU[i][m], goc) for i in TV] for m in MA}; X = {m: x for m, x in X.items() if all(x)}; ly = [m for m in X if CAU[m]['dang_cau'][:2] in ('D1', 'D2', 'D5')]; tinh = [m for m in X if m not in ly]
    bang = {'trọng số ban đầu': icc([[do_kho(a, DAU) for a in x] for x in X.values()]), 'trọng số đã chốt': icc([[do_kho(a, CHOT) for a in x] for x in X.values()])}
    for t, ds in (('lý thuyết', ly), ('tính toán, đọc code', tinh)): bang[f'{t} ({len(ds)} câu, trọng số ban đầu)'] = icc([[do_kho(a, DAU) for a in X[m]] for m in ds])
    for j, (t, f) in enumerate((('mức nhận thức', nhan_cu), ('số bước tính', buoc), ('số khái niệm', khai), ('code hoặc hình', float))): bang['tiêu chí '+t] = icc([[f(a[j]) for a in x] for x in X.values()])
    print(f'  {ten}, {len(X)} câu'); KQ['icc'][ten] = bang
    for t, (a, lo, hi, tb) in bang.items(): print(f'    {t}: ICC(2,1) {a:.3f} (95% theo F: {lo:.2f} đến {hi:.2f}), ICC(2,4) {tb:.3f}')
    b = bootstrap([[do_kho(a, DAU) for a in x] for x in X.values()]); KQ['icc'][ten+' bootstrap'] = b; print(f'    trọng số ban đầu, khoảng tin cậy 95% bằng bootstrap 5.000 lần: {b[0]:.2f} đến {b[1]:.2f}')
    loai = lambda d: 'khó' if d > .8 else 'dễ' if d < .3 else 'trung bình'; cung = sum(len({loai(round(do_kho(a, CHOT), 6)) for a in x}) == 1 for x in X.values()); print(f'    cả 4 người xếp cùng loại: {cung}/{len(X)}'); KQ['icc'][ten+' cùng loại'] = (cung, len(X))

GIO = [m for m in MA if PHIEU[1][m]['dap_an']]
print(f'\n2. Bài làm bấm giờ, {len(GIO)} câu'); KQ['bam_gio'] = {}
for i in TV:
    P = PHIEU[i]; r = (sum(P[m]['dap_an'] == CAU[m]['dap_an'] for m in GIO), sum(bool(P[m]['doan_mo']) for m in GIO), sum(float(P[m]['thoi_gian_giay']) for m in GIO)/60); KQ['bam_gio'][f'TV{i}'] = r
    print(f'  TV{i}: đúng {r[0]}/{len(GIO)}, đánh dấu đoán mò {r[1]}, tổng {r[2]:.0f} phút')
def tuong_quan(d, nguoi):
    sai = [st.mean(PHIEU[i][m]['dap_an'] != CAU[m]['dap_an'] for i in nguoi) for m in GIO]
    tg = {m: [float(PHIEU[i][m]['thoi_gian_giay']) for i in nguoi if not PHIEU[i][m]['doan_mo']] for m in GIO}; co = [m for m in GIO if len(tg[m]) >= 2]
    a = stats.spearmanr([d[m] for m in GIO], sai); b = stats.spearmanr([d[m] for m in co], [st.median(tg[m]) for m in co]); return float(a[0]), float(a[1]), float(b[0]), float(b[1]), len(co)
TRUOC = {m: st.mean(do_kho(x, DAU) for x in (so(PHIEU[i][m], True) for i in TV) if x) for m in GIO}; SAU = {m: float(CAU[m]['do_kho']) for m in GIO}; KQ['tuong_quan'] = {}
for t, d in (('độ khó trước khi sửa phiếu, trọng số ban đầu', TRUOC), ('độ khó đã chốt trong CSDL', SAU)):
    for tn, ng in (('4 người', TV), ('bỏ TV3', (1, 2, 4))):
        r = tuong_quan(d, ng); KQ['tuong_quan'][f'{t}, {tn}'] = r; print(f'  {t}, {tn}: với tỉ lệ sai {r[0]:.3f} (p = {r[1]:.2f}, {len(GIO)} câu); với thời gian trung vị {r[2]:.3f} (p = {r[3]:.1e}, {r[4]} câu)')
dang = {}
for i in TV:
    for m in GIO:
        if not PHIEU[i][m]['doan_mo']: dang.setdefault(CAU[m]['dang_cau'][:2], []).append(float(PHIEU[i][m]['thoi_gian_giay']))
KQ['thoi_gian_dang'] = {k: (st.median(v), len(v)) for k, v in sorted(dang.items())}; print('  thời gian trung vị theo dạng, bỏ lượt đoán mò:', '; '.join(f'{k} {a:.0f} giây ({n} lượt)' for k, (a, n) in KQ['thoi_gian_dang'].items()))

print('\n3. Điểm AI đề xuất so với TV2, TV3, TV4 (trước khi sửa phiếu)')
cap = [(do_kho(so(AI[m]), DAU), st.mean(do_kho(so(PHIEU[i][m], True), DAU) for i in (2, 3, 4))) for m in MA if all(so(PHIEU[i][m], True) for i in (2, 3, 4))]
KQ['ai'] = (st.mean(a-b for a, b in cap), st.mean(abs(a-b) for a, b in cap), icc(cap)[0], len(cap)); print('  lệch trung bình {:.2f}, lệch tuyệt đối trung bình {:.2f}, ICC(2,1) {:.2f}, {} câu'.format(*KQ['ai']))
rieng = [m for m in AI if m not in MA and m in CAU and CAU[m]['muc_nhan_thuc']]; doi = [m for m in rieng if so(AI[m]) != so(CAU[m])]; KQ['ai_doi'] = (len(doi), len(rieng), doi); print(f'  ngoài tập chung: người duyệt đổi tiêu chí ở {len(doi)}/{len(rieng)} câu ({", ".join(doi)})')

print('\n4. Năm cách chỉnh thang'); KQ['thang'] = []
VAO = [m for m, r in CAU.items() if r['trang_thai_cau'] == 'đạt' and r['slide_doi_chieu'] != 'Ngoài slide' and not r['chu_de'].startswith('CD9')]
for ten, cach, moc in (('1 giữ nguyên', DAU, .8), ('2 hạ mốc còn 0,7', DAU, .7), ('3 hạ mốc còn 0,65', DAU, .65), ('4 đổi trọng số', (CHOT[0], nhan_cu), .8), ('5 đổi trọng số, quy đổi lại mức nhận thức', CHOT, .8)):
    d = {m: st.mean(do_kho(so(PHIEU[i][m]), cach) for i in TV) if m in MA else do_kho(so(CAU[m]), cach) for m in VAO}; kho = [m for m in VAO if round(d[m], 6) > moc]
    X = [[do_kho(so(PHIEU[i][m], True), cach) for i in TV] for m in MA if all(so(PHIEU[i][m], True) for i in TV)]
    chung50 = sum(round(st.mean(do_kho(so(PHIEU[i][m]), cach) for i in TV), 6) > moc for m in MA)
    r = (ten, chung50, len(kho), len({CAU[m]['chu_de'] for m in kho}), sum(abs(v) < 1e-9 for v in d.values()), icc(X)[0]); KQ['thang'].append(r); print('  cách {}: {} câu khó trong 50, {} trong {}, ở {} chủ đề, {} câu độ khó bằng 0, ICC(2,1) {:.2f}'.format(r[0], r[1], r[2], len(VAO), *r[3:]))
    if ten[0] == '5':
        c = Counter('khó' if round(v, 6) > .8 else 'dễ' if round(v, 6) < .3 else 'trung bình' for v in d.values()); lech = [m for m in VAO if abs(d[m]-float(CAU[m]['do_kho'])) > .0006]; KQ['co_cau'] = dict(c); print('    cơ cấu:', dict(c), '; độ khó tính lại lệch với CSDL:', lech or 'không câu nào'); assert not lech
if len(sys.argv) > 1: open(sys.argv[1], 'w', encoding='utf-8').write(json.dumps(KQ, ensure_ascii=False, indent=1))
