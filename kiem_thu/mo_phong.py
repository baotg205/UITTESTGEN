"""Kiểm thử với sinh viên MÔ PHỎNG (IRT ba tham số, có đoán mò).
Chạy trên CSDL trong bộ nhớ gồm 251 câu từ đề thi, không có câu LLM, không ghi vào dulieu/. Mất vài phút."""
import sys, random, json, math, statistics as st
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
import chung
SO_SV, SO_DE, N, MUC = 200, 4, 30, 'Trung bình'
ALL=[f'CD{i}' for i in range(1,9)]
def nap():
    from app import csdl; csdl.khoi_dong(':memory:')
    return {r['ma']:dict(r,lua_chon=json.loads(r['lua_chon'])) for r in csdl.hoi("SELECT ma,chu_de,kien_thuc,do_kho,lua_chon,dap_an FROM cau_hoi WHERE trang_thai_cau='đạt'")}
Q=None
def xep(p): return 'yếu' if p<.5 else 'vững' if p>=.8 else 'trung bình'
def chay(a):
    global Q
    i,thich_nghi=a
    if Q is None: Q=nap()
    from app.sinhde import sinh_de, CSDL, SOCAU
    from app.hocvien import nap_nang_luc, muc_nang_luc
    from app.mophong import xac_suat, tra_loi
    rd=random.Random(1000+i); chung=rd.gauss(0,1); theta={X:chung+rd.gauss(0,1.5) for X in ALL}
    duoc=[c for c in Q.values() if not CSDL[c['ma']]['ngoai'] and c['chu_de']!='CD9']
    that={X:st.mean(xac_suat(theta[X],c['do_kho'],len(c['lua_chon'])) for c in duoc if c['chu_de']==X) for X in ALL}
    biet={X:st.mean(xac_suat(theta[X],c['do_kho'],len(c['lua_chon']),False) for c in duoc if c['chu_de']==X) for X in ALL}
    kq=defaultdict(lambda:[0,0]); lam=[]; ra=[]
    for k in range(SO_DE):
        sv=dict(ten='sv',ket_qua={X:tuple(v) for X,v in kq.items()} if thich_nghi else {},da_lam=sorted(lam))
        r=sinh_de(N,MUC,ALL,sv,i*100+k); ds=[d[0] for d in r['de']]; dung=0
        for q in ds:
            c=Q[q]; d=int(tra_loi(rd,theta,c)==c['dap_an']); dung+=d
            for X in (c['chu_de'],c['kien_thuc']): kq[X][0]+=d; kq[X][1]+=1
        lam+=[q for q in ds if q not in lam]
        K,_=nap_nang_luc({X:tuple(v) for X,v in kq.items()})
        ra.append(dict(diem=round(10*dung/len(ds),2),n=dict(Counter(Q[q]['chu_de'] for q in ds)),nl={X:muc_nang_luc(K,X) for X in ALL},kq={X:tuple(kq[X]) for X in ALL}))
    return dict(i=i,tn=thich_nghi,theta=theta,that=that,biet=biet,de=ra)
def spearman(x,y):
    def h(v):
        o=sorted(range(len(v)),key=v.__getitem__); r=[0]*len(v); i=0
        while i<len(o):
            j=i
            while j+1<len(o) and v[o[j+1]]==v[o[i]]: j+=1
            for k in range(i,j+1): r[o[k]]=(i+j)/2
            i=j+1
        return r
    a,b=h(x),h(y); ma,mb=st.mean(a),st.mean(b)
    return sum((p-ma)*(q-mb) for p,q in zip(a,b))/math.sqrt(sum((p-ma)**2 for p in a)*sum((q-mb)**2 for q in b))
def bao(ds,ten):
    print('== MÔ PHỎNG:',ten,len(ds),'sinh viên')
    for k in range(SO_DE):
        print(' đề',k+1,'Spearman điểm - năng lực trung bình %.3f'%spearman([d['de'][k]['diem'] for d in ds],[st.mean(d['theta'].values()) for d in ds]),'điểm trung bình %.2f'%st.mean(d['de'][k]['diem'] for d in ds))
        cap=[(xep(d['that'][X]),d['de'][k]['nl'][X]) for d in ds for X in ALL]; du=[c for c in cap if c[1]!='chưa đủ dữ liệu']
        ma=Counter(du); yt=sum(c[0]=='yếu' for c in du); yb=sum(c[1]=='yếu' for c in du); tp=ma['yếu','yếu']
        print('   đủ dữ liệu %d/%d; khớp 3 mức %.1f%%; yếu thật %d, báo yếu %d, đúng %d => phát hiện %.1f%%, báo đúng %.1f%%'%(len(du),len(cap),100*sum(a==b for a,b in du)/len(du),yt,yb,tp,100*tp/yt,100*tp/yb),'yếu báo vững',ma['yếu','vững'],'vững báo yếu',ma['vững','yếu'])
        if k in(0,3): print('   ma trận',{f'{a}->{b}':n for (a,b),n in sorted(ma.items())})
if __name__=='__main__':
    with Pool(2) as p: R=p.map(chay,[(i,t) for i in range(SO_SV) for t in (True,False)],chunksize=4)
    A=[r for r in R if r['tn']]; B=[r for r in R if not r['tn']]
    bao(A,'đề theo năng lực'); bao(B,'đề không theo năng lực')
    print('phân bố thật',Counter(xep(d['that'][X]) for d in A for X in ALL),'nếu bỏ đoán mò',Counter(xep(d['biet'][X]) for d in A for X in ALL))
    # số câu của chủ đề yếu thật, và của chủ đề hệ thống xếp là yếu
    for ten,ds in(('theo năng lực',A),('không theo năng lực',B)):
        for k in range(SO_DE):
            y=[d['de'][k]['n'].get(X,0) for d in ds for X in ALL if xep(d['that'][X])=='yếu']; v=[d['de'][k]['n'].get(X,0) for d in ds for X in ALL if xep(d['that'][X])=='vững']
            print(ten,'đề',k+1,'số câu mỗi chủ đề: yếu thật %.2f, vững thật %.2f'%(st.mean(y),st.mean(v)), 'số cặp',len(y),len(v))
    for k in range(1,SO_DE):
        g=defaultdict(list)
        for d in A:
            for X in ALL: g[d['de'][k-1]['nl'][X]].append(d['de'][k]['n'].get(X,0))
        print('đề',k+1,'số câu theo mức hệ thống xếp ở lần trước',{m:(round(st.mean(v),2),len(v)) for m,v in g.items()})
    # đoán mò: chủ đề không biết gì theo c=0 (<50%) mà hệ thống không báo yếu
    for k in(0,3):
        z=[d['de'][k]['nl'][X] for d in A for X in ALL if d['biet'][X]<.5 and d['de'][k]['nl'][X]!='chưa đủ dữ liệu']; print('phần thực sự biết dưới 50% (bỏ đoán mò), sau đề',k+1,Counter(z),len(z))
    # chênh lệch số câu ở chủ đề yếu thật giữa hai cách, ghép theo từng sinh viên, đề cuối
    d0={d['i']:d for d in B}; lech=[]
    for d in A:
        y=[X for X in ALL if xep(d['that'][X])=='yếu']
        if y: lech.append(st.mean(d['de'][-1]['n'].get(X,0)-d0[d['i']]['de'][-1]['n'].get(X,0) for X in y))
    m=st.mean(lech); e=1.96*st.stdev(lech)/math.sqrt(len(lech)); print('đề %d: %d sinh viên có chủ đề yếu, chênh lệch %.2f câu mỗi chủ đề yếu (95%%: %.2f đến %.2f)'%(SO_DE,len(lech),m,m-e,m+e))
