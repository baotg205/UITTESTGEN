/* Trang demo. Mọi chữ lấy từ máy chủ đều chèn bằng textContent, không chèn HTML. */
'use strict';
const $ = s => document.querySelector(s);
const h = (the, tt = {}, ...con) => {
  const e = document.createElement(the);
  for (const [k, v] of Object.entries(tt || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'class') e.className = v;
    else if (k === 'value' || k === 'checked' || k === 'disabled' || k === 'selected') e[k] = v;
    else if (k === 'style') e.style.cssText = v;
    else e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...phang(con)); return e;
};
const s = (the, tt = {}, ...con) => { const e = document.createElementNS('http://www.w3.org/2000/svg', the); for (const [k, v] of Object.entries(tt)) k.startsWith('on') ? e.addEventListener(k.slice(2), v) : e.setAttribute(k, v); e.append(...phang(con)); return e; };
const phang = c => c.flat(4).filter(x => x != null && x !== false), dat = (e, ...c) => { e.replaceChildren(...phang(c)); return e; }, ghep = (e, ...c) => { e.append(...phang(c)); return e; };
const vn = (x, n = 2) => Number(x).toLocaleString('vi-VN', { maximumFractionDigits: n });
const phut = g => g < 60 ? `${g} giây` : `${Math.round(g / 60)} phút`;
const gio = g => `${g < 0 ? '−' : ''}${String(Math.floor(Math.abs(g) / 60)).padStart(2, '0')}:${String(Math.abs(g) % 60).padStart(2, '0')}`;
const pt = (a, b) => b ? Math.round(100 * a / b) : 0;

async function api(duong, than, cach) {
  let r;
  try { r = await fetch('/api' + duong, than !== undefined || cach ? { method: cach || 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(than ?? {}) } : {}); }
  catch { throw Error('Không kết nối được với máy chủ. Kiểm tra cửa sổ chay-demo.bat còn mở không.'); }
  const d = await r.json().catch(() => ({}));
  if (r.status === 401 && CH?.ky_su) { CH.ky_su = null; TRI = null; veVaiTro(); throw Error('Phiên của kỹ sư tri thức đã hết. Bấm "Vai trò" ở góc trên bên phải để đăng nhập lại.'); }
  if (!r.ok) throw Error(typeof d.detail === 'string' ? d.detail : 'Dữ liệu gửi lên chưa đúng, kiểm tra lại các ô đã nhập.');
  return d;
}
function bao(cau, loi) { const e = h('div', { class: loi ? 'loi' : '' }, cau); dat($('#thong-bao'), e); setTimeout(() => e.remove(), loi ? 9000 : 4000); }
/* chạy việc lâu: khóa nút, hiện vòng quay, báo lỗi */
async function chay(nut, chu, viec) {
  const cu = [...nut.childNodes]; nut.disabled = true; dat(nut, h('span', { class: 'quay' }), chu);
  try { return await viec(); } catch (e) { bao(e.message, true); } finally { nut.disabled = false; dat(nut, ...cu); }
}
const goi = (e, chu) => { // chú thích khi rê chuột hoặc đưa tiêu điểm
  const o = $('#chu-thich'), hien = () => { o.textContent = chu; o.hidden = false; const r = e.getBoundingClientRect(); o.style.left = Math.min(innerWidth - o.offsetWidth - 8, Math.max(8, r.left + r.width / 2 - o.offsetWidth / 2)) + 'px'; o.style.top = (r.top - o.offsetHeight - 8 < 0 ? r.bottom + 8 : r.top - o.offsetHeight - 8) + 'px'; }, an = () => o.hidden = true;
  e.addEventListener('mouseenter', hien); e.addEventListener('mouseleave', an); e.addEventListener('focus', hien); e.addEventListener('blur', an); return e;
};

let CH = null;                 // dữ liệu chung
const TT = { sv: '', form: { so_cau: 30, muc: 'Trung bình', chu_de: null }, bai: {}, con: 'luat' };
const MUC = [['dễ', 'trong'], ['trung bình', 'nua'], ['khó', 'to']];
const lopMuc = m => MUC.find(x => x[0] === m)[1];
const tenCD = ma => { const c = CH.chu_de.find(x => x.ma === ma); return c ? `${c.ma} ${c.ten}` : ma; };
const THE = [['sinh-de', 'Sinh đề'], ['lam-bai', 'Làm bài'], ['ket-qua', 'Kết quả'], ['duyet-cau', 'Duyệt câu'], ['tri-thuc', 'Tri thức và luật']];
const CUA_KY_SU = ['duyet-cau', 'tri-thuc'];   // hai thẻ chỉ kỹ sư tri thức thấy. Máy chủ cũng chặn, xem app/vaitro.py
function veVaiTro(dang) { // tên vai trò ở góc phải, ô Người làm bài chỉ hiện ở các thẻ cần đến
  $('#vai-tro').textContent = CH.ky_su ? `Kỹ sư tri thức (${CH.ky_su})` : 'Người dùng';
  const an = [...CUA_KY_SU, 'ky-su', 'nhap-ket-qua'].includes(dang); $('.chon-sv').hidden = an;
  document.body.classList.toggle('ky-su', !!CH.ky_su); document.body.classList.toggle('co-sv', !an);
}

async function napChung() {
  CH = await api('/chung');
  const o = $('#sv'), nhom = (t, ds) => ds.length ? h('optgroup', { label: t }, ds.map(x => h('option', { value: x.id }, `${x.ten}, ${x.so_bai} bài`))) : null;
  dat(o, h('option', { value: '' }, 'Làm thử, không lưu năng lực'), nhom('Sinh viên', CH.sinh_vien.filter(x => !x.nhan)), nhom('Sinh viên mô phỏng', CH.sinh_vien.filter(x => x.nhan)), h('option', { value: '+' }, 'Thêm sinh viên…'));
  o.value = TT.sv; if (o.selectedIndex < 0) { TT.sv = ''; o.value = ''; }
}
function veThe(dang) {
  veVaiTro(dang);
  dat($('#the'), ...THE.filter(([m]) => CH.ky_su || !CUA_KY_SU.includes(m)).map(([m, t]) => h('a', { href: '#' + m, 'aria-current': m === (dang === 'nhap-ket-qua' ? 'ket-qua' : dang) ? 'page' : null }, t, m === 'duyet-cau' && CH.cho_duyet ? h('span', { class: 'so-nho', title: 'Câu đang chờ duyệt' }, CH.cho_duyet) : null)));
}
$('#sv').addEventListener('change', async e => {
  if (e.target.value === '+') {
    e.target.value = TT.sv; veThemSV(); return;
  }
  TT.sv = e.target.value; dieuHuong();
});
function veThemSV() {
  const o = h('input', { type: 'text', maxlength: 60, id: 'ten-sv', placeholder: 'Ví dụ: Sinh viên 04' });
  const f = h('form', { class: 'giay', onsubmit: async e => { e.preventDefault(); try { const r = await api('/sinh-vien', { ten: o.value }); TT.sv = String(r.id); await napChung(); bao('Đã thêm sinh viên.'); dieuHuong(); } catch (x) { bao(x.message, true); } } },
    h('h2', {}, 'Thêm sinh viên'), h('label', { class: 'nhan', for: 'ten-sv', style: 'margin-top:14px' }, 'Tên hiển thị'), o, h('div', { class: 'hang', style: 'margin-top:14px' }, h('button', { class: 'nut chinh' }, 'Thêm sinh viên'), h('button', { class: 'nut', type: 'button', onclick: dieuHuong }, 'Hủy')));
  dat($('#chinh'), h('div', { style: 'max-width:480px' }, f)); o.focus();
}
const nhanMP = sv => sv && sv.nhan ? h('span', { class: 'the-nho mp' }, sv.nhan) : null;

/* ---------- khối dùng chung ---------- */
function giaiThich(g) {
  return h('div', { class: 'vs' },
    g.buoc.length ? h('ol', {}, g.buoc.map(b => h('li', {}, h('span', { class: 'ma-luat' }, b.ma), h('span', {}, b.cau, h('span', { class: 'suy' }, b.gt.join(' ∧ ') + ' ⇒ ' + b.kl))))) : null,
    g.them.length ? h('ul', { style: g.buoc.length ? '' : 'border:0;margin:0;padding-top:0' }, g.them.map(t => h('li', { style: 'display:list-item' }, t))) : null);
}
function moRong(chu, dung) { // nút mở phần giải thích, chỉ dựng khi bấm
  const cho = h('div'), nut = h('button', { class: 'nut lien khong-in', type: 'button', 'aria-expanded': 'false', onclick: () => { const mo = nut.getAttribute('aria-expanded') === 'true'; nut.setAttribute('aria-expanded', String(!mo)); dat(cho, ...(mo ? [] : [dung()])); } }, chu);
  return [nut, cho];
}
const thanCau = c => [h('div', { class: 'de-bai' }, c.noi_dung), c.du_lieu_kem && !c.hinh ? h('pre', { class: 'ma-code', tabindex: 0 }, c.du_lieu_kem) : null, c.hinh ? h('img', { class: 'hinh', src: '/hinh/' + c.hinh, alt: c.du_lieu_kem || 'Hình của câu hỏi' }) : null];
function dapAn(c, chon) { // hiện lựa chọn, đáp án đúng và câu đã chọn
  return h('div', { class: 'lc' }, Object.entries(c.lua_chon).map(([k, t]) => {
    const d = c.dap_an === k, x = chon === k;
    return h('div', { class: d ? 'dung' : x ? 'sai' : '' }, h('span', { class: 'tron' + (x || (d && chon === undefined) ? ' to' : '') }, k), h('span', {}, t, d ? h('em', {}, x ? '✓ Bạn chọn đúng' : '✓ Đáp án') : x ? h('em', {}, '✗ Bạn chọn') : null));
  }));
}
const loiGiai = c => h('p', { class: 'nho', style: 'margin-top:9px;max-width:84ch' }, h('b', {}, 'Lời giải. '), c.loi_giai, c.slide ? h('span', { class: 'nhat' }, ` Slide ${c.slide}.`) : null);

/* ---------- thẻ 1: sinh đề ---------- */
async function trangSinhDe(id) {
  const f = TT.form, sv = CH.sinh_vien.find(x => String(x.id) === TT.sv);
  if (!f.chu_de) f.chu_de = CH.chu_de.filter(c => c.dem).map(c => c.ma);
  const kq = h('section', { 'aria-live': 'polite' });
  const so = h('input', { type: 'number', min: 1, max: 100, value: f.so_cau, id: 'so-cau', oninput: () => { truot.value = so.value; f.so_cau = +so.value; } });
  const truot = h('input', { type: 'range', min: 5, max: f.muc === 'Khó' ? 40 : 60, value: f.so_cau, 'aria-label': 'Số câu', oninput: () => { so.value = truot.value; f.so_cau = +truot.value; } });
  const nut = h('button', { class: 'nut chinh', style: 'width:100%;padding:11px' }, 'Sinh đề');
  const tao = () => chay(nut, 'Đang chọn câu', async () => {
    if (!f.chu_de.length) throw Error('Chọn ít nhất một chủ đề.');
    const d = await api('/de', { so_cau: f.so_cau, muc: f.muc, chu_de: f.chu_de, sv: TT.sv ? +TT.sv : null });
    history.replaceState(null, '', '#sinh-de/' + d.id); TT.de = d.id; veDe(kq, d);
  });
  const form = h('form', { class: 'giay dinh', onsubmit: e => { e.preventDefault(); tao(); } },
    h('h1', { style: 'margin-bottom:18px' }, 'Tạo đề mới'),
    h('fieldset', {}, h('label', { class: 'nhan', for: 'mon' }, 'Môn'), h('select', { class: 'o-chon', id: 'mon' }, CH.mon.map(m => h('option', { value: m.ma }, m.ten)))),
    h('fieldset', {}, h('label', { class: 'nhan', for: 'so-cau' }, 'Số câu'), h('div', { class: 'hang', style: 'flex-wrap:nowrap' }, h('div', { style: 'width:84px;flex:none' }, so), truot)),
    h('fieldset', {}, h('legend', {}, 'Mức độ khó'), h('div', { class: 'chon-muc' }, Object.entries(CH.muc).map(([m, t]) => h('label', {}, h('input', { type: 'radio', name: 'muc', checked: f.muc === m, onchange: () => { f.muc = m; truot.max = m === 'Khó' ? CH.kho_toi_da : 60; if (m === 'Khó' && f.so_cau > CH.kho_toi_da) { f.so_cau = CH.kho_toi_da; so.value = truot.value = f.so_cau; bao(`Đề Khó tối đa ${CH.kho_toi_da} câu.`); } } }), h('span', {}, h('b', {}, m), h('span', { class: 'nho nhat', style: 'display:block' }, `${vn(t[2] * 100, 0)}% dễ, ${vn(t[1] * 100, 0)}% trung bình, ${vn(t[0] * 100, 0)}% khó`)))))),
    h('fieldset', { class: 'ds-cd' }, h('legend', {}, 'Chủ đề'), CH.chu_de.filter(c => c.dem).map(c => { const e = h('label', {}, h('input', { type: 'checkbox', checked: f.chu_de.includes(c.ma), onchange: x => { f.chu_de = x.target.checked ? [...f.chu_de, c.ma] : f.chu_de.filter(y => y !== c.ma); } }), h('span', {}, c.ten), h('small', {}, `${c.dem['dễ'] + c.dem['trung bình'] + c.dem['khó']} câu`));
      return goi(e, `${c.dem['dễ']} dễ, ${c.dem['trung bình']} trung bình, ${c.dem['khó']} khó`); })),
    sv ? h('p', { class: 'nho nhat', style: 'margin-bottom:14px' }, 'Đề dựa trên năng lực của ', h('b', {}, sv.ten), '.') : null, nut);
  dat($('#chinh'), h('div', { class: 'hai-cot' }, form, kq));
  id = id || TT.de;
  if (id) { try { veDe(kq, await api(`/de/${id}?dap_an=true`)); } catch { TT.de = null; veRong(kq); } } else veRong(kq);
}
async function veRong(kq) {
  const ds = await api('/de');
  dat(kq, h('div', { class: 'giay' }, h('h2', {}, ds.length ? `Các đề đã tạo (${ds.length})` : 'Chưa có đề nào'), h('p', { class: 'nhat', style: 'margin:6px 0 16px' }, ds.length ? 'Bấm vào một đề để mở lại, hoặc chọn yêu cầu ở bên trái rồi bấm "Sinh đề".' : 'Chọn số câu, mức độ khó và chủ đề ở bên trái rồi bấm "Sinh đề".'),
    ds.length ? h('table', { class: 'bang' }, h('tr', {}, ['Đề', 'Số câu', 'Mức'].map(t => h('th', {}, t))), ds.map(d => h('tr', {}, h('td', {}, h('a', { href: '#sinh-de/' + d.id }, 'Đề ' + d.id)), h('td', {}, d.so_cau), h('td', {}, d.muc)))) : null));
}
function veDe(kq, d) {
  const theo = {}; d.cau.forEach(c => (theo[c.chu_de] ||= []).push(c)); let hien = false;
  const ds = h('div', { class: 'giay' });
  const veDS = () => dat(ds, h('div', { class: 'hang day', style: 'margin-bottom:8px' }, h('h2', {}, 'Các câu trong đề'), h('button', { class: 'nut khong-in', onclick: () => { hien = !hien; veDS(); } }, hien ? 'Ẩn đáp án' : 'Hiện đáp án')),
    d.cau.map(c => h('article', { class: 'cau', id: 'c' + c.thu_tu }, h('div', { class: 'cau-dau' }, h('b', {}, `Câu ${c.thu_tu}`), h('span', { class: 'hang', style: 'gap:6px' }, h('span', { class: 'tron ' + lopMuc(c.muc), style: 'width:15px;height:15px' }), `${c.muc}, độ khó ${vn(c.do_kho, 3)}`), h('span', {}, c.ten_kt), h('span', {}, c.ma), c.nguon === 'LLM' ? h('span', { class: 'the-nho llm' }, 'LLM sinh, nhóm đã duyệt') : null),
      ...thanCau(c), hien ? [dapAn(c), loiGiai(c)] : h('div', { class: 'lc' }, Object.entries(c.lua_chon).map(([k, t]) => h('div', {}, h('span', { class: 'tron' }, k), h('span', {}, t)))), ...moRong('Vì sao chọn câu này?', () => giaiThich(c.giai_thich)))));
  veDS();
  const t = d.tom_tat;
  dat(kq, h('div', { class: 'giay' },
    h('div', { class: 'hang day', style: 'align-items:flex-start' }, h('div', {}, h('h1', {}, `Đề ${d.id}: ${d.so_cau} câu, mức ${d.muc}`), h('p', { class: 'nhat hang', style: 'margin-top:5px;gap:8px' }, h('span', {}, `Thời gian ước lượng ${phut(d.thoi_gian)}. ` + (d.sinh_vien ? 'Ra cho ' + d.sinh_vien.ten : 'Đề làm thử, không theo năng lực của ai.')), nhanMP(d.sinh_vien))),
      h('div', { class: 'hang khong-in' }, h('button', { class: 'nut', onclick: () => print() }, 'In đề'), h('a', { class: 'nut', href: '#nhap-ket-qua/' + d.id }, 'Nhập kết quả từ file'), h('a', { class: 'nut chinh', href: '#lam-bai/' + d.id }, 'Làm đề này'))),
    d.canh_bao.map(c => h('div', { class: 'canh' }, h('b', {}, c.loai === 'L15' ? 'Luật L15. ' : 'Lưu ý. '), c.cau)),
    h('table', { class: 'co-cau' }, h('tbody', {}, Object.keys(theo).sort().map(x => { const n = theo[x].length, tr = d.de_truoc?.n[x], cho = h('div'), co = d.giai_thich_chu_de[x].buoc.at(-1)?.ma;
      const nut = h('button', { class: 'nut lien khong-in', 'aria-expanded': 'false', onclick: () => { const mo = nut.getAttribute('aria-expanded') === 'true'; nut.setAttribute('aria-expanded', String(!mo)); dat(cho, ...(mo ? [] : [giaiThich(d.giai_thich_chu_de[x])])); } }, `Vì sao ${n} câu?`);
      return h('tr', {}, h('td', {}, h('b', {}, tenCD(x)), h('div', { class: 'nho ' + (co === 'L12' ? 'tang' : 'giam') }, co === 'L12' ? 'Đang yếu, tăng câu' : co === 'L13' ? 'Đã vững, bớt câu' : '', tr !== undefined && tr !== n ? h('span', { class: 'nhat', style: 'font-weight:400' }, `${co === 'L12' || co === 'L13' ? '. ' : ''}Đề trước ${tr} câu`) : null)),
        h('td', {}, h('div', { class: 'day-tron' }, theo[x].map(c => goi(h('button', { class: 'tron ' + lopMuc(c.muc), 'aria-label': `Đến câu ${c.thu_tu}, mức ${c.muc}`, onclick: () => $('#c' + c.thu_tu).scrollIntoView({ behavior: 'smooth' }) }, c.thu_tu), `Câu ${c.thu_tu}, ${c.muc}, ${c.ten_kt}`))), cho), h('td', {}, nut)); }))),
    h('div', { class: 'chu-giai' }, MUC.map(([m, l]) => h('span', {}, h('i', { class: 'tron ' + l }), `${m}: ${t.thuc_te[m]} câu` + (t.thuc_te[m] !== t.yeu_cau[m] ? ` (cần ${t.yeu_cau[m]})` : ''))), h('span', {}, `Luật đã dùng: ${Object.keys(d.luat_da_dung).join(', ')}`))),
  ds);
}

/* ---------- thẻ 2: làm bài ---------- */
let nhip = null;
async function trangLamBai(id) {
  clearInterval(nhip); id = id || TT.de;
  if (!id) { dat($('#chinh'), h('div', { class: 'giay', style: 'max-width:640px' }, h('h1', {}, 'Chưa có đề để làm'), h('p', { style: 'margin:8px 0 16px' }, 'Sinh một đề trước, rồi bấm "Làm đề này".'), h('a', { class: 'nut chinh', href: '#sinh-de' }, 'Sinh đề'))); return; }
  const d = await api('/de/' + id); TT.de = d.id;
  const khoa = 'bai-' + d.id; let b = TT.bai[d.id];
  if (!b) { try { b = JSON.parse(sessionStorage.getItem(khoa)); } catch { } b ||= { tl: {}, dau: Date.now() }; TT.bai[d.id] = b; }
  const luu = () => { try { sessionStorage.setItem(khoa, JSON.stringify(b)); } catch { } };
  const oCau = {}, oPhieu = {}, oBai = {}, dh = h('div', { class: 'dong-ho' }), dem = h('p', { class: 'dam' }), vach = h('i'), chuaLam = () => d.cau.filter(c => !b.tl[c.ma]); let xem = 1, hoiNop = false;
  const den = n => $('#c' + n).scrollIntoView({ behavior: 'smooth' });
  const tiep = h('button', { class: 'nut', type: 'button', style: 'width:100%;margin-top:12px', onclick: () => { const ds = chuaLam(), c = ds.find(x => x.thu_tu > xem) || ds[0]; if (c) den(c.thu_tu); } });
  const conTrong = h('div', { class: 'con-trong', role: 'alert', hidden: true }), nop = h('button', { class: 'nut chinh', style: 'width:100%;margin-top:10px', onclick: () => { if (chuaLam().length && !hoiNop) { hoiNop = true; capPhieu(); nop.scrollIntoView({ block: 'nearest' }); return; }
    chay(nop, 'Đang chấm', async () => xong(await api(`/de/${d.id}/nop`, { tra_loi: b.tl, giay: Math.round((Date.now() - b.dau) / 1000) }))); } }, 'Nộp bài');
  const capPhieu = () => { // số câu đã làm, nút đến câu còn trống, cảnh báo khi nộp
    const ds = chuaLam(), n = d.cau.length - ds.length; dem.textContent = `Đã làm ${n}/${d.cau.length} câu`; vach.style.width = pt(n, d.cau.length) + '%';
    tiep.textContent = ds.length ? `Đến câu chưa làm (còn ${ds.length})` : 'Đã làm hết các câu'; tiep.disabled = !ds.length; if (!ds.length) hoiNop = false;
    conTrong.hidden = !hoiNop; nop.textContent = hoiNop ? 'Vẫn nộp bài' : 'Nộp bài';
    if (hoiNop) dat(conTrong, h('b', {}, `Còn ${ds.length} câu chưa làm: `), ds.slice(0, 12).map((c, k) => [k ? ', ' : '', h('button', { class: 'so', type: 'button', 'aria-label': `Đến câu ${c.thu_tu}`, onclick: () => den(c.thu_tu) }, c.thu_tu)]), ds.length > 12 ? ` và ${ds.length - 12} câu khác` : '', '. Bỏ trống tính là sai.');
  };
  const cap = c => { const x = b.tl[c.ma], o = oPhieu[c.ma]; for (const k in oCau[c.ma]) { oCau[c.ma][k].classList.toggle('to', x === k); oCau[c.ma][k].parentElement.setAttribute('aria-pressed', x === k); }
    oBai[c.ma].classList.toggle('chua', !x); o.classList.toggle('da', !!x); o.lastChild.textContent = x || ''; o.lastChild.hidden = !x; o.setAttribute('aria-label', `Câu ${c.thu_tu}, ${x ? 'đã chọn ' + x : 'chưa làm'}`); };
  const chon = (c, k) => { b.tl[c.ma] = b.tl[c.ma] === k ? null : k; luu(); cap(c); capPhieu(); };
  const xong = r => { clearInterval(nhip); delete TT.bai[d.id]; try { sessionStorage.removeItem(khoa); } catch { } return napChung().then(() => { location.hash = '#ket-qua/' + r.bai.id; }); };
  const cauE = d.cau.map(c => { oCau[c.ma] = {};
    return oBai[c.ma] = h('article', { class: 'cau', id: 'c' + c.thu_tu }, h('div', { class: 'cau-dau' }, h('b', {}, `Câu ${c.thu_tu}`)), ...thanCau(c), h('div', { class: 'lc' }, Object.entries(c.lua_chon).map(([k, t]) => h('button', { type: 'button', onclick: () => chon(c, k) }, oCau[c.ma][k] = h('span', { class: 'tron' }, k), h('span', {}, t))))); });
  const luoi = h('div', { class: 'phieu-luoi' }, d.cau.map(c => oPhieu[c.ma] = h('button', { class: 'o-cau', type: 'button', onclick: () => den(c.thu_tu) }, c.thu_tu, h('i'))));
  const mp = d.sinh_vien?.nhan ? h('div', { class: 'canh', style: 'margin-bottom:16px' }, h('p', {}, h('b', {}, d.sinh_vien.ten), ' là sinh viên mô phỏng. Có thể cho sinh viên này tự làm theo mô hình IRT, có đoán mò.'), h('button', { class: 'nut', style: 'margin-top:9px', onclick: e => chay(e.currentTarget, 'Đang làm bài', async () => xong(await api(`/de/${d.id}/mo-phong`, {}))) }, 'Cho sinh viên mô phỏng làm bài')) : null;
  dat($('#chinh'), h('div', { class: 'hai-cot phai' }, h('section', {}, mp, h('div', { class: 'giay' }, h('h1', {}, `Đề ${d.id}: ${d.cau.length} câu, mức ${d.muc}`), h('p', { class: 'nhat', style: 'margin:5px 0 8px' }, `${d.sinh_vien ? 'Người làm: ' + d.sinh_vien.ten + '. ' : 'Đề làm thử, kết quả không cộng vào năng lực của ai. '}Bỏ trống tính là sai.`), cauE)),
    h('aside', { class: 'dinh' }, h('div', { class: 'phieu' }, h('div', { class: 'hang day' }, h('h2', {}, 'Phiếu trả lời'), dh), h('div', { style: 'margin-top:6px' }, dem), h('div', { class: 'tien-do' }, vach), luoi,
      h('div', { class: 'giai-o' }, h('span', {}, h('span', { class: 'o-cau da' }), 'đã làm'), h('span', {}, h('span', { class: 'o-cau' }), 'chưa làm')), tiep, conTrong, nop))));
  d.cau.forEach(cap); capPhieu();
  const theoDoi = new IntersectionObserver(ds => { ds.forEach(e => { if (e.isIntersecting) xem = +e.target.id.slice(1); }); d.cau.forEach(c => oPhieu[c.ma].classList.toggle('xem', c.thu_tu === xem)); }, { rootMargin: '-90px 0px -65% 0px' }); cauE.forEach(e => theoDoi.observe(e));
  const tick = () => { const con = d.thoi_gian - Math.round((Date.now() - b.dau) / 1000); dh.textContent = gio(con); dh.style.color = con < 0 ? 'var(--sai)' : ''; dh.title = 'Thời gian còn lại so với thời gian ước lượng của đề'; }; tick(); nhip = setInterval(tick, 1000);
}

/* ---------- thẻ 3: kết quả ---------- */
const lopNL = { 'yếu': 'yeu', 'vững': 'vung', 'trung bình': '', 'chưa đủ dữ liệu': 'thieu' }, dauNL = { 'yếu': '▼ yếu', 'vững': '▲ vững', 'trung bình': '● trung bình', 'chưa đủ dữ liệu': 'chưa đủ dữ liệu' };
const thanh = (a, b, moc) => goi(h('div', { class: 'thanh', tabindex: 0, role: 'img', 'aria-label': `Đúng ${a}/${b} câu` }, h('i', { style: `width:${pt(a, b)}%` }), moc ? [h('u', { style: 'left:50%' }), h('u', { style: 'left:80%' })] : null), `Đúng ${a}/${b} câu, ${pt(a, b)}%`);
const veGoiY = g => h('div', { class: 'goi-y' }, h('h3', {}, `${g.ten}: đúng ${g.dung}/${g.lam} câu`),
      g.on_lai.length ? h('p', { style: 'margin-top:6px' }, 'Ôn lại ', g.on_lai.map((o, i) => [i ? '; ' : '', o.ten, o.slide.length ? h('span', { class: 'nhat' }, ` (slide ${o.slide.slice(0, 2).join('; ')})`) : null]), '.') : null,
      g.on_them.map(o => h('div', { class: 'on' }, h('p', {}, 'Ôn thêm ', h('b', {}, o.ten), `, vì "${o.lien_ket}".`), h('details', { style: 'margin-top:3px' }, h('summary', {}, 'Xem luật và khái niệm'), giaiThich({ buoc: o.buoc, them: o.khai_niem.map(k => `${k.ten}: ${k.dinh_nghia}`) })))));
async function trangKetQua(id) {
  const bai = id ? await api('/bai/' + id) : null; const sv = bai ? bai.bai.sv : TT.sv ? +TT.sv : null;
  if (bai?.bai.sv && String(bai.bai.sv) !== TT.sv) { TT.sv = String(bai.bai.sv); $('#sv').value = TT.sv; }
  const thu = bai && !sv, nl = sv ? await api('/sinh-vien/' + sv) : thu ? { ...bai.nang_luc, bai: [] } : null, khoi = [];
  if (!bai && !nl) { dat($('#chinh'), h('div', { class: 'giay', style: 'max-width:640px' }, h('h1', {}, 'Chưa chọn người làm bài'), h('p', { style: 'margin-top:8px' }, 'Chọn một sinh viên ở ô "Người làm bài" góc trên bên phải để xem năng lực và tiến bộ qua các lần thi, hoặc làm một đề để xem điểm. Lớp làm bài trên giấy thì nhập kết quả từ file Excel.'), h('a', { class: 'nut', href: '#nhap-ket-qua', style: 'margin-top:14px' }, 'Nhập kết quả từ file'))); return; }
  if (!bai) khoi.push(h('div', { class: 'hang day', style: 'margin-bottom:18px' }, h('div', { class: 'hang' }, h('h1', {}, nl.sinh_vien.ten), nhanMP(nl.sinh_vien)), h('a', { class: 'nut khong-in', href: '#nhap-ket-qua' }, 'Nhập kết quả từ file')));
  if (bai) {
    const b = bai.bai;
    khoi.push(h('div', { class: 'giay' }, h('div', { class: 'hang day', style: 'align-items:flex-start;gap:24px 40px' },
      h('div', {}, h('p', { class: 'nhat hang', style: 'gap:8px' }, h('span', {}, `Đề ${b.de}, mức ${b.muc}.` + (thu ? ' Bài làm thử.' : ' ' + nl.sinh_vien.ten)), thu ? null : nhanMP(nl.sinh_vien)), h('div', { class: 'diem' }, vn(b.diem), h('small', {}, '/10')), h('p', { style: 'margin-top:8px' }, `Đúng ${b.so_dung}/${b.so_cau} câu` + (b.thoi_gian_lam ? `, làm trong ${phut(b.thoi_gian_lam)} (ước lượng ${phut(b.thoi_gian)})` : ''))),
      h('div', { style: 'flex:1;min-width:300px;max-width:480px' }, h('h3', { style: 'margin-bottom:6px' }, 'Tỉ lệ đúng theo mức độ khó'), h('table', { class: 'nl' }, bai.theo_muc.filter(m => m.lam).map(m => h('tr', {}, h('td', { style: 'width:100px' }, m.muc), h('td', {}, thanh(m.dung, m.lam)), h('td', { style: 'white-space:nowrap' }, `${m.dung}/${m.lam}`))))),
      !thu ? h('button', { class: 'nut chinh', onclick: e => chay(e.currentTarget, 'Đang chọn câu', async () => { const d = await api('/de', { so_cau: b.so_cau, muc: b.muc, chu_de: JSON.parse(b.ds_chu_de), sv }); TT.de = d.id; location.hash = '#sinh-de/' + d.id; }) }, 'Tạo đề tiếp theo') : null)));
  }
  if (nl) {
    khoi.push(h('div', { class: 'giay' }, h('h2', {}, thu ? 'Kết quả theo chủ đề' : 'Năng lực theo chủ đề'), thu ? h('p', { class: 'canh', style: 'margin:10px 0' }, 'Bài làm thử nên chỉ tính trên riêng bài này và không cộng dồn. Muốn đề sau tự tăng câu ở phần yếu và xem được tiến bộ, chọn người làm bài ở góc trên bên phải trước khi sinh đề.') : null, h('p', { class: 'nhat nho', style: 'margin:4px 0 14px' }, thu ? '' : 'Cộng dồn qua các lần thi. ', 'Vạch đứt là mốc 50% và 80%: dưới 50% là yếu, từ 80% là vững, cần ít nhất 3 câu để đánh giá.'),
      h('table', { class: 'nl' }, h('tr', {}, ['Chủ đề', 'Tỉ lệ đúng', 'Đúng', 'Đánh giá', thu ? null : 'Tác động đến đề sau'].filter(Boolean).map(t => h('th', {}, t))), nl.chu_de.map(c => h('tr', {}, h('td', {}, h('b', {}, `${c.ma} ${c.ten}`)), h('td', { style: 'width:30%' }, c.lam ? thanh(c.dung, c.lam, true) : null), h('td', { style: 'white-space:nowrap' }, `${c.dung}/${c.lam}`), h('td', { class: 'muc-nl ' + lopNL[c.nang_luc] }, goi(h('span', { tabindex: 0 }, dauNL[c.nang_luc]), c.buoc.length ? c.buoc.map(x => x.ma + ': ' + x.cau).join(' ') : 'Chưa làm câu nào')),
        thu ? null : h('td', { class: 'nho' }, c.tac_dong.length ? [h('b', {}, c.tac_dong[0].ma + ' '), c.nang_luc === 'yếu' ? 'tăng câu, ưu tiên câu dễ' : 'bớt câu, ưu tiên câu khó'] : h('span', { class: 'nhat' }, 'giữ nguyên'))))),
      h('details', { style: 'margin-top:14px' }, h('summary', {}, 'Xem theo từng kiến thức'), h('table', { class: 'nl', style: 'margin-top:12px' }, nl.chu_de.flatMap(c => c.kien_thuc).map(k => h('tr', {}, h('td', {}, `${k.ma} ${k.ten}`), h('td', { style: 'width:30%' }, thanh(k.dung, k.lam, true)), h('td', {}, `${k.dung}/${k.lam}`), h('td', { class: 'muc-nl ' + lopNL[k.nang_luc] }, dauNL[k.nang_luc])))))));
    if (nl.bai.length) khoi.push(h('div', { class: 'giay' }, h('h2', {}, 'Điểm qua các lần thi'), h('p', { class: 'nhat nho', style: 'margin-top:4px' }, 'Đề sau có nhiều câu ở phần đang yếu hơn, nên điểm có thể giảm dù năng lực không đổi. Xem tiến bộ theo từng chủ đề ở bảng trên.'), bieuDo(nl.bai, id), h('details', {}, h('summary', {}, 'Xem dạng bảng'), h('table', { class: 'bang', style: 'margin-top:12px' }, h('tr', {}, ['Lần', 'Đề', 'Mức', 'Đúng', 'Điểm', 'Nộp lúc'].map(t => h('th', {}, t))), nl.bai.map((b, i) => h('tr', {}, h('td', {}, i + 1), h('td', {}, h('a', { href: '#ket-qua/' + b.id }, 'Đề ' + b.de)), h('td', {}, b.muc), h('td', {}, `${b.so_dung}/${b.so_cau}`), h('td', {}, vn(b.diem)), h('td', {}, b.nop_luc)))))));
    const cdYeu = new Set(nl.goi_y.map(g => g.ma).filter(m => m.startsWith('CD'))), phuGY = nl.goi_y.filter(g => g.ma.startsWith('KT') && cdYeu.has('CD' + g.ma[2])), chinhGY = nl.goi_y.filter(g => !phuGY.includes(g));
    khoi.push(h('div', { class: 'giay' }, h('h2', {}, 'Gợi ý ôn tập'), nl.goi_y.length ? [h('p', { class: 'nhat nho', style: 'margin:4px 0 8px' }, 'Dựa trên luật L19 và quan hệ giữa các kiến thức.'), chinhGY.map(veGoiY), phuGY.length ? h('details', { style: 'border-top:1px solid var(--ke);padding-top:14px' }, h('summary', {}, `Xem ${phuGY.length} kiến thức yếu nằm trong các chủ đề trên`), phuGY.map(veGoiY)) : null] : h('p', { style: 'margin-top:6px' }, thu || nl.bai.length ? 'Chưa có chủ đề hay kiến thức nào ở mức yếu.' : 'Chưa có bài làm nào. Sinh một đề cho sinh viên này rồi làm bài.')));
  }
  if (bai) {
    let chiSai = bai.bai.so_dung < bai.bai.so_cau; const o = h('div', { class: 'giay' });
    const ve = () => { const ds = bai.cau.filter(c => !chiSai || !c.dung); dat(o, h('div', { class: 'hang day' }, h('h2', {}, chiSai ? `Các câu làm sai (${ds.length})` : 'Tất cả các câu'), h('button', { class: 'nut', onclick: () => { chiSai = !chiSai; ve(); } }, chiSai ? 'Xem tất cả các câu' : 'Chỉ xem câu sai')),
      ds.map(c => h('article', { class: 'cau' }, h('div', { class: 'cau-dau' }, h('b', {}, `Câu ${c.thu_tu}`), h('span', { class: 'the-nho ' + (c.dung ? 'dat' : 'kd') }, c.dung ? '✓ đúng' : c.tra_loi ? '✗ sai' : 'bỏ trống'), h('span', {}, c.muc), h('span', {}, c.ten_kt)), ...thanCau(c), dapAn(c, c.tra_loi || null), loiGiai(c)))); }; ve(); khoi.push(o);
  }
  dat($('#chinh'), ...khoi);
}
/* ---------- nhập kết quả làm bài trên giấy ---------- */
async function trangNhap(id) {
  const ds = await api('/de'); id = String(id || TT.de || ds[0]?.id || '');
  if (!ds.length) { dat($('#chinh'), h('div', { class: 'giay', style: 'max-width:640px' }, h('h1', {}, 'Chưa có đề nào'), h('p', { style: 'margin:8px 0 16px' }, 'Sinh một đề trước, in ra cho lớp làm, rồi quay lại đây để nhập kết quả.'), h('a', { class: 'nut chinh', href: '#sinh-de' }, 'Sinh đề'))); return; }
  if (!ds.some(d => String(d.id) === id)) id = String(ds[0].id);
  const kq = h('div', { 'aria-live': 'polite' }), mau = h('a', { class: 'nut', download: '' }), chon = h('select', { class: 'o-chon', id: 'n-de', onchange: () => { id = chon.value; capDe(); if (tep) xem(); } }, ds.map(d => h('option', { value: d.id, selected: String(d.id) === id }, `Đề ${d.id}: ${d.so_cau} câu, mức ${d.muc}` + (d.sinh_vien ? `, ra cho ${d.sinh_vien}` : ''))));
  const capDe = () => { mau.href = `/api/de/${id}/mau-ket-qua.xlsx`; mau.textContent = `Tải file mẫu của đề ${id}`; }; capDe();
  const tenTep = h('span', { class: 'nhat' }, 'Chưa chọn file');
  let tep = null, lan = 0;   // nội dung file đọc một lần lúc chọn, dùng cho cả xem trước và lưu
  const gui = async luu => { let r; try { r = await fetch(`/api/de/${id}/nhap-ket-qua?luu=${luu}`, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: tep.nd }); } catch { throw Error('Không kết nối được với máy chủ. Kiểm tra cửa sổ chay-demo.bat còn mở không.'); } const d = await r.json().catch(() => ({})); if (!r.ok) throw Error(typeof d.detail === 'string' ? d.detail : 'Máy chủ không đọc được file này.'); return d; };
  const o = h('input', { type: 'file', id: 'n-file', accept: '.xlsx,.csv', onclick: () => { o.value = ''; }, onchange: async () => {
    const f = o.files[0]; if (!f) return; tep = null; dat(kq); tenTep.textContent = f.name;
    if (f.size > 5 * 1024 * 1024) { veLoi('File lớn hơn 5 MB.'); return; }
    try { tep = { ten: f.name, nd: await f.arrayBuffer() }; } catch { veLoi('Không mở được file. Đóng file trong Excel rồi chọn lại.'); return; }
    await xem(); } });
  const veLoi = c => dat(kq, h('div', { class: 'giay' }, h('h2', {}, 'Chưa nhập được file này'), h('div', { class: 'loi-lon' }, c)));
  const xem = async () => { const l = ++lan; try { const r = await gui(false); if (l === lan) veXem(r); } catch (e) { if (l === lan) veLoi(e.message); } };
  const veXem = r => {
    const loi = r.dong.filter(d => d.loi.length), nut = h('button', { class: 'nut chinh', disabled: !!r.so_loi || !r.so_luu, onclick: () => chay(nut, 'Đang chấm và lưu', async () => { const x = await gui(true); lan++; tep = null; o.value = ''; tenTep.textContent = 'Chưa chọn file'; await napChung(); veXong(x); }) }, `Chấm và lưu ${r.so_luu} bài`);
    const T = { 'cũ': ['dat', 'đã có trong hệ thống'], 'mới': ['llm', 'sinh viên mới'], 'đã có': ['cho', 'đã có kết quả, bỏ qua'], 'lỗi': ['kd', 'có lỗi'] };
    dat(kq, h('div', { class: 'giay' }, h('div', { class: 'hang day' }, h('div', {}, h('h2', {}, `Xem trước: ${r.dong.length} sinh viên, đề ${r.de}`), h('p', { class: 'nhat nho', style: 'margin-top:3px' }, tep.ten + '. Chưa lưu gì.' + (r.bo_cot.length ? ` Bỏ qua cột: ${r.bo_cot.join(', ')}.` : ''))), nut),
      loi.length ? h('div', { class: 'loi-lon' }, h('b', {}, `${loi.length} dòng có lỗi. Sửa trong file rồi chọn lại, chưa bài nào được lưu.`), h('ul', { class: 'ds-loi' }, loi.slice(0, 12).map(d => h('li', {}, h('b', {}, `Dòng ${d.dong}${d.ten ? ', ' + d.ten : ''}: `), d.loi.slice(0, 4).join(' ') + (d.loi.length > 4 ? ` Và ${d.loi.length - 4} lỗi khác.` : ''))), loi.length > 12 ? h('li', {}, `Và ${loi.length - 12} dòng khác.`) : null)) : null,
      !r.so_loi && !r.so_luu ? h('p', { class: 'canh' }, 'Mọi sinh viên trong file đều đã có kết quả của đề này nên không có gì để lưu.') : null,
      h('table', { class: 'bang', style: 'margin-top:14px' }, h('tr', {}, ['Dòng', 'Sinh viên', 'Trạng thái', 'Bỏ trống', 'Đúng', 'Điểm'].map(t => h('th', {}, t))), r.dong.map(d => h('tr', { class: d.loi.length ? 'co-loi' : d.trang_thai === 'đã có' ? 'bo-qua' : '' }, h('td', {}, d.dong), h('td', {}, d.ten || '(chưa có tên)'), h('td', {}, h('span', { class: 'the-nho ' + T[d.trang_thai][0] }, T[d.trang_thai][1])), h('td', {}, d.trong ? `${d.trong} câu` : ''), h('td', {}, d.loi.length ? '' : `${d.dung}/${r.so_cau}`), h('td', {}, d.loi.length ? '' : vn(d.diem))))))); };
  const veXong = x => { const tb = x.xong.reduce((a, b) => a + b.diem, 0) / x.xong.length;
    dat(kq, h('div', { class: 'giay' }, h('h2', {}, `Đã chấm và lưu ${x.xong.length} bài của đề ${x.de}`), h('p', { style: 'margin:6px 0 14px' }, `Điểm trung bình ${vn(tb)}. Kết quả đã cộng vào năng lực của từng sinh viên.` + (x.bo_qua.length ? ` Bỏ qua ${x.bo_qua.length} sinh viên đã có kết quả từ trước.` : '')),
      h('table', { class: 'bang' }, h('tr', {}, ['Sinh viên', 'Đúng', 'Điểm', 'Kết quả'].map(t => h('th', {}, t))), x.xong.map(b => h('tr', {}, h('td', {}, b.ten), h('td', {}, `${b.dung}/${b.so_cau}`), h('td', {}, vn(b.diem)), h('td', {}, h('a', { href: '#ket-qua/' + b.bai }, 'Xem nhận xét và gợi ý ôn')))))));
    bao(`Đã lưu ${x.xong.length} bài.`); };
  dat($('#chinh'), h('h1', { style: 'margin-bottom:6px' }, 'Nhập kết quả từ file'), h('p', { class: 'nhat', style: 'margin-bottom:18px' }, 'Dùng khi lớp làm bài trên giấy. Hệ thống tự chấm, cộng vào năng lực và đưa ra gợi ý ôn tập cho từng sinh viên.'),
    h('div', { class: 'giay' }, h('div', { class: 'buoc3', style: 'margin:0' },
      h('div', {}, h('h3', {}, h('label', { for: 'n-de' }, '1. Chọn đề')), chon),
      h('div', {}, h('h3', {}, '2. Điền file mẫu'), mau, h('p', { style: 'margin-top:8px' }, 'Mỗi dòng một sinh viên, mỗi cột Câu ghi lựa chọn đã tô. Để trống là bỏ câu, tính là sai.')),
      h('div', {}, h('h3', {}, '3. Chọn file đã điền'), h('div', { class: 'hang chon-file' }, o, h('label', { class: 'nut', for: 'n-file' }, 'Chọn file'), tenTep), h('p', { style: 'margin-top:8px' }, 'Nhận .xlsx và .csv. Xem trước rồi mới lưu.')))), h('div', { style: 'margin-top:18px' }, kq));
}
function bieuDo(ds, dang) { // đường điểm một chuỗi, trục 0 đến 10
  const W = 860, H = 220, L = 34, R = 24, T = 20, B = 30, x = i => ds.length === 1 ? W / 2 : L + 20 + i * (W - L - R - 40) / (ds.length - 1), y = v => T + (10 - v) * (H - T - B) / 10;
  const g = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'do-thi', style: 'width:100%;max-width:900px;display:block;margin:12px 0', role: 'img', 'aria-label': 'Điểm qua các lần thi: ' + ds.map(b => vn(b.diem)).join(', ') });
  for (const v of [0, 5, 10]) g.append(s('line', { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: '#dce3ef' }), s('text', { x: L - 8, y: y(v) + 5, 'text-anchor': 'end', style: 'fill:#55617a' }, String(v)));
  if (ds.length > 1) g.append(s('polyline', { points: ds.map((b, i) => `${x(i)},${y(b.diem)}`).join(' '), fill: 'none', stroke: '#2350c8', 'stroke-width': 2 }));
  ds.forEach((b, i) => { const chon = String(b.id) === String(dang); const c = s('g', { tabindex: 0, style: 'cursor:pointer', onclick: () => location.hash = '#ket-qua/' + b.id, onkeydown: e => e.key === 'Enter' && (location.hash = '#ket-qua/' + b.id) }, s('circle', { cx: x(i), cy: y(b.diem), r: 16, fill: 'transparent' }), s('circle', { cx: x(i), cy: y(b.diem), r: chon ? 7 : 5, fill: '#2350c8', stroke: '#fff', 'stroke-width': 2 }));
    g.append(goi(c, `Lần ${i + 1}: ${vn(b.diem)} điểm, đúng ${b.so_dung}/${b.so_cau}, đề mức ${b.muc}`));
    if (ds.length <= 8 || i === ds.length - 1 || i === 0) g.append(s('text', { x: x(i), y: y(b.diem) + (b.diem > 9 ? 24 : -13), 'text-anchor': 'middle', style: 'font-weight:700;paint-order:stroke;stroke:#fff;stroke-width:5px' }, vn(b.diem)));
    if (ds.length <= 14 || !(i % 2)) g.append(s('text', { x: x(i), y: H - 6, 'text-anchor': 'middle', style: 'fill:#55617a' }, 'Lần ' + (i + 1))); });
  return g;
}

/* ---------- thẻ 4: duyệt câu ---------- */
const FD = { chu_de: 'CD1', muc: 'trung bình', so_cau: 5, kieu: '' };
const theBuoc = t => h('span', { class: 'the-nho ' + ({ 'đạt': 'dat', 'không đạt': 'kd', 'trùng': 'kd', 'nghi trùng': 'cho' }[t] || 'cho') }, { 'đạt': '✓ đạt', 'không đạt': '✗ không đạt', 'trùng': '✗ trùng', 'nghi trùng': 'cần so lại' }[t] || 'chưa kiểm tra');
async function trangDuyet() {
  const r = await api('/llm/cau'); if (!location.hash.startsWith('#duyet-cau')) return;   // đã sang trang khác trong lúc chờ LLM
  CH.cho_duyet = r.cau.length; veThe('duyet-cau');
  const kn = h('div'), cd = CH.chu_de.filter(c => c.dem), muc = h('select', { class: 'o-chon', id: 'd-muc', onchange: () => { FD.muc = muc.value; veKieu(); } }), kieu = h('select', { class: 'o-chon', id: 'd-kieu', onchange: () => FD.kieu = kieu.value }), oKieu = h('fieldset', {}, h('label', { class: 'nhan', for: 'd-kieu' }, 'Kiểu bài'), kieu);
  const veKieu = () => { const ds = r.kieu.filter(k => k.cd === FD.chu_de); oKieu.hidden = FD.muc !== 'khó'; if (!ds.some(k => k.ma === FD.kieu && k.so < r.gioi_han_kieu)) FD.kieu = ''; dat(kieu, h('option', { value: '' }, 'Mỗi câu một kiểu, ưu tiên kiểu còn ít'), ds.map(k => h('option', { value: k.ma, disabled: k.so >= r.gioi_han_kieu }, `${k.ten} (${k.so}/${r.gioi_han_kieu} câu)`))); kieu.value = FD.kieu; };
  const veMuc = () => { const kho = ['CD5', 'CD8'].includes(FD.chu_de); if (!kho && FD.muc === 'khó') FD.muc = 'trung bình'; dat(muc, ...['dễ', 'trung bình', 'khó'].map(m => h('option', { value: m, disabled: m === 'khó' && !kho }, m === 'khó' && !kho ? 'khó (chỉ có ở CD5, CD8)' : m))); muc.value = FD.muc; veKieu(); }; veMuc();
  const nut = h('button', { class: 'nut chinh', style: 'width:100%;padding:10px' }, 'Sinh câu');
  const form = h('form', { class: 'giay dinh', onsubmit: e => { e.preventDefault(); chay(nut, 'Đang sinh, có thể mất 1 phút', async () => {
    const k = await api('/llm/sinh', { chu_de: FD.chu_de, muc: FD.muc, so_cau: FD.kieu && FD.muc === 'khó' ? 1 : FD.so_cau, kieu: FD.kieu || null });
    if (k.moi.length) { dat(nut, h('span', { class: 'quay' }), `Đang kiểm tra ${k.moi.length} câu`); const t = await api('/llm/kiem-tra', { ma: k.moi }); if (t.loi) bao(t.loi, true); }
    bao(`${k.mo_hinh} sinh được ${k.moi.length} câu` + (k.bo.length ? `, bỏ ${k.bo.length} câu sai định dạng (${[...new Set(k.bo)].join('; ')})` : '') + '. ' + k.ghi_chu); await trangDuyet(); }); } },
    h('h1', { style: 'margin-bottom:16px' }, 'Sinh câu mới'), h('fieldset', {}, h('label', { class: 'nhan', for: 'd-cd' }, 'Chủ đề'), h('select', { class: 'o-chon', id: 'd-cd', onchange: e => { FD.chu_de = e.target.value; veMuc(); } }, cd.map(c => h('option', { value: c.ma, selected: c.ma === FD.chu_de }, `${c.ma} ${c.ten}`)))),
    h('fieldset', {}, h('label', { class: 'nhan', for: 'd-muc' }, 'Mức độ khó'), muc), oKieu, h('fieldset', {}, h('label', { class: 'nhan', for: 'd-n' }, 'Số câu mỗi lượt'), h('input', { type: 'number', id: 'd-n', min: 1, max: 8, value: FD.so_cau, oninput: e => FD.so_cau = +e.target.value })), nut,
    h('div', { style: 'margin-top:20px;border-top:1px solid var(--ke);padding-top:14px' }, h('button', { class: 'nut', type: 'button', onclick: e => chay(e.currentTarget, 'Đang thử', async () => { const k = await api('/llm/ket-noi'); dat(kn, ...k.map(x => h('p', { class: 'nho', style: 'margin-top:9px' }, h('span', { class: 'the-nho ' + (x.duoc ? 'dat' : 'kd') }, (x.duoc ? '✓ ' : '✗ ') + x.ten), ' ', x.cau))); }) }, 'Thử kết nối'), kn),
    r.nhat_ky.length ? h('details', { style: 'margin-top:16px' }, h('summary', {}, 'Các lần gọi gần đây'), r.nhat_ky.map(n => h('p', { class: 'nho nhat', style: 'margin-top:6px' }, `${n.luc.slice(11, 16)} ${n.mo_hinh}: ${n.ket_qua}, ${vn(n.giay, 1)} giây`))) : null);
  const d = r.dem['đạt'] || 0, b = r.dem['loại'] || 0;
  dat($('#chinh'), h('div', { class: 'hai-cot' }, form, h('section', {}, h('div', { class: 'giay' }, h('div', { class: 'hang day' }, h('div', {}, h('h2', {}, r.cau.length ? `${r.cau.length} câu chờ duyệt` : 'Không có câu nào chờ duyệt'), h('p', { class: 'nhat nho', style: 'margin-top:3px' }, `Đã duyệt ${d} câu, đã loại ${b} câu. Câu thiếu bước nào thì luật L18 và L04 giữ ngoài đề thi.`)), h('div', { class: 'hang' }, d ? h('a', { class: 'nut', href: '/api/llm/xuat.csv' }, 'Tải câu đã duyệt (CSV)') : null))), r.cau.map(theCau),
    r.da_duyet.length ? h('details', { class: 'giay', open: !r.cau.length }, h('summary', {}, `Xem ${r.da_duyet.length} câu đã duyệt`), r.da_duyet.map(q => h('div', { class: 'goi-y' }, h('div', { class: 'cau-dau' }, h('b', {}, q.ma), h('span', {}, `${q.muc}, độ khó ${vn(q.do_kho, 3)}`), h('span', {}, q.ten_kt), h('span', {}, 'Slide ' + q.slide), h('span', {}, q.nguoi_duyet)), h('div', { class: 'de-bai' }, q.noi_dung),
      h('button', { class: 'nut', style: 'margin-top:8px', onclick: e => chay(e.currentTarget, 'Đang kiểm tra lại', async () => { const t = await api(`/llm/${q.ma}/tra-lai`, {}); if (t.loi) bao(t.loi, true); TRI = null; await napChung(); await trangDuyet(); }) }, 'Đưa về chờ duyệt')))) : null)));
}
function theCau(c) {
  const k = c.kiem_tra, g = k.trung?.gan || [], v = {}, tc = [c.muc_nhan_thuc, c.so_buoc_tinh, c.so_khai_niem, c.co_code_hinh]; let sua = false;
  const lamLai = async () => { const t = await api('/llm/kiem-tra', { ma: [c.ma] }); if (t.loi) bao(t.loi, true); await trangDuyet(); };
  const o = h('article', { class: 'giay' }), xacNhan = h('input', { type: 'checkbox', id: 'kt-' + c.ma, style: 'width:17px;height:17px;vertical-align:-3px' });
  const nhom = h('select', { class: 'o-chon', style: 'width:auto', 'aria-label': 'Nhóm tương đương' }, h('option', { value: '?' }, 'Chọn nhóm tương đương'), h('option', { value: '', selected: k.trung?.nhom === '' }, 'Ý mới, chưa câu nào hỏi'), g.map(x => h('option', { value: x.ma, selected: k.trung?.nhom === x.ma }, `Cùng ý với ${x.ma}`)));
  const tieu = [['Mức nhận thức', [[1, '1 nhớ'], [2, '2 hiểu'], [3, '3 vận dụng'], [4, '4 phân tích']]], ['Số bước tính', [[0, '0'], [1, '1 đến 2'], [3, 'từ 3']]], ['Số khái niệm', [[1, '1'], [2, '2'], [3, 'từ 3']]], ['Code hoặc hình', [[0, 'không'], [1, 'có']]]];
  const gan = (ds, x) => ds.reduce((a, b) => b[0] <= x ? b : a)[0], chon = tieu.map(([t, ds], i) => h('select', { class: 'o-chon', onchange: () => capTC() }, ds.map(([m, n]) => h('option', { value: m, selected: gan(ds, tc[i]) === m }, n))));
  const capTC = async () => { try { await api(`/llm/${c.ma}/sua`, { tieu_chi: chon.map(e => +e.value) }); await trangDuyet(); $('#q-' + c.ma)?.scrollIntoView(); } catch (e) { bao(e.message, true); } };
  o.id = 'q-' + c.ma; o.style.scrollMarginTop = '78px';
  const than = h('div'), duoi = h('div'), veThan = () => {
    duoi.hidden = sua;   // đang sửa thì ẩn phần duyệt, để không duyệt nhầm khi chưa lưu
    if (!sua) { dat(than, ...thanCau(c).filter(Boolean), dapAn(c), loiGiai(c)); return; }
    v.noi_dung = h('textarea', { value: c.noi_dung }); v.du_lieu_kem = h('textarea', { value: c.du_lieu_kem || '' }); v.lc = Object.entries(c.lua_chon).map(([m, t]) => [m, h('input', { type: 'text', value: t, 'aria-label': 'Lựa chọn ' + m })]); v.dap_an = h('select', { class: 'o-chon', style: 'width:auto' }, Object.keys(c.lua_chon).map(m => h('option', { selected: m === c.dap_an }, m))); v.loi_giai = h('textarea', { value: c.loi_giai }); v.slide = h('input', { type: 'text', value: c.slide });
    dat(than, h('form', { onsubmit: async e => { e.preventDefault(); try { const r = await api(`/llm/${c.ma}/sua`, { noi_dung: v.noi_dung.value.trim(), du_lieu_kem: v.du_lieu_kem.value.trim(), lua_chon: Object.fromEntries(v.lc.map(([m, i]) => [m, i.value.trim()])), dap_an: v.dap_an.value, loi_giai: v.loi_giai.value.trim(), slide: v.slide.value.trim() }); let t = null; if (r.can_kiem_tra) t = await api('/llm/kiem-tra', { ma: [c.ma] }); bao(t?.loi || (r.can_kiem_tra ? 'Đã lưu và kiểm tra lại đáp án, trùng lặp. Xem kết quả rồi bấm "Duyệt câu".' : 'Đã lưu, nội dung không đổi.'), !!t?.loi); await trangDuyet(); $('#q-' + c.ma)?.scrollIntoView(); } catch (x) { bao(x.message, true); } } },
      [['Nội dung', v.noi_dung], ['Dữ liệu kèm (code, bảng, chuỗi)', v.du_lieu_kem]].map(([t, e]) => h('label', { style: 'display:block;margin-top:10px' }, h('b', {}, t), e)), v.lc.map(([m, e]) => h('div', { class: 'hang', style: 'flex-wrap:nowrap;margin-top:7px' }, h('span', { class: 'tron' }, m), e)), h('label', { style: 'display:block;margin-top:10px' }, h('b', {}, 'Đáp án '), v.dap_an), h('label', { style: 'display:block;margin-top:10px' }, h('b', {}, 'Lời giải'), v.loi_giai), h('label', { style: 'display:block;margin-top:10px' }, h('b', {}, 'Trang slide'), v.slide), h('div', { class: 'hang', style: 'margin-top:12px' }, h('button', { class: 'nut chinh' }, 'Lưu và kiểm tra lại'), h('button', { class: 'nut', type: 'button', onclick: () => { sua = false; veThan(); } }, 'Hủy'), h('span', { class: 'nhat nho' }, 'Lưu xong mới duyệt được.')))); };
  veThan();
  const chan = c.buoc_dap_an !== 'đạt' || ['chưa', 'trùng'].includes(c.buoc_trung);
  ghep(o, h('div', { class: 'cau-dau' }, h('b', {}, c.ma), h('span', { class: 'the-nho llm' }, k.mo_hinh || 'LLM'), h('span', { class: 'hang', style: 'gap:6px' }, h('span', { class: 'tron ' + lopMuc(c.muc), style: 'width:15px;height:15px' }), `${c.muc}, độ khó ${vn(c.do_kho, 3)}`), h('span', {}, c.ten_kt)),
    c.muc_yeu_cau && c.muc !== c.muc_yeu_cau ? h('div', { class: 'canh', style: 'margin:0 0 10px' }, `Yêu cầu câu ${c.muc_yeu_cau}, nhưng theo 4 tiêu chí thì đây là câu ${c.muc}.`) : null, than, c.slide_chu.length ? h('details', { style: 'margin-top:10px' }, h('summary', {}, `Đọc chữ của slide ${c.slide}`), c.slide_chu.map(x => h('pre', { class: 'ma-code', style: 'white-space:pre-wrap;font-family:inherit' }, h('b', {}, x.trang + '\n'), x.chu))) : h('div', { class: 'canh' }, `"${c.slide || 'Trống'}" không phải trang slide có thật. Sửa ô Trang slide, ví dụ C2 tr.37.`),
    duoi);
  ghep(duoi,
    h('div', { class: 'tieu-chi' }, tieu.map(([t], i) => h('label', {}, t, chon[i])), h('label', {}, 'Độ khó tính ra', h('input', { type: 'text', value: vn(c.do_kho, 3), disabled: true }))), k.ly_do ? h('p', { class: 'nho nhat' }, 'AI đề xuất vì: ' + k.ly_do) : null,
    h('div', { class: 'buoc3' }, h('div', {}, h('h3', {}, 'Kiểm tra đáp án', theBuoc(c.buoc_dap_an)), k.dap_an ? k.dap_an.cau : 'Chưa chạy.', k.dap_an?.cung_ben ? h('p', { class: 'nhat' }, 'Lưu ý: bên giải lại trùng với bên đã sinh câu.') : null,
        k.dap_an?.nhan_thuc && k.dap_an.nhan_thuc < c.muc_nhan_thuc ? h('p', { class: 'loi-lon', style: 'padding:6px 10px' }, `Bên giải lại chấm mức nhận thức là ${k.dap_an.nhan_thuc}, thấp hơn mức ${c.muc_nhan_thuc} đang ghi. Xem lại tiêu chí.`) : null,
        k.dap_an_truoc?.length ? h('p', { class: 'nhat' }, `Đã kiểm tra ${k.dap_an_truoc.length + 1} lần, ${[...k.dap_an_truoc, k.dap_an].filter(x => x.dat).length} lần đạt. Kết quả tính theo đa số.`) : null,
        k.dap_an?.sua_duoc ? h('button', { class: 'nut', style: 'margin-top:8px', onclick: e => chay(e.currentTarget, 'Đang sửa', async () => { await api(`/llm/${c.ma}/sua-theo-ham`, {}); await trangDuyet(); }) }, 'Sửa đáp án và lời giải theo hàm') : null),
      h('div', {}, h('h3', {}, 'Kiểm tra trùng lặp', theBuoc(c.buoc_trung)), g.length ? [k.trung.kieu ? h('p', { class: 'dam' }, k.trung.kieu) : null, 'Ba câu gần nhất, tự so xem có cùng ý không:', g.map(x => h('p', { style: 'margin-top:7px' }, h('b', {}, `${x.ma} (${vn(x.diem * 100, 0)}%) `), x.noi_dung.slice(0, 130)))] : 'Chưa chạy.', c.buoc_trung === 'nghi trùng' ? h('label', { style: 'display:block;margin-top:9px' }, xacNhan, k.trung?.kieu ? ' Tôi đồng ý giữ thêm một câu cùng kiểu' : ' Tôi đã so, không trùng') : null),
      h('div', {}, h('h3', {}, 'Người duyệt', h('span', { class: 'the-nho cho' }, 'chưa duyệt')), `${CH.ky_su} đọc câu, đáp án, lời giải và 4 tiêu chí, rồi duyệt hoặc loại.`)),
    h('div', { class: 'hang' }, goi(h('button', { class: 'nut chinh', disabled: chan, onclick: async () => { try { await api(`/llm/${c.ma}/duyet`, { khong_trung: xacNhan.checked, nhom: nhom.value === '?' ? null : nhom.value }); TRI = null; await napChung(); bao(`Đã duyệt ${c.ma}. Câu này vào được đề thi từ bây giờ.`); await trangDuyet(); } catch (e) { bao(e.message, true); } } }, 'Duyệt câu'), chan ? 'Phải qua hai bước kiểm tra trước' : 'Đưa câu vào ngân hàng câu hỏi'), nhom, h('button', { class: 'nut', onclick: () => { sua = true; veThan(); } }, 'Sửa nội dung'), h('button', { class: 'nut', onclick: e => chay(e.currentTarget, 'Đang kiểm tra', lamLai) }, 'Kiểm tra lại'), h('button', { class: 'nut', style: 'border-color:var(--sai);color:var(--sai)', onclick: async () => { await api(`/llm/${c.ma}/loai`, {}); bao(`Đã loại ${c.ma}.`); await trangDuyet(); } }, 'Loại câu')));
  return o;
}

/* ---------- thẻ 5: tri thức và luật ---------- */
let TRI = null;
async function trangTriThuc(con, ma) {
  TRI ||= await api('/tri-thuc'); TT.con = con || TT.con; const than = h('div');
  const ds = [['luat', 'Luật suy diễn'], ['khai-niem', 'Khái niệm và quan hệ'], ['cau-hoi', 'Ngân hàng câu hỏi'], ['kiem-tra', 'Kiểm tra tập luật']];
  dat($('#chinh'), h('h1', {}, 'Cơ sở tri thức'), h('p', { style: 'margin:6px 0 20px;max-width:95ch' }, `Mô hình (C, H, R, Funcs, Rules): ${TRI.khai_niem.length} khái niệm trong ${TRI.kien_thuc.length} kiến thức, ${TRI.quan_he.length} liên kết thuộc 8 loại quan hệ, 15 hàm chuyên môn và ${TRI.luat.length} luật. Ngân hàng có ${TRI.dem.cau} câu nhóm đã duyệt, trong đó ${TRI.dem.vao_de} câu vào được đề thi.`),
    h('div', { class: 'con', role: 'tablist' }, ds.map(([m, t]) => h('button', { role: 'tab', 'aria-selected': String(m === TT.con), onclick: () => location.hash = '#tri-thuc/' + m }, t))), than);
  if (TT.con === 'luat') {
    const N = { A: 'Nhóm A: phân loại độ khó', B: 'Nhóm B: điều kiện vào đề', C: 'Nhóm C: đánh giá năng lực', D: 'Nhóm D: lập cơ cấu đề', E: 'Nhóm E: chọn từng câu', F: 'Nhóm F: câu do LLM sinh và gợi ý ôn tập' }, nh = r => r.ma === 'L18' ? 'F' : r.nhom[0], p = TRI.tham_so;
    ghep(than, h('p', { class: 'nhat', style: 'margin-bottom:12px' }, `Tham số: θ_khó = ${vn(p.kho)}, θ_dễ = ${vn(p.de)}, tối thiểu ${p.so_cau_toi_thieu} câu mỗi chủ đề, tối thiểu ${p.so_cau_danh_gia} câu để đánh giá, yếu dưới ${p.yeu * 100}%, vững từ ${p.vung * 100}%. Đổi trong dulieu/luat.json, không phải sửa mã.`),
      Object.entries(N).map(([k, t]) => [h('h2', { style: 'margin:20px 0 9px' }, t), h('table', { class: 'bang' }, TRI.luat.filter(r => nh(r) === k).map(r => h('tr', {}, h('td', { style: 'width:62px;font-weight:800;color:var(--but)' }, r.ma), h('td', {}, h('div', { class: 'luat-ct' }, r.phat_bieu), h('p', { style: 'margin-top:4px' }, 'Lý do: ' + r.ly_do)))))]).flat());
  } else if (TT.con === 'khai-niem') {
    ma = ma && TRI.kien_thuc.some(k => k.ma === ma) ? ma : 'KT7.6'; const kt = TRI.kien_thuc.find(k => k.ma === ma), so = ma.slice(2), qh = TRI.quan_he.filter(q => q.kt_a.split(',').includes(so) || q.kt_b === so);
    ghep(than, h('div', { class: 'hai-cot' }, h('div', { class: 'giay kt-ds' }, TRI.chu_de.map(c => [h('h3', {}, `${c.ma} ${c.ten}`), TRI.kien_thuc.filter(k => k.chu_de === c.ma).map(k => h('button', { 'aria-current': k.ma === ma ? 'true' : null, onclick: () => location.hash = '#tri-thuc/khai-niem/' + k.ma }, `${k.ma} ${k.ten}`))])),
      h('div', {}, h('div', { class: 'giay' }, h('h2', {}, `${kt.ma} ${kt.ten}`), veDoThi(ma, qh), h('table', { class: 'bang', style: 'margin-top:14px' }, qh.length ? qh.map(q => h('tr', {}, h('td', {}, q.a, h('span', { class: 'nhat' }, ` (KT${q.kt_a.replaceAll(',', ', KT')})`)), h('td', { style: 'color:var(--but);font-weight:600;white-space:nowrap' }, q.ten), h('td', {}, q.b, h('span', { class: 'nhat' }, ` (KT${q.kt_b})`)))) : h('tr', {}, h('td', {}, 'Kiến thức này không có liên kết riêng.')))),
        h('div', { class: 'giay' }, h('h2', { style: 'margin-bottom:8px' }, 'Khái niệm'), TRI.khai_niem.filter(k => k.kien_thuc === ma).map(k => h('p', { style: 'margin-top:9px;max-width:85ch' }, h('b', {}, k.ten + '. '), k.dinh_nghia)), TRI.khai_niem.some(k => k.kien_thuc === ma) ? null : 'Kiến thức này không có khái niệm riêng.'))));
    than.querySelector('[aria-current]')?.scrollIntoView({ block: 'nearest' });
  } else if (TT.con === 'cau-hoi') {
    const tim = h('input', { type: 'search', placeholder: 'Tìm theo mã hoặc nội dung', 'aria-label': 'Tìm câu hỏi' }), cd = h('select', { class: 'o-chon', 'aria-label': 'Chủ đề' }, h('option', { value: '' }, 'Mọi chủ đề'), CH.chu_de.map(c => h('option', { value: c.ma }, `${c.ma} ${c.ten}`))), m = h('select', { class: 'o-chon', 'aria-label': 'Mức độ khó' }, h('option', { value: '' }, 'Mọi mức độ khó'), ['dễ', 'trung bình', 'khó'].map(x => h('option', {}, x))), kq = h('div');
    const tai = async () => { const r = await api('/cau-hoi?' + new URLSearchParams({ tim: tim.value, chu_de: cd.value, muc: m.value })); dat(kq, h('p', { class: 'nhat', style: 'margin:12px 0' }, `${r.tong} câu` + (r.tong > r.cau.length ? `, hiện ${r.cau.length} câu đầu` : '') + '.'), h('div', { class: 'giay' }, r.cau.map(c => h('article', { class: 'cau' }, h('div', { class: 'cau-dau' }, h('b', {}, c.ma), c.nguon === 'LLM' ? h('span', { class: 'the-nho llm' }, 'LLM') : null, c.trang_thai_cau !== 'đạt' ? h('span', { class: 'the-nho cho' }, c.trang_thai_cau) : null, c.muc ? h('span', {}, `${c.muc}, độ khó ${vn(c.do_kho, 3)}, ${c.thoi_gian} giây`) : null, h('span', {}, c.ten_kt)), h('div', { class: 'de-bai' }, c.noi_dung), h('details', { style: 'margin-top:6px' }, h('summary', {}, 'Xem đáp án'), ...thanCau(c).slice(1).filter(Boolean), dapAn(c), c.loi_giai ? loiGiai(c) : null, c.ghi_chu ? h('p', { class: 'nho nhat' }, 'Ghi chú: ' + c.ghi_chu) : null))))); };
    let cho; tim.addEventListener('input', () => { clearTimeout(cho); cho = setTimeout(tai, 250); }); cd.addEventListener('change', tai); m.addEventListener('change', tai);
    ghep(than, h('div', { style: 'display:grid;grid-template-columns:2fr 1.4fr 1fr;gap:12px' }, tim, cd, m), kq); await tai();
  } else {
    ghep(than, h('p', {}, h('span', { class: 'quay' }), 'Đang tính bao đóng của các luật')); const r = await api('/kiem-tra-luat');
    dat(than, h('p', { class: 'nhat', style: 'margin-bottom:12px' }, 'Kết quả vừa tính trên tập luật đang dùng, theo các bước ở slide chương 6.'), h('table', { class: 'bang' }, h('tr', {}, ['Kiểm tra', 'Cách làm', 'Kết quả'].map(t => h('th', {}, t))), r.map(x => h('tr', {}, h('td', { class: 'dam' }, x.ten), h('td', {}, x.cach), h('td', {}, h('span', { class: 'the-nho ' + (x.dat ? 'dat' : 'kd') }, (x.dat ? '✓ ' : '✗ ') + x.kq))))));
  }
}
function veDoThi(ma, qh) { // kiến thức đang xem ở giữa, các kiến thức có liên kết ở hai bên
  const so = ma.slice(2), m = new Map(); qh.forEach(q => { (q.kt_a.split(',').includes(so) ? [[q.kt_b, q.ten, true]] : []).concat(q.kt_b === so ? q.kt_a.split(',').map(a => [a, q.ten, false]) : []).forEach(([k, t, ra]) => { if (k !== so) { const x = m.get(k + ra) || { k, ra, t: new Set() }; x.t.add(t); m.set(k + ra, x); } }); });
  const ra = [...m.values()].filter(x => x.ra), vao = [...m.values()].filter(x => !x.ra); if (!m.size) return h('p', { class: 'nhat', style: 'margin-top:8px' }, 'Chỉ có liên kết trong nội bộ kiến thức này.');
  const ngat = (t, n) => { const d = ['']; t.split(' ').forEach(w => (d.at(-1) + ' ' + w).trim().length > n ? d.push(w) : d[d.length - 1] = (d.at(-1) + ' ' + w).trim()); return d.slice(0, 3); };
  const D = 74, n = Math.max(ra.length, vao.length, 1), H = n * D + 14, W = 900, cy = H / 2, g = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'do-thi', style: 'width:100%;margin-top:12px', role: 'img', 'aria-label': 'Quan hệ của ' + ma }, s('defs', {}, s('marker', { id: 'mt', viewBox: '0 0 8 8', refX: 7, refY: 4, markerWidth: 7, markerHeight: 7, orient: 'auto' }, s('path', { d: 'M0 0L8 4L0 8z', fill: '#2350c8' }))));
  const nut = (k, x, y, giua) => { const t = TRI.kien_thuc.find(z => z.ma === 'KT' + k), d = ngat(`KT${k} ${t?.ten || ''}`, 27), c = s('g', giua ? {} : { style: 'cursor:pointer', tabindex: 0, role: 'link', onclick: () => location.hash = '#tri-thuc/khai-niem/KT' + k, onkeydown: e => e.key === 'Enter' && (location.hash = '#tri-thuc/khai-niem/KT' + k) }, s('rect', { x: x - 104, y: y - 30, width: 208, height: 60, rx: 8, fill: giua ? '#16213a' : '#fff', stroke: giua ? '#16213a' : '#8ba3e4', 'stroke-width': 1.5 })); d.forEach((l, i) => c.append(s('text', { x, y: y + 5 + (i - (d.length - 1) / 2) * 17, 'text-anchor': 'middle', style: giua ? 'fill:#fff;font-weight:700' : '' }, l))); return c; };
  const cot = (ds, x, r) => ds.forEach((z, i) => { const y = cy + (i - (ds.length - 1) / 2) * D, x1 = r ? 556 : 212, x2 = r ? 688 : 344, a = r ? [554, cy, x - 106, y] : [x + 106, y, 346, cy]; g.append(s('line', { x1: a[0], y1: a[1], x2: a[2], y2: a[3], stroke: '#2350c8', 'stroke-width': 1.4, 'marker-end': 'url(#mt)' })); const lx = r ? a[0] + (a[2] - a[0]) * .6 : a[0] + (a[2] - a[0]) * .4, ly = r ? a[1] + (a[3] - a[1]) * .6 : a[1] + (a[3] - a[1]) * .4; g.append(s('text', { x: lx, y: ly - 6, 'text-anchor': 'middle', class: 'canh-ten', style: 'paint-order:stroke;stroke:#fff;stroke-width:5px' }, [...z.t].join(', ')), nut(z.k, x, y)); });
  cot(vao, 106, false); cot(ra, 794, true); g.append(nut(so, 450, cy, true)); return g;
}

/* ---------- vai trò: đăng nhập kỹ sư tri thức ---------- */
function oMatKhau(id, nhan, tu) { return [h('label', { class: 'nhan', for: id, style: 'margin-top:14px' }, nhan), h('input', { type: 'password', id, class: 'o-chon', autocomplete: tu, required: true, maxlength: 200 })]; }
function trangKySu(den) { // den: thẻ muốn mở sau khi đăng nhập
  const vao = async duong => { const r = await api(duong, { nguoi: $('#ks-tv').value, mat_khau: $('#ks-mk').value }); TRI = null; await napChung(); bao(`Đã vào vai trò kỹ sư tri thức (${r.ky_su}).`); den = den || 'duyet-cau'; if (location.hash === '#' + den) dieuHuong(); else location.hash = '#' + den; };
  const khung = (...c) => dat($('#chinh'), h('div', { style: 'max-width:520px' }, h('div', { class: 'giay' }, ...c)));
  if (CH.ky_su) {
    const nut = h('button', { class: 'nut' }, 'Đổi mật khẩu');
    khung(h('h1', {}, 'Kỹ sư tri thức'), h('p', { style: 'margin:8px 0 16px' }, 'Đang đăng nhập: ', h('b', {}, CH.ky_su), '. Vai trò này duyệt câu hỏi và xem tri thức, luật của hệ thống.'),
      h('button', { class: 'nut chinh', onclick: async e => chay(e.currentTarget, 'Đang thoát', async () => { await api('/vai-tro/ra', {}); TRI = null; await napChung(); bao('Đã về vai trò người dùng.'); location.hash = '#sinh-de'; }) }, 'Về vai trò người dùng'),
      h('details', { style: 'margin-top:20px' }, h('summary', {}, 'Đổi mật khẩu'), h('form', { onsubmit: e => { e.preventDefault(); chay(nut, 'Đang đổi', async () => { if ($('#ks-moi').value !== $('#ks-lai').value) throw Error('Hai lần nhập mật khẩu mới chưa giống nhau.'); await api('/vai-tro/doi', { cu: $('#ks-cu').value, moi: $('#ks-moi').value }); bao('Đã đổi mật khẩu.'); trangKySu(); }); } }, oMatKhau('ks-cu', 'Mật khẩu hiện tại', 'current-password'), oMatKhau('ks-moi', 'Mật khẩu mới, ít nhất 6 ký tự', 'new-password'), oMatKhau('ks-lai', 'Nhập lại mật khẩu mới', 'new-password'), h('div', { style: 'margin-top:16px' }, nut))));
    return;
  }
  const dau = !CH.da_dat_mat_khau, nut = h('button', { class: 'nut chinh', style: 'width:100%;padding:11px' }, dau ? 'Đặt mật khẩu và vào' : 'Đăng nhập');
  khung(h('h1', {}, 'Kỹ sư tri thức'), h('p', { style: 'margin:8px 0 4px' }, 'Vai trò này duyệt câu hỏi vào ngân hàng và xem tri thức, luật. Sinh đề, làm bài và xem kết quả thì không cần đăng nhập.'),
    dau ? h('p', { class: 'canh' }, 'Chưa có mật khẩu. Nhóm đặt mật khẩu lần đầu ở đây, lần sau dùng lại mật khẩu này.') : null,
    h('form', { onsubmit: e => { e.preventDefault(); chay(nut, 'Đang kiểm tra', async () => { if (dau && $('#ks-mk').value !== $('#ks-lai').value) throw Error('Hai lần nhập mật khẩu chưa giống nhau.'); await vao(dau ? '/vai-tro/dat' : '/vai-tro/vao'); }); } },
      h('label', { class: 'nhan', for: 'ks-tv', style: 'margin-top:14px' }, 'Thành viên'), h('select', { class: 'o-chon', id: 'ks-tv', autocomplete: 'username' }, CH.thanh_vien.map(t => h('option', { value: t }, t))),
      oMatKhau('ks-mk', dau ? 'Mật khẩu mới, ít nhất 6 ký tự' : 'Mật khẩu', dau ? 'new-password' : 'current-password'), dau ? oMatKhau('ks-lai', 'Nhập lại mật khẩu', 'new-password') : null, h('div', { style: 'margin-top:18px' }, nut)));
  $('#ks-mk').focus();
}

/* ---------- điều hướng ---------- */
let hangDoi = Promise.resolve();   // mở trang lần lượt, để trang mở trước tải chậm không vẽ đè lên trang mở sau
const dieuHuong = () => hangDoi = hangDoi.then(moTrang);
async function moTrang() {
  clearInterval(nhip); $('#chu-thich').hidden = true;
  const [the, a, b] = (location.hash.slice(1) || 'sinh-de').split('/').map(decodeURIComponent), m = [...THE.map(t => t[0]), 'nhap-ket-qua', 'ky-su'].includes(the) ? the : 'sinh-de';
  try {
    if (!CH) await napChung();
    if (CUA_KY_SU.includes(m) && !CH.ky_su) { veThe('ky-su'); trangKySu(location.hash.slice(1)); return; }
    veThe(m); await { 'sinh-de': () => trangSinhDe(a), 'lam-bai': () => trangLamBai(a), 'ket-qua': () => trangKetQua(a), 'duyet-cau': trangDuyet, 'tri-thuc': () => trangTriThuc(a, b), 'nhap-ket-qua': () => trangNhap(a), 'ky-su': () => trangKySu() }[m]();
  }
  catch (e) { dat($('#chinh'), h('div', { class: 'giay', style: 'max-width:640px' }, h('h1', {}, 'Không mở được trang này'), h('p', { style: 'margin:8px 0 16px' }, e.message), h('button', { class: 'nut chinh', onclick: () => { CH = null; dieuHuong(); } }, 'Tải lại'))); }
}
addEventListener('hashchange', () => { scrollTo(0, 0); dieuHuong(); });
dieuHuong();
