"""Đối chiếu các hàm trong Funcs với 38 câu đã duyệt đáp án, và hàm GiaTriSemaphore với slide, CSDL."""
import chung
from app.ham import *
KQ=[]
def T(ma, ham, tinh, da, lua): KQ.append((ma,ham,tinh,lua, abs(tinh-da)<1e-6 if isinstance(da,(int,float)) and not isinstance(da,bool) else tinh==da))
# CD4
AT={'P1':0,'P2':1,'P3':2}; BT={'P1':24,'P2':3,'P3':3}
S,C=LapLich('FCFS',AT,BT); w=ChiSoDinhThoi(AT,BT,S,C)['WT']; T('GK-1415-2-11','LapLich FCFS',sum(w.values())/3,16,'C')
BT={'P1':24,'P2':4,'P3':3}; S,C=LapLich('UuTien',AT,BT,{'P1':3,'P2':1,'P3':2}); w=ChiSoDinhThoi(AT,BT,S,C)['WT']; T('GK-1415-2-12','LapLich UuTien',sum(w.values()),49,'A')
T('GK-1819-1-14','ChoToiDaRR',all(ChoToiDaRR(n,q)==(n-1)*q for n in range(1,9) for q in range(1,9)),True,'A')
T('GK-2122-2-15','ChoToiDaRR',ChoToiDaRR(11,15),150,'A'); T('TT-09','ChoToiDaRR',ChoToiDaRR(10,9),81,'B')
# CD6
Al={'P1':(1,0,0),'P2':(0,2,0),'P3':(1,0,0),'P4':(0,0,2)}; Ne={'P1':(0,1,0),'P2':(1,0,1),'P3':(0,1,0),'P4':(1,0,0)}
T('CK-1819-1-09','DemChuoiAnToan',DemChuoiAnToan((2,0,0),Al,Ne),2,'B'); T('CK-1617-2-07','DemChuoiAnToan',DemChuoiAnToan((1,0,0),Al,Ne),2,'B')
A={'P1':(1,2,2,1),'P2':(3,1,1,3),'P3':(5,1,4,2),'P4':(3,1,2,2),'P5':(1,2,1,4)}
M={'P1':(3,2,4,3),'P2':(8,2,1,6),'P3':(7,5,5,5),'P4':(3,4,7,6),'P5':(4,6,3,7)}
N={p:tuple(m-a for m,a in zip(M[p],A[p])) for p in A}; Av=(4,2,3,5)
o={'A':'P5 P1 P2 P4 P3','B':'P2 P4 P3 P1 P5','C':'P3 P1 P5 P4 P2','D':'P1 P3 P2 P4 P5'}
T('CK-2122-2-06','LaChuoiAnToan',[k for k,c in o.items() if LaChuoiAnToan(c.split(),Av,A,N)],['D'],'D')
r={'A':('P4',(1,2,3,4)),'B':('P3',(2,3,1,3)),'C':('P5',(3,2,2,3)),'D':('P2',(2,1,0,2))}
T('CK-2122-2-07','DuocCapPhat',[k for k,(p,q) in r.items() if DuocCapPhat(p,q,Av,A,N)],['D'],'D')
# CD7 placement
T('CK-2021-1-20','ChonVungNho first-fit',ChonVungNho('first-fit',[150,180,400,200,320],160,{3,4},4),2,'C')
v=[405,260,350,240,365,340]; p=ChonVungNho('first-fit',v,230,{3},3); q=ChonVungNho('first-fit',v,335,{3,p},3); T('CK-2324-1-22','ChonVungNho first-fit',(p,q),(1,5),'D')
T('CK-1617-2-02','ChonVungNho next-fit',ChonVungNho('next-fit',[250,100,200,400],240,{2},2),4,'D')
T('CK-1819-2-17','ChonVungNho next-fit',ChonVungNho('next-fit',[250,100,200,400,300],160,{2},2),3,'B')
T('CK-2122-2-03','ChonVungNho best-fit',ChonVungNho('best-fit',[200,180,140,220,360],196,{2},2),1,'D')
# anh xa
b={0:6,1:4,2:5,3:7,4:1,5:9}
T('CK-1819-1-03','DiaChiLuanLy',DiaChiLuanLy(4100,1024,b),1028,'C'); T('CK-1718-2-08','DiaChiLuanLy',DiaChiLuanLy(4200,1024,b),1128,'C')
T('CK-2021-1-03','DiaChiVatLy',DiaChiVatLy(684,1024,{0:4,1:2}),4780,'C')
T('CK-1819-2-07','DiaChiVatLy',[f for f in(2,3,4,5) if DiaChiVatLy(3532,1024,{3:f})==4556],[4],'C')
T('CK-2122-2-04','DiaChiVatLy',DiaChiVatLy(4542,2048,{1:3,2:6,3:5,4:1})//2048,6,'A')
# so bit
MB=2**20
T('CK-1819-1-08','SoBitDiaChi',(SoBitDiaChi(32,2*MB),SoBitDiaChi(16,2*MB)),(26,25),'D')
T('CK-1617-2-06','SoBitDiaChi',(SoBitDiaChi(32,1024),SoBitDiaChi(16,1024)),(15,14),'C'); T('CK-2122-2-11','SoBitDiaChi',SoBitDiaChi(108,2048),18,'C')
# bang trang
T('CK-1819-1-05','KichThuocBangTrang',KichThuocBangTrang(32,4096)[0],2**20,'A'); T('CK-1617-2-03','KichThuocBangTrang',KichThuocBangTrang(32,2048)[0],2**21,'B')
T('CK-2021-1-08','KichThuocBangTrang',KichThuocBangTrang(so_muc=2**19,byte_moi_muc=1)[1],512*1024,'C'); T('CK-1819-2-10','KichThuocBangTrang',KichThuocBangTrang(32,4096,byte_moi_muc=4)[1],4*MB,'A')
T('CK-2122-2-12','KichThuocBangTrang',KichThuocBangTrang(so_muc=108)[0],108,'A')
# EAT
T('CK-1819-1-04','EAT tim x',EAT(.9,30,None,250),200,'A'); T('CK-2021-1-05','EAT tim alpha',EAT(None,12.5,250,275),.95,'C'); T('CK-2324-1-05','EAT tim x',EAT(.95,21,None,210),180,'B')
T('CK-1617-2-01','EAT',EAT(.85,0,250),287.5,'D'); T('CK-1819-2-09','GiaiEAT',round(GiaiEAT(.9,260,.7,300)[1],6),40,'C'); T('CK-2122-2-23','EAT tim eps',EAT(.9,None,210,250),19,'A'); T('CK-2223-2-10','EAT',EAT(.9,36,240),300,'B')
# thay trang
ch=[2,4,1,8,2,3,5,4,6,7,3,7,2,8,6,5,3,4,1,6]
T('CK-2223-2-15','ThayTrang LRU',ThayTrang('LRU',ch,4)[ch.index(5)][2],1,'C'); T('CK-2223-2-16','ThayTrang OPT',sum(l for _,l,_ in ThayTrang('OPT',ch,4)[:ch.index(7)]),7,'A')
n36=len(KQ)
T('GK-1718-2-15','SoTienTrinh',SoTienTrinh(4),16,'B'); T('GK-2122-2-09','SoTienTrinh',SoTienTrinh(3),8,'C')
for k in KQ: print('%-14s %-26s %-22s đáp án %s %s'%(k[0],k[1],k[2],k[3],'khớp' if k[4] else '*** LỆCH'))
print(f'{sum(k[4] for k in KQ)}/{len(KQ)} câu khớp ({n36} câu tính toán, {len(KQ)-n36} câu fork)'); assert all(k[4] for k in KQ)
# GiaTriSemaphore: S = -3 thi co 3 tien trinh doi (CK-2122-2-19), khoi tao k cho k tien trinh vao (CK-1819-2-01)
S, doi, _ = GiaTriSemaphore(1, [('wait', f'P{i}') for i in range(1, 5)]); assert (S, len(doi)) == (-3, 3)
S, doi, _ = GiaTriSemaphore(5, [('wait', f'P{i}') for i in range(1, 7)]); assert (S, doi) == (-1, ['P6'])
S, doi, _ = GiaTriSemaphore(0, [('wait', 'P1'), ('wait', 'P2'), ('signal', 'P3')]); assert (S, doi) == (-1, ['P2'])
print('GiaTriSemaphore: khớp 3/3 tình huống')
# MoPhongDongBo: vi du count = 5 voi count++ va count-- (C5.1 tr.11), deadlock voi S, Q (C5.3 tr.17), diem hen P1, P2 (C5.3 tr.14)
assert MoPhongDongBo({}, {'P': [['load', 'c'], ['add', 1], ['store', 'c']], 'C': [['load', 'c'], ['add', -1], ['store', 'c']]}, {'c': 5})[2] == {4, 5, 6}
P0 = [['wait', 'S'], ['wait', 'Q'], ['signal', 'S'], ['signal', 'Q']]; P1 = [['wait', 'Q'], ['wait', 'S'], ['signal', 'Q'], ['signal', 'S']]
assert MoPhongDongBo({'S': 1, 'Q': 1}, {'P0': P0, 'P1': P1})[1] and not MoPhongDongBo({'S': 1, 'Q': 1}, {'P0': P0, 'P1': P0})[1]
ra, dead, _ = MoPhongDongBo({'s1': 0, 's2': 0}, {'P1': [['in', 'A'], ['signal', 's1'], ['wait', 's2'], ['in', 'a']], 'P2': [['in', 'B'], ['signal', 's2'], ['wait', 's1'], ['in', 'b']]}); assert ra == {'ABab', 'ABba', 'BAab', 'BAba'} and not dead
print('MoPhongDongBo: khớp 3/3 ví dụ trong slide chương 5')
assert TapLamViec([1, 2, 3, 2, 2, 3], 4) == [2, 3] and len(TapLamViec([4, 4, 4, 5], 10)) == 2
print('TapLamViec: khớp 2/2 tình huống tính tay')
