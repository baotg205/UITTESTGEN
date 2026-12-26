"""Kiểm thử giao diện: thao tác thật trên Chromium bằng Playwright, với một máy chủ riêng chạy trên bản sao tạm.
Ảnh chụp từng bước nằm ở kiem_thu/anh/. Tên và MSSV trong file này là dữ liệu giả để thử."""
import os, shutil, socket, sqlite3, subprocess, sys, time, urllib.request
from playwright.sync_api import sync_playwright
import chung
D=chung.ban_sao(True); KT=D/'kt'; KT.mkdir(); PY=sys.executable
with socket.socket() as _s: _s.bind(('127.0.0.1',0)); CONG=_s.getsockname()[1]
U=f'http://127.0.0.1:{CONG}/'; NK=open(KT/'may-chu.log','w',encoding='utf-8'); A=str(chung.GOC/'kiem_thu'/'anh')+os.sep; shutil.rmtree(A,ignore_errors=True); os.makedirs(A)
def chay_may():
    p=subprocess.Popen([PY,'-m','uvicorn','app.main:app','--port',str(CONG)],cwd=D,stdout=NK,stderr=subprocess.STDOUT)
    mo=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(100):
        try: mo.open(U+'api/chung',timeout=2); return p
        except OSError: time.sleep(.2)
    p.terminate(); raise SystemExit('Máy chủ không chạy được, xem '+str(KT/'may-chu.log'))
M=chay_may()
dem=[0,0]
def t(ten,dk,them=''):
    dem[0 if dk else 1]+=1; print(('  ok ' if dk else 'SAI  ')+ten,'' if dk else them)
import openpyxl
with sync_playwright() as pw:
    b=pw.chromium.launch(); c=b.new_context(viewport={'width':1340,'height':800},accept_downloads=True); p=c.new_page(); er=[]
    p.on('pageerror',lambda e:er.append(str(e))); p.on('console',lambda m:m.type=='error' and er.append(m.text+' '+str(m.location.get('url'))))
    the=lambda:[x.split('\n')[0] for x in p.locator('#the a').all_inner_texts()]
    p.goto(U); p.wait_for_selector('table.bang'); p.wait_for_timeout(300); p.screenshot(path=A+'01.png')
    t('người dùng chỉ thấy 3 thẻ',the()==['Sinh đề','Làm bài','Kết quả'],the()); t('nhãn vai trò',p.inner_text('#vai-tro')=='Người dùng')
    p.goto(U+'#tri-thuc/cau-hoi'); p.wait_for_selector('#ks-mk'); t('mở thẳng địa chỉ của kỹ sư thì phải đăng nhập','Kỹ sư tri thức' in p.inner_text('main h1') and p.locator('#ks-lai').count()==1); p.screenshot(path=A+'02.png')
    p.fill('#ks-mk','abcdef'); p.fill('#ks-lai','abcdeg'); p.click('main form button'); p.wait_for_timeout(400); t('hai lần khác nhau','chưa giống nhau' in p.inner_text('#thong-bao'))
    p.fill('#ks-lai','abcdef'); p.select_option('#ks-tv','TV1'); p.click('main form button'); p.wait_for_selector('input[type=search]'); t('đặt mật khẩu xong về đúng trang đang mở',p.url.endswith('#tri-thuc/cau-hoi') and the()[-1]=='Tri thức và luật' and len(the())==5,(p.url,the()))
    t('nhãn vai trò 2',p.inner_text('#vai-tro')=='Kỹ sư tri thức (TV1)'); t('ẩn ô người làm bài',not p.locator('#sv').is_visible()); p.wait_for_timeout(500); p.screenshot(path=A+'03.png')
    p.click('#the >> text=Duyệt câu'); p.wait_for_selector('.goi-y'); t('không còn ô chọn người duyệt',p.get_by_text('Chọn người duyệt').count()==0); p.screenshot(path=A+'04.png')
    p.locator('.goi-y').filter(has_text='LLM-022').first.locator('button').click(); p.wait_for_selector('#q-LLM-022'); p.wait_for_timeout(500); t('hiện ai đang duyệt','TV1 đọc câu' in p.inner_text('#q-LLM-022 .buoc3')); t('số chờ duyệt ở thẻ',p.locator('#the .so-nho').inner_text()=='1')
    p.locator('#q-LLM-022 .buoc3').scroll_into_view_if_needed(); p.screenshot(path=A+'05.png')
    p.locator('#q-LLM-022 button:has-text("Duyệt câu")').click(); p.wait_for_timeout(900); t('duyệt được','Đã duyệt LLM-022' in p.inner_text('#thong-bao'),p.inner_text('#thong-bao')); t('ghi TV1','TV1' in p.locator('.goi-y').filter(has_text='LLM-022').first.inner_text())
    for x in ('Luật suy diễn','Khái niệm và quan hệ','Ngân hàng câu hỏi','Kiểm tra tập luật'):
        if x=='Luật suy diễn': p.click('#the >> text=Tri thức và luật')
        p.click(f'.con button:has-text("{x}")'); p.wait_for_timeout(1200 if 'Kiểm' in x else 500); t('mở '+x,p.locator('.con button[aria-selected=true]').inner_text()==x and 'Không mở được' not in p.inner_text('main'))
    with p.expect_download() as d: p.goto(U+'#duyet-cau'); p.wait_for_selector('text=Tải câu đã duyệt'); p.click('text=Tải câu đã duyệt')
    t('tải csv câu duyệt',os.path.getsize(d.value.path())>5000)
    p.click('.vai-tro'); p.wait_for_selector('text=Về vai trò người dùng'); p.wait_for_timeout(200); p.screenshot(path=A+'06.png')
    p.click('summary:has-text("Đổi mật khẩu")'); p.fill('#ks-cu','abcdef'); p.fill('#ks-moi','123456'); p.fill('#ks-lai','123456'); p.click('main form button'); p.wait_for_timeout(700); t('đổi mật khẩu','Đã đổi' in p.inner_text('#thong-bao'),p.inner_text('#thong-bao'))
    p.click('text=Về vai trò người dùng'); p.wait_for_selector('.co-cau, table.bang'); p.wait_for_timeout(400); t('về người dùng',len(the())==3 and p.inner_text('#vai-tro')=='Người dùng',the())
    p.go_back(); p.wait_for_timeout(600); t('bấm nút lùi vẫn phải đăng nhập',p.locator('#ks-mk').count()==1 and p.locator('#ks-lai').count()==0)
    p.fill('#ks-mk','sai-mat-khau'); p.click('main form button'); p.wait_for_timeout(1200); t('sai mật khẩu','chưa đúng' in p.inner_text('#thong-bao') and len(the())==3)
    p.fill('#ks-mk','123456'); p.keyboard.press('Enter'); p.wait_for_selector('.goi-y'); t('đăng nhập lại bằng Enter',len(the())==5)
    # mất phiên khi khởi động lại máy chủ
    M.terminate(); M.wait(); M=chay_may(); er.clear()
    p.locator('.goi-y').first.locator('button').click(); p.wait_for_timeout(700); t('hết phiên thì báo','Phiên của kỹ sư tri thức đã hết' in p.inner_text('#thong-bao'),p.inner_text('#thong-bao')); p.reload(); p.wait_for_selector('#ks-mk'); t('tải lại thì hỏi đăng nhập',True); er[:]=[e for e in er if '401' not in e]
    # ---- người dùng: sinh đề, tải mẫu, nhập
    p.goto(U+'#sinh-de'); p.wait_for_selector('table.bang'); p.click('button:has-text("Sinh đề")'); p.wait_for_selector('table.co-cau'); p.wait_for_timeout(300); p.screenshot(path=A+'07.png'); de=p.url.split('/')[-1]
    p.click('main >> text=Nhập kết quả từ file'); p.wait_for_selector('#n-file'); t('mở đúng đề',p.input_value('#n-de')==de and p.url.endswith('#nhap-ket-qua/'+de)); p.wait_for_timeout(200); p.screenshot(path=A+'08.png')
    with p.expect_download() as d: p.click('text=Tải file mẫu')
    f=d.value; t('tên file mẫu',f.suggested_filename==f'mau-ket-qua-de-{de}.xlsx',f.suggested_filename); f.save_as(str(KT/'m.xlsx'))
    k=sqlite3.connect(D/'dulieu'/'cstt.db'); da=[r[0] for r in k.execute('select c.dap_an from cau_trong_de t join cau_hoi c on c.ma=t.ma where t.de=? order by t.thu_tu',(de,))]; k.close()
    def dien(ten,ds):
        w=openpyxl.load_workbook(str(KT/'m.xlsx')); s=w['Kết quả']
        for i,(a,n,x) in enumerate(ds,2):
            s.cell(i,2,a); s.cell(i,3,n)
            for j,v in enumerate(x,4): s.cell(i,j,v)
        w.save(ten)
    sai=lambda x:'B' if x=='A' else 'A'
    A1=da[:]; A2=[x if i%2 else sai(x) for i,x in enumerate(da)]; A3=[x if i>19 else sai(x) for i,x in enumerate(da)]; A3[5]=None
    dien(str(KT/'loi.xlsx'),[('24520001','Nguyễn Văn Ánh',A1),('24520002','Trần Thị Bình',['Z']+A2[1:]),('24520001','Lê Đức Ước',A3),('','',A1)])
    p.set_input_files('#n-file',str(KT/'loi.xlsx')); p.wait_for_selector('.loi-lon'); p.wait_for_timeout(200); p.screenshot(path=A+'09.png'); tx=p.inner_text('main'); t('báo lỗi từng dòng','3 dòng có lỗi' in tx and 'Câu 1 ghi "Z"' in tx and 'Trùng với dòng 2' in tx and 'Thiếu họ tên' in tx,tx[:600]); t('khóa nút lưu',p.locator('button:has-text("Chấm và lưu")').is_disabled())
    dien(str(KT/'dung.xlsx'),[('24520001','Nguyễn Văn Ánh',A1),('24520002','Trần Thị Bình',A2),('','Lê Đức Ước',A3)])
    p.set_input_files('#n-file',str(KT/'dung.xlsx')); p.wait_for_selector('h2:has-text("Xem trước: 3 sinh viên")'); p.wait_for_timeout(200); p.screenshot(path=A+'10.png'); t('mở nút lưu',p.locator('button:has-text("Chấm và lưu 3 bài")').is_enabled())
    p.select_option('#n-de',index=1); p.wait_for_selector('.loi-lon'); t('đổi sang đề khác thì báo lệch mã đề',f'Mã đề ghi {de}' in p.inner_text('main')); p.select_option('#n-de',de); p.wait_for_selector('h2:has-text("Xem trước: 3 sinh viên")')
    p.click('button:has-text("Chấm và lưu 3 bài")'); p.wait_for_selector('h2:has-text("Đã chấm và lưu 3 bài")'); p.wait_for_timeout(300); p.screenshot(path=A+'11.png'); tx=p.inner_text('main'); t('điểm sau khi lưu','30/30' in tx and '15/30' in tx,tx[-300:])
    p.set_input_files('#n-file',str(KT/'dung.xlsx')); p.wait_for_selector('h2:has-text("Xem trước")'); t('nhập lại không cộng đôi','đều đã có kết quả' in p.inner_text('main') and p.locator('button:has-text("Chấm và lưu")').is_disabled())
    p.go_back(); p.go_forward(); p.wait_for_selector('#n-file'); p.set_input_files('#n-file',{'name':'anh.png','mimeType':'image/png','buffer':b'\x89PNG\r\n\x1a\n\x00\x01'}); p.wait_for_selector('h2:has-text("Chưa nhập được")'); t('file lạ',True); er[:]=[e for e in er if '400' not in e]
    with p.expect_file_chooser() as fc: p.click('label:has-text("Chọn file")')
    t('nút Chọn file mở hộp chọn',fc.value is not None); t('thẻ Kết quả sáng',p.locator('#the a[aria-current]').inner_text()=='Kết quả')
    p.click('#the >> text=Kết quả'); p.wait_for_selector('text=Chưa chọn người làm bài'); t('trang kết quả có lối vào',p.locator('main a:has-text("Nhập kết quả từ file")').count()==1)
    ds=p.locator('#sv option').all_inner_texts(); t('sinh viên mới có trong danh sách',any('Trần Thị Bình (24520002), 1 bài' in x for x in ds),ds); p.select_option('#sv',label='Trần Thị Bình (24520002), 1 bài'); p.wait_for_selector('text=Năng lực theo chủ đề'); p.wait_for_timeout(300); p.screenshot(path=A+'12.png',full_page=True); t('có năng lực và gợi ý','Gợi ý ôn tập' in p.inner_text('main') and 'yếu' in p.inner_text('main'))
    p.locator('svg.do-thi circle').last.click(); p.wait_for_selector('.diem'); t('mở bài đã nhập','Các câu làm sai (15)' in p.inner_text('main'))
    # đề tiếp theo bám năng lực của sinh viên vừa nhập
    p.click('text=Tạo đề tiếp theo'); p.wait_for_selector('table.co-cau'); t('đề tiếp theo cho sinh viên nhập file','Ra cho Trần Thị Bình (24520002)' in p.inner_text('main') and 'Đang yếu, tăng câu' in p.inner_text('main')); 
    # làm bài trên web vẫn chạy
    p.click('text=Làm đề này'); p.wait_for_selector('.phieu'); [p.locator('article.cau').nth(i).locator('.lc button').first.click() for i in range(30)]; p.click('.phieu button:has-text("Nộp bài")'); p.wait_for_selector('.diem'); t('làm bài trên web',True)
    # kịch bản demo ở màn hình 1366 phóng to 125%
    q=b.new_context(viewport={'width':1093,'height':580}).new_page(); q.on('pageerror',lambda e:er.append(str(e)))
    q.goto(U); q.wait_for_selector('table.bang'); q.select_option('#sv','1'); q.wait_for_timeout(400); q.click('#the >> text=Kết quả'); q.wait_for_selector('text=Năng lực theo chủ đề'); q.wait_for_timeout(200); q.screenshot(path=A+'20.png'); t('11/26 và 8/20','11/26' in q.inner_text('main') and '8/20' in q.inner_text('main'))
    q.click('#the >> text=Sinh đề'); q.wait_for_timeout(400); q.click('button:has-text("Sinh đề")'); q.wait_for_selector('table.co-cau'); r=q.locator('table.co-cau tr').filter(has_text='CD7'); t('CD7 8 câu','Vì sao 8 câu?' in r.inner_text()); r.locator('button:has-text("Vì sao")').click(); q.wait_for_timeout(200); q.screenshot(path=A+'21.png')
    r.locator('button.tron').nth(3).click(); q.wait_for_timeout(900); x=q.locator('article.cau').filter(has_text='18 byte'); t('câu 18 byte ở 24 hoặc 25',x.get_attribute('id') in ('c24','c25'),x.get_attribute('id')); x.locator('button:has-text("Vì sao chọn")').click(); t('bốn luật',all(l in x.inner_text() for l in ('L03','L08','L12','L14')))
    q.click('.vai-tro'); q.wait_for_selector('#ks-mk'); q.wait_for_timeout(200); q.screenshot(path=A+'22.png'); q.fill('#ks-mk','123456'); q.keyboard.press('Enter'); q.wait_for_selector('.goi-y'); q.wait_for_timeout(300); q.screenshot(path=A+'23.png'); t('đầu trang không tràn',q.evaluate('document.documentElement.scrollWidth<=innerWidth') and q.evaluate("(()=>{const n=document.querySelector('#the');return n.scrollWidth<=n.clientWidth+1})()"))
    q.click('#the >> text=Kết quả'); q.wait_for_timeout(500); q.screenshot(path=A+'24.png'); t('kỹ sư xem kết quả không tràn',q.evaluate('document.documentElement.scrollWidth<=innerWidth') and q.evaluate("(()=>{const n=document.querySelector('#the');return n.scrollWidth<=n.clientWidth+1})()"))
    m=b.new_context(viewport={'width':390,'height':780}).new_page(); m.goto(U+'#nhap-ket-qua'); m.wait_for_selector('#n-file'); m.wait_for_timeout(300); m.screenshot(path=A+'30.png'); t('điện thoại không tràn ngang',m.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),m.evaluate('document.documentElement.scrollWidth'))
    t('không lỗi JS',not er,er); b.close()
M.terminate(); M.wait(); NK.close(); vet=(KT/'may-chu.log').read_text(encoding='utf-8',errors='replace').count('Traceback')
print(f'ĐẠT {dem[0]}/{sum(dem)}, {vet} lỗi trong nhật ký máy chủ'); raise SystemExit(dem[1]>0 or vet>0)
