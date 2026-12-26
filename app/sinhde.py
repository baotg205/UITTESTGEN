"""Thuật giải sinh đề (tham lam, nhiều hạt giống) và hàm LienQuan cho luật L19. Câu hỏi nạp từ CSDL qua nap_csdl()."""
import random
from collections import Counter,defaultdict
from .suydien import *
MUC=('khó','trung bình','dễ'); TILE={'Dễ':(0,.2,.8),'Trung bình':(.1,.3,.6),'Khó':(.2,.4,.4)}
THAY={'khó':('trung bình','dễ'),'trung bình':('dễ','khó'),'dễ':('trung bình','khó')}  # mức thấp hơn trước, hết mới lấy mức cao hơn
CSDL={}; SOCAU=Counter()
def nap_csdl(ds):
    """ds: các câu trạng thái 'đạt' và câu LLM đang chờ duyệt. Mỗi câu: ma, kt, cd, dk, nh, ngoai, nguon, thieu, chua_duyet, hinh, co_hinh."""
    CSDL.clear(); CSDL.update((c['ma'],c) for c in ds)
    SOCAU.clear(); SOCAU.update(c['cd'] for c in ds if not c.get('thieu') and not c.get('chua_duyet'))
def nap(sv=None,them=()):
    K=Known()
    for c in CSDL.values():
        K.them(('DoKho',c['ma'],c['dk'])); K.them(('Thuoc',c['ma'],c['cd'])); K.them(('Thuoc',c['ma'],c['kt']))
        if c['ngoai']: K.them(('NgoaiSlide',c['ma']))
        if c.get('chua_duyet'): K.them(('ChuaDuyet',c['ma']))
        if c.get('nguon')=='LLM':
            K.them(('Nguon',c['ma'],'LLM'))
            if c.get('thieu'): K.them(('ThieuBuocKiemTra',c['ma']))
        if c.get('hinh'):
            K.them(('CanHinh',c['ma']))
            if not c.get('co_hinh'): K.them(('ChuaCoHinh',c['ma']))
    nh=defaultdict(list)
    for c in CSDL.values(): nh[c['nh']].append(c['ma'])
    for ds in nh.values():
        for p in ds:
            for q in ds:
                if p!=q: K.them(('CungNhom',p,q))
    for x,n in SOCAU.items(): K.them(('SoCau',x,n))
    if sv:
        for x,(dung,lam) in sv.get('ket_qua',{}).items():
            K.them(('SoDaLam',sv['ten'],x,lam)); 
            if lam: K.them(('TiLeDung',sv['ten'],x,round(dung/lam,4)))
        for q in sv.get('da_lam',()): K.them(('DaLam',sv['ten'],q))
    for f in them: K.them(f)
    return K
def lam_tron(N,muc):
    k,t,_=TILE[muc]; K=int(N*k+.5); T=int(N*t+.5); return {'khó':K,'trung bình':T,'dễ':N-K-T}
def _mot_de(N,muc,chu_de=None,sv=None,hat=0,them=()):
    rd=random.Random(hat); K=nap(sv,them); S=[]; NK=[]
    suy_dien(K,('A','C'),S); suy_dien(K,('B',),S); suy_dien(K,('D',),S); suy_dien(K,('E',),S)
    cd=list(chu_de or [f'CD{i}' for i in range(1,9)])
    ung=lambda X,m:[q for q in kho[X] if ('Loai',q,m) in K and ('BoQua',q) not in K and ('DaChon',q) not in K]
    kho={X:[f[1] for f in K.vt.get(('Thuoc',1,X),[]) if ('KhongVaoDe',f[1]) not in K] for X in cd}
    bo=[X for X in cd if not kho[X]]; cd=[X for X in cd if kho[X]]
    for X in bo: NK.append(('bo_chu_de',X))
    suc={X:len({CSDL[q]['nh'] for q in kho[X]}) for X in cd}
    if N>sum(suc.values()): NK.append(('giam_so_cau',N,sum(suc.values()))); N=sum(suc.values())
    # số câu theo chủ đề
    w={X:2 if ('TangTanSuat',X) in K else .5 if ('GiamTanSuat',X) in K else 1 for X in cd}
    tt={X:rd.random() for X in cd}
    n={X:0 for X in cd}
    for X in sorted(cd,key=lambda X:(-w[X],tt[X]))[:N]: n[X]=1
    W=sum(w.values())
    while sum(n.values())<N:
        X=max((X for X in cd if n[X]<suc[X]),key=lambda X:(N*w[X]/W-n[X],tt[X])); n[X]+=1
    n0=dict(n); m=lam_tron(N,muc); yc=dict(m); de=[]; dem=Counter(); ktde=Counter()
    hang=lambda X:0 if ('UuTienKho',X) in K else 2 if ('UuTienDe',X) in K else 1
    nhlam={CSDL[f[1]]['nh'] for f in K.lay('XepSau')}
    moi=lambda q:2 if ('XepSau',q) in K else 1 if CSDL[q]['nh'] in nhlam else 0  # chưa làm < cùng nhóm với câu đã làm < đã làm
    def chon(X,mm,vi=None,yc=None):
        c=ung(X,mm); 
        khoa=lambda q:(moi(q), ('TangTanSuat',CSDL[q]['kt']) not in K, ktde[CSDL[q]['kt']], rd.random())
        if vi=='cao': c=[q for q in c if CSDL[q]['dk']==max(CSDL[x]['dk'] for x in c)]
        if vi=='thap': c=[q for q in c if CSDL[q]['dk']==min(CSDL[x]['dk'] for x in c)]
        q=min(c,key=khoa); K.them(('DaChon',q)); suy_dien(K,('E',),S); de.append((q,X,mm,yc or mm)); dem[X]+=1; ktde[CSDL[q]['kt']]+=1; return q
    # chọn câu theo mức: khó, trung bình, dễ
    for mm in MUC:
        con=m[mm]
        while con:
            co=[X for X in cd if n[X]>dem[X] and ung(X,mm)]
            if co:
                chon(min(co,key=lambda X:(min(moi(q) for q in ung(X,mm)),hang(X),sum(1 for d in de if d[1]==X and d[2]==mm),dem[X]-n[X],tt[X])),mm); con-=1; continue
            # đổi số câu giữa các chủ đề: Y còn câu mức mm, Z còn chỗ và không bị về 0
            Y=[X for X in cd if ung(X,mm)]; Z=[X for X in cd if n[X]>dem[X] and n[X]>1]
            if Y and Z:
                y=min(Y,key=lambda X:(hang(X),n[X]-n0[X],tt[X])); z=min(Z,key=lambda X:(hang(X)==2,-(n[X]-dem[X]),tt[X]))
                n[y]+=1; n[z]-=1; NK.append(('doi_chu_de',mm,z,y)); continue
            # thiếu thật sự: L15, lấy mức gần nhất còn câu
            Xs=[X for X in cd if n[X]>dem[X]]; mt=X=None
            for v in THAY[mm]:
                X=min((X for X in Xs if ung(X,v)),key=lambda X:(hang(X),-(n[X]-dem[X]),tt[X]),default=None)
                if X is None:
                    Y=[X for X in cd if ung(X,v)]; Z=[X for X in Xs if n[X]>1]
                    if Y and Z:
                        X=min(Y,key=lambda X:tt[X]); z=min(Z,key=lambda X:(hang(X)==2,tt[X])); n[X]+=1; n[z]-=1; NK.append(('doi_chu_de',v,z,X))
                if X: mt=v; break
            if X is None: NK.append(('khong_du',mm,con)); break
            K.them(('CanCau',X,mm)); K.them(('ThieuCau',X,mm)); suy_dien(K,('D2',),S); NK.append(('L15',X,mm,mt))
            chon(X,mt,'thap' if MUC.index(mt)<MUC.index(mm) else 'cao',yc=mm); con-=1
    return dict(de=de,K=K,S=S,NK=NK,n0=n0,n=dict(dem),yc=yc,N=N)

def sinh_de(N,muc,chu_de=None,sv=None,hat=0,them=(),so_lan=10):
    """Chạy lại tối đa so_lan hạt giống, giữ đề ít cảnh báo nhất, bằng nhau thì ít đổi chủ đề nhất."""
    tot=None
    for i in range(so_lan):
        r=_mot_de(N,muc,chu_de,sv,hat+i*1000,them); d=(sum(x[0]=='khong_du' for x in r['NK']),sum(x[0]=='L15' for x in r['NK']),sum(x[0]=='doi_chu_de' for x in r['NK']))
        r['lan']=i+1; r['diem']=d
        if tot is None or d<tot['diem']: tot=r
        if d==(0,0,0): break
    return tot

from .quanhe import R as QH, LOAI
XUOI={'SD','DK','LL','GQ'}; NGUOC={'TP','GR'}; TT=['DK','SD','TP','LL','GQ','GR','CT','KV']
def lien_quan(ds_kt,vung=(),toi_da=3):
    """Kiến thức Y nối với một kiến thức yếu qua tập R. Trả về [(Y, số liên kết, ví dụ)]."""
    ds=set(ds_kt); c=defaultdict(list)
    for s,t,A,ka,B,kb in QH:
        for a in ka.split(','):
            if a==kb: continue
            for x,y,xuoi in((a,kb,True),(kb,a,False)):
                if x in ds and y not in ds and y not in vung:
                    uu=t in('CT','KV') or (xuoi and t in XUOI) or (not xuoi and t in NGUOC)
                    c[y].append((not uu,TT.index(t),f'{A} {LOAI[t]} {B}'))
    kq=[(sorted(v),y) for y,v in c.items()]
    kq.sort(key=lambda z:(z[0][0][0],-sum(not a[0] for a in z[0]),z[0][0][1],z[1]))
    return [(y,len(v),v[0][2]) for v,y in kq][:toi_da]
