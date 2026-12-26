"""Kiểm thử máy chủ: phân quyền, đăng nhập, nhập kết quả từ file, hoàn tác khi lỗi. Chạy trên bản sao dữ liệu tạm.
Tên và MSSV trong file này là dữ liệu giả để thử."""
import csv, io, json, os, random, warnings, zipfile
warnings.filterwarnings('ignore', message='.*httpx.*')
import chung; T=chung.dung_ban_sao()
from app import csdl
from app import main, vaitro, nhapfile, hocvien, mophong, de as mde
from fastapi.testclient import TestClient
import openpyxl
dem=[0,0]
def t(ten,dk,them=''):
    dem[0 if dk else 1]+=1
    if not dk: print('  SAI:',ten,them)
C=TestClient(main.app); C.__enter__()
def L(q,*a): return csdl.hoi(q,*a)
def anh(): return {b:L(f'SELECT COUNT(*) n FROM {b}')[0]['n'] for b in ('sinh_vien','de_thi','bai_lam','tra_loi','cau_hoi')}
# ---- 1. phân quyền
ch=C.get('/api/chung').json(); t('chung nguoi dung',ch['ky_su'] is None and ch['da_dat_mat_khau'] is False and ch['cho_duyet']==0)
KIN=[(m,r.path) for r in main.app.routes for m in getattr(r,'methods',[]) or [] if r.path.startswith('/api/') and vaitro.can_quyen(r.path)]
MO=[(m,r.path) for r in main.app.routes for m in getattr(r,'methods',[]) or [] if r.path.startswith('/api/') and not vaitro.can_quyen(r.path)]
print('chặn',sorted({p for _,p in KIN})); print('mở',sorted({p for _,p in MO}))
truoc=anh()
for m,p in KIN:
    if m=='HEAD': continue
    for d in (p,p+'/','/'+p): 
        r=C.request(m,d.replace('{ma}','LLM-022'),json={} if m=='POST' else None,follow_redirects=True); t(f'chan {m} {d}',r.status_code in (401,404,405),r.status_code)
        if d==p: t(f'chan dung {m} {d}',r.status_code==401,r.status_code)
for d in ('/api/%6clm/cau','/api/llm%2Fcau','/API/llm/cau','/api/./llm/cau','/x/../api/llm/cau','/api/cau-hoi?tim=CK'):
    r=C.get(d); t('duong la '+d,r.status_code in (401,404) or 'dap_an' not in r.text,r.status_code)
t('chua dat ma vao',C.post('/api/vai-tro/vao',json=dict(nguoi='TV1',mat_khau='x')).status_code==409)
t('ngan',C.post('/api/vai-tro/dat',json=dict(nguoi='TV1',mat_khau='12345')).status_code==400); t('chua tao file',not vaitro.da_dat())
t('tv la',C.post('/api/vai-tro/dat',json=dict(nguoi='TV9',mat_khau='matkhau-thu')).status_code==400); t('chua tao file 2',not vaitro.da_dat())
r=C.post('/api/vai-tro/dat',json=dict(nguoi='TV2',mat_khau='mật khẩu thử')); t('dat',r.status_code==200 and 'httponly' in r.headers['set-cookie'].lower() and 'samesite=strict' in r.headers['set-cookie'].lower(),r.text)
t('khong luu mat khau tho','mật' not in vaitro.tep().read_text() and 'thử' not in vaitro.tep().read_text())
t('vao duoc',C.get('/api/llm/cau').status_code==200 and C.get('/api/tri-thuc').status_code==200 and C.get('/api/cau-hoi').status_code==200 and C.get('/api/kiem-tra-luat').status_code==200)
t('chung ky su',C.get('/api/chung').json()['ky_su']=='TV2')
K=TestClient(main.app); t('nguoi khac van bi chan',K.get('/api/llm/cau').status_code==401); t('cookie gia',K.get('/api/llm/cau',cookies={vaitro.COOKIE:'abc'}).status_code==401)
K=TestClient(main.app); t('dat lan 2',K.post('/api/vai-tro/dat',json=dict(nguoi='TV1',mat_khau='chiem quyen')).status_code==409)
t('sai mk',K.post('/api/vai-tro/vao',json=dict(nguoi='TV1',mat_khau='sai')).status_code==403 and K.get('/api/llm/cau').status_code==401); t('doi khi chua vao',K.post('/api/vai-tro/doi',json=dict(cu='mật khẩu thử',moi='abcdef')).status_code==401)
t('dung mk',K.post('/api/vai-tro/vao',json=dict(nguoi='TV1',mat_khau='mật khẩu thử')).status_code==200 and K.get('/api/llm/cau').status_code==200)
t('doi sai cu',K.post('/api/vai-tro/doi',json=dict(cu='sai',moi='abcdefg')).status_code==403); t('doi ngan',K.post('/api/vai-tro/doi',json=dict(cu='mật khẩu thử',moi='abc')).status_code==400)
t('doi',K.post('/api/vai-tro/doi',json=dict(cu='mật khẩu thử',moi='moi-123')).status_code==200 and K.get('/api/llm/cau').status_code==200); t('phien cu het',C.get('/api/llm/cau').status_code==401)
t('mk cu het',C.post('/api/vai-tro/vao',json=dict(nguoi='TV1',mat_khau='mật khẩu thử')).status_code==403); t('mk moi',C.post('/api/vai-tro/vao',json=dict(nguoi='TV1',mat_khau='moi-123')).status_code==200)
# duyệt ghi đúng tên người đăng nhập, kể cả khi gửi tên khác
r=C.post('/api/llm/LLM-022/tra-lai',json={}); t('tra lai',r.status_code==200,r.text); t('cho duyet 1',C.get('/api/chung').json()['cho_duyet']==1); t('nguoi dung khong thay so cho duyet',TestClient(main.app).get('/api/chung').json()['cho_duyet']==0)
r=C.post('/api/llm/LLM-022/duyet',json=dict(nguoi='TV4',khong_trung=False,nhom='')); t('duyet',r.status_code==200,r.text); t('ten nguoi duyet',L("SELECT nguoi_duyet n FROM cau_hoi WHERE ma='LLM-022'")[0]['n'].startswith('TV1 ('))
C.post('/api/vai-tro/ra',json={}); t('ra',C.get('/api/llm/cau').status_code==401)
vaitro.tep().write_text('hong'); t('file hong',C.post('/api/vai-tro/vao',json=dict(nguoi='TV1',mat_khau='x')).status_code==400); vaitro.tep().unlink()
t('khong doi du lieu',anh()==truoc,(truoc,anh()))
# người dùng dùng đủ phần của mình
d=C.post('/api/de',json=dict(so_cau=30,muc='Trung bình',chu_de=[],sv=None,hat=7)).json(); t('sinh de',d['so_cau']==30)
r=C.post(f"/api/de/{d['id']}/nop",json=dict(tra_loi={},giay=5)); t('nop',r.status_code==200 and r.json()['bai']['diem']==0)
# ---- 2. nhập kết quả
DE=d['id']; ds=L('SELECT t.thu_tu,t.ma,c.dap_an,c.lua_chon FROM cau_trong_de t JOIN cau_hoi c ON c.ma=t.ma WHERE t.de=? ORDER BY 1',DE); N=len(ds); DA=[x['dap_an'] for x in ds]; LC=[list(json.loads(x['lua_chon'])) for x in ds]
r=C.get(f'/api/de/{DE}/mau-ket-qua.xlsx'); t('mau',r.status_code==200); (T/'mau.xlsx').write_bytes(r.content)
wb=openpyxl.load_workbook(io.BytesIO(r.content)); ws=wb['Kết quả']; t('mau dung cot',[c.value for c in ws[1]]==['Mã đề','MSSV','Họ tên']+[f'Câu {i}' for i in range(1,N+1)] and wb.sheetnames==['Kết quả','Hướng dẫn'])
t('mau de la',C.get('/api/de/99999/mau-ket-qua.xlsx').status_code==404)
def gui(b,luu=False,de=None): return C.post(f'/api/de/{de or DE}/nhap-ket-qua?luu={"true" if luu else "false"}',content=b)
r=gui((T/'mau.xlsx').read_bytes()); t('mau trong',r.status_code==400 and 'chưa có sinh viên' in r.text,r.text)
rd=random.Random(3)
def tl(p): return [a if rd.random()<p else rd.choice([k for k in lc if k!=a]) for a,lc in zip(DA,LC)]
SV=[('24520001','Nguyễn Văn Ánh',tl(.9)),('24520002','Trần Thị Bình',tl(.5)),('','Lê Đức Ước',tl(.3)),(24520004,'Phạm  Quỳnh ',[x.lower() if i%2 else f' {x} ' for i,x in enumerate(DA)]),('24520005','Đỗ Yến',[None if i%3==0 else x for i,x in enumerate(DA)])]
def xl(sv,dau=None,them=None,ten='Kết quả',de=DE,tren=0,so=False):
    w=openpyxl.Workbook(); s=w.active; s.title=ten
    for _ in range(tren): s.append(['Kết quả thi lớp X'])
    s.append(dau or ['Mã đề','MSSV','Họ tên']+[f'Câu {i}' for i in range(1,N+1)])
    for a in sv: s.append([de,a[0],a[1]]+list(a[2]))
    b=io.BytesIO(); w.save(b); return b.getvalue()
truoc=anh(); r=gui(xl(SV)); j=r.json(); t('xem truoc',r.status_code==200 and j['so_loi']==0 and j['so_luu']==5,r.text[:300]); t('xem truoc khong ghi',anh()==truoc)
def dung(a): return sum((str(x or '').strip().upper())==k for x,k in zip(a,DA))
t('dung so cau',[x['dung'] for x in j['dong']]==[dung(a[2]) for a in SV],([x['dung'] for x in j['dong']],[dung(a[2]) for a in SV])); t('MSSV dang so',j['dong'][3]['ten']=='Phạm Quỳnh (24520004)',j['dong'][3]['ten']); t('bo trong',j['dong'][4]['trong']==10)
r=gui(xl(SV),True); x=r.json(); t('luu',r.status_code==200 and len(x['xong'])==5,r.text[:300]); s=anh(); t('them dung',s['sinh_vien']==truoc['sinh_vien']+5 and s['bai_lam']==truoc['bai_lam']+5 and s['tra_loi']==truoc['tra_loi']+5*N)
for a,b in zip(SV,x['xong']):
    k=C.get(f"/api/bai/{b['bai']}").json(); t('diem khop '+a[1],k['bai']['so_dung']==dung(a[2])==b['dung'] and k['bai']['diem']==round(10*dung(a[2])/N,2)==b['diem']); nl=C.get(f"/api/sinh-vien/{b['sv']}").json(); t('nang luc',sum(c['lam'] for c in nl['chu_de'])==N and len(nl['bai'])==1)
r=gui(xl(SV)); t('nhap lai',r.json()['so_luu']==0 and all(z['trang_thai']=='đã có' for z in r.json()['dong'])); r=gui(xl(SV),True); t('luu lai bi chan',r.status_code==400 and anh()==s,r.text)
r=gui(xl(SV+[('24520006','Hồ Mới',tl(.7))]),True); t('them 1',r.status_code==200 and len(r.json()['xong'])==1 and len(r.json()['bo_qua'])==5)
# đề khác: nhận ra sinh viên cũ, đề mới bám theo năng lực
d2=C.post('/api/de',json=dict(so_cau=N,muc='Trung bình',sv=x['xong'][1]['sv'],hat=8)).json(); t('de theo nang luc',d2['sinh_vien']['id']==x['xong'][1]['sv'])
r=gui(xl([('24520002','trần thị  bình',['A']*N),('','lê đức ước',['']*(N-1)+[LC[-1][0]])],de=d2['id']),False,d2['id']).json(); t('nhan ra sv cu',[z['trang_thai'] for z in r['dong']] in (['cũ','cũ'],['cũ','lỗi'],['lỗi','cũ']) and r['dong'][0]['sv']==x['xong'][1]['sv'] and r['dong'][1]['sv']==x['xong'][2]['sv'],r['dong'])
# CSV các kiểu
def cs(cach,bom=True,ma='utf-8',dau=None):
    f=io.StringIO(); w=csv.writer(f,delimiter=cach); w.writerow(dau or ['STT','MSSV','Họ và tên','Lớp']+[f'Câu {i}' for i in range(1,N+1)])
    for i,a in enumerate(SV): w.writerow([i+1,f'99{i}00',a[1]+' CSV','KHMT']+[v or '' for v in a[2]])
    b=f.getvalue().encode(ma); return (b'\xef\xbb\xbf' if bom and ma=='utf-8' else b'')+b
for c in ',;\t':
    r=gui(cs(c)); t('csv '+repr(c),r.status_code==200 and r.json()['so_loi']==0 and [z['dung'] for z in r.json()['dong']]==[dung(a[2]) for a in SV] and r.json()['bo_cot']==['STT','Lớp'],r.text[:200])
t('csv khong bom',gui(cs(';',False)).status_code==200); t('csv utf16',gui(cs('\t',ma='utf-16')).status_code==200); t('csv sep=',gui(b'sep=;\r\n'+cs(';',False)).status_code==200)
t('cot 1..N',gui(cs(';',dau=['STT','Mã số sinh viên','HỌ TÊN','Lớp']+[str(i) for i in range(1,N+1)])).status_code==200)
t('cot ho + ten',(lambda r:r.status_code==200 and r.json()['dong'][0]['ten'].startswith('990'))(gui(cs(';',dau=['STT','Họ lót','Tên','Lớp']+[f'cau{i}' for i in range(1,N+1)]))))
t('co dong tua',gui(xl([('77001','Tựa Đề',DA)],tren=3)).json()['dong'][0]['dong']==5)
# lỗi: không dòng nào được lưu
s=anh()
def loi(ten,b,chu,**k):
    r=gui(b,**k); tx=r.json().get('detail') or ' '.join(' '.join(z['loi']) for z in r.json()['dong']); t('lỗi '+ten,chu in tx,tx[:200]); r=gui(b,True,**k); t('không lưu '+ten,r.status_code==400 and anh()==s,(r.status_code,r.text[:100]))
S1=lambda ma,ten,a: ('88001','Tốt',DA) and [('88001','Người Tốt',DA),(ma,ten,a)]
loi('chữ lạ',xl(S1('88002','B',['Z']+DA[1:])),'Câu 1 ghi "Z"'); loi('hai đáp án',xl(S1('88002','B',['A,B']+DA[1:])),'"A,B"'); loi('thiếu tên',xl(S1('88002','',DA)),'Thiếu họ tên'); loi('trùng mssv',xl(S1('88001','Người Tốt',DA)),'Trùng với dòng 2')
loi('trùng tên không mssv',xl([('','An An',DA),('','an  an',DA)]),'Trùng với dòng 2'); loi('mssv người khác',xl([('24520001','Tên Khác',DA)]),'đang thuộc về Nguyễn Văn Ánh'); loi('mô phỏng',xl([('','Mô phỏng 1 (yếu CD5, CD7)',DA)]),'mô phỏng'); loi('trống hết',xl(S1('88002','Vắng',['']*N)),'vắng')
loi('mã đề khác',xl([('88002','B',DA)],de=DE+500),'Mã đề ghi'); loi('mssv sai',xl(S1('88 0@','B',DA)),'không hợp lệ'); loi('tên dài',xl(S1('88002','x'*61,DA)),'60 ký tự')
loi('thiếu cột',xl([('1a1','B',DA[:-1])],dau=['Mã đề','MSSV','Họ tên']+[f'Câu {i}' for i in range(1,N)]),f'thiếu Câu {N}'); loi('thừa cột',xl([('1a1','B',DA+['A'])],dau=['Mã đề','MSSV','Họ tên']+[f'Câu {i}' for i in range(1,N+2)]),f'thừa Câu {N+1}'); loi('lặp cột',xl([('1a1','B',DA)],dau=['Mã đề','MSSV','Họ tên']+['Câu 1','Câu 1']+[f'Câu {i}' for i in range(3,N+1)]),'bị lặp')
loi('không tiêu đề',xl([],dau=['a','b']),'dòng tiêu đề'); loi('rỗng',b'','rỗng'); loi('pdf',b'%PDF-1.7\n\xff\xfe\x80','Không đọc được'); loi('ảnh',b'\x89PNG\r\n\x1a\n'+os.urandom(500),'Không đọc được'); loi('zip lạ',(lambda b:(zipfile.ZipFile(b,'w').writestr('a.txt','x'),b.getvalue())[1])(io.BytesIO()),'Không đọc được file Excel'); loi('xlsx cụt',xl(SV)[:3000],'Không đọc được file Excel'); loi('xls cũ',b'\xd0\xcf\x11\xe0'+b'0'*600,'.xls'); loi('đề không có',xl(SV),'Không có đề',de=99999)
bo=io.BytesIO(); z=zipfile.ZipFile(bo,'w'); z.writestr('xl/workbook.xml','<!DOCTYPE a [<!ENTITY x "y">]><a>&x;</a>'); z.writestr('xl/_rels/workbook.xml.rels','<a/>'); z.close(); loi('xml lạ',bo.getvalue(),'nội dung lạ')
t('quá nặng',gui(b'a'*(5*1024*1024+1)).status_code in (400,413)); loi('quá 500',xl([(f'7{i:05}',f'SV {i}',DA) for i in range(501)]),'hơn 500')
r=gui(xl([(f'6{i:05}',f'Đông {i}',tl(.6)) for i in range(120)]),True); t('120 sinh viên',r.status_code==200 and len(r.json()['xong'])==120,r.text[:200])
# lỗi giữa chừng thì hoàn tác
s=anh(); goc=hocvien.tinh; n=[0]
def hong(*a):
    n[0]+=1
    if n[0]==7: raise RuntimeError('giả lỗi')
    return goc(*a)
hocvien.tinh=hong
try: gui(xl([(f'5{i:05}',f'Lỗi {i}',DA) for i in range(5)]),True)
except RuntimeError: pass
hocvien.tinh=goc; t('hoàn tác',anh()==s and not csdl.ket_noi().in_transaction,(s,anh()))
# mô phỏng và chấm trên web vẫn như cũ
r=C.post('/api/de',json=dict(so_cau=30,sv=1,hat=5)).json(); k=C.post(f"/api/de/{r['id']}/mo-phong",json={}); t('mô phỏng làm bài',k.status_code==200 and k.json()['bai']['so_cau']==30)
from collections import Counter
q=Counter(c['chu_de'] for c in C.post('/api/de',json=dict(so_cau=30,muc='Trung bình',sv=2)).json()['cau']); t('sinh đề sv2',sum(q.values())==30)
C.__exit__(None,None,None); csdl.ket_noi().close()
print(f'ĐẠT {dem[0]}/{sum(dem)}'); raise SystemExit(dem[1]>0)
