# UITTESTGEN

Hệ thống sinh đề thi trắc nghiệm và chấm điểm tự động theo năng lực. Môn áp dụng: Hệ điều hành.

Đồ án môn CS217 Các hệ cơ sở tri thức, Trường Đại học Công nghệ Thông tin, ĐHQG-HCM. Giảng viên: PGS.TS. Nguyễn Đình Hiển.

| Thành viên | MSSV |
|---|---|
| Đào Thục Linh | 24520952 |
| Trần Công Việt Hưng | 24520628 |
| Trần Gia Bảo | 23520141 |
| Tô Anh Thắng | 24521613 |

## Hệ thống làm được gì

- Sinh đề theo môn, số câu, mức độ khó và chủ đề. Đề của một sinh viên có thêm câu ở chủ đề còn yếu.
- Giải thích vì sao chọn từng câu, bằng chính các luật đã dùng.
- Chấm điểm trên web hoặc từ file Excel, CSV. Đánh giá năng lực theo chủ đề, gợi ý phần cần ôn.
- Dùng LLM (Gemini, dự phòng Groq) để đề xuất câu mới và độ khó. Câu mới phải qua kiểm tra đáp án, kiểm tra trùng lặp và người duyệt.

Phần trọng tâm là mô hình tri thức (C, H, R, Funcs, Rules) và bộ suy diễn tiến trên 19 luật. LLM không tham gia suy diễn.

## Cài đặt và chạy

Cần Python 3.12 trở lên (nhóm đã thử với 3.12). Trên Windows, khi cài Python nhớ tích ô "Add python.exe to PATH".

**Windows**

1. Bấm đúp `cai-dat.bat`. File này tạo môi trường ảo `.venv` và cài thư viện, chỉ cần chạy một lần.
2. Bấm đúp `chay-demo.bat`. Trình duyệt tự mở http://127.0.0.1:8000.
3. Đóng cửa sổ đen là tắt chương trình.

**macOS, Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Lần chạy đầu, chương trình chép `dulieu/cstt-mau.db` thành `dulieu/cstt.db`. Dữ liệu mẫu có 3 sinh viên **mô phỏng**, 13 đề và 12 bài làm. Không có dữ liệu của sinh viên thật.

### Khóa LLM (không bắt buộc)

Chỉ phần sinh câu mới và giải lại đáp án cần khóa. Không có khóa thì các phần khác vẫn chạy.

1. Chép `.env.example` thành `.env`.
2. Điền `GEMINI_API_KEY` và `GROQ_API_KEY`. Có một trong hai cũng được.
3. Tắt chương trình rồi chạy lại.

Không đưa file `.env` lên GitHub. File `.gitignore` đã chặn sẵn.

## Hai vai trò

| Vai trò | Các trang | Đăng nhập |
|---|---|---|
| Người dùng | Sinh đề, Làm bài, Kết quả | Không cần |
| Kỹ sư tri thức | Thêm Duyệt câu, Tri thức và luật | Có mật khẩu |

Mật khẩu đặt ở lần đăng nhập đầu tiên, không có mật khẩu mặc định. File `dulieu/mat-khau.json` chỉ giữ bản băm. Quên mật khẩu thì xóa file này rồi đặt lại.

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
|---|---|
| `app/suydien.py` | Bộ suy diễn tiến trên tập luật |
| `app/sinhde.py` | Thuật giải sinh đề, hàm LienQuan |
| `app/giaithich.py` | Truy ngược các bước suy diễn để giải thích |
| `app/hocvien.py` | Chấm điểm, đánh giá năng lực, gợi ý ôn tập |
| `app/ham.py` | Funcs: 15 hàm chuyên môn |
| `app/quanhe.py` | H và R: 102 liên kết, 8 loại quan hệ |
| `app/kiemluat.py` | Kiểm tra tập luật: thừa, mâu thuẫn, vòng lặp, phủ kín |
| `app/sinhcau.py`, `llm.py`, `trunglap.py`, `kieubai.py` | Sinh câu bằng LLM, ba bước kiểm tra, 15 kiểu bài |
| `app/nhapfile.py` | Nhập kết quả làm bài từ .xlsx, .csv |
| `app/vaitro.py` | Đăng nhập và phân quyền |
| `app/mophong.py` | Sinh viên mô phỏng theo mô hình IRT |
| `app/csdl.py`, `de.py`, `main.py` | CSDL SQLite, lưu đề, API (FastAPI) |
| `web/` | Giao diện, không tải gì từ mạng |
| `dulieu/luat.json` | 19 luật và các ngưỡng, sửa ngưỡng ở đây |
| `dulieu/cau-hoi.csv` | 314 câu thu thập, trong đó 262 câu nhóm đã duyệt |
| `dulieu/cau-hoi-llm.csv` | 18 câu LLM đã duyệt |
| `dulieu/cau-hoi-llm-kiem-tra.json` | Tham số hàm và kết quả kiểm tra của 18 câu trên |
| `dulieu/khai_niem.json`, `slide.json` | 100 khái niệm, chữ của slide theo trang |
| `dulieu/cstt-mau.db` | CSDL mẫu, có cả 16 câu LLM bị loại và nhật ký gọi LLM |
| `dulieu/thu-nhap-file/` | Hai file để thử chức năng nhập kết quả của đề 12, sinh viên trong file là mô phỏng |
| `danh-gia/` | Phiếu chấm độ khó và bấm giờ của 4 thành viên (mã TV1-TV4), điểm AI đề xuất |
| `kiem_thu/` | Bộ kiểm thử |

## Kiểm thử

```bash
.venv/bin/python -m pip install -r requirements-kiem-thu.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python kiem_thu/chay_tat_ca.py
```

Trên Windows thay `.venv/bin/python` bằng `.venv\Scripts\python`. Mọi bài kiểm thử chạy trên bản sao tạm, không đổi dữ liệu trong `dulieu/`.

| File | Kiểm tra |
|---|---|
| `kt_ham.py` | 38 câu tính toán: hàm tính lại, so với đáp án đã duyệt |
| `kt_luat.py` | Tập luật: thừa, mâu thuẫn, vòng lặp, phủ kín |
| `kt_de.py` | 540 đề: đủ câu, không trùng ý, không có câu bị cấm, đúng tỉ lệ độ khó |
| `kt_cham.py` | 60 bài trả lời ngẫu nhiên: tính lại điểm bằng cách khác |
| `may_chu.py` | Phân quyền, đăng nhập, nhập file, hoàn tác khi lỗi |
| `giao_dien.py` | Thao tác thật trên trình duyệt |
| `danh_gia_do_kho.py` | Tính ICC, tương quan Spearman từ phiếu trong `danh-gia/` |
| `mo_phong.py` | 200 sinh viên mô phỏng, chạy riêng vì mất vài phút |

## Làm lại từ đầu

Tắt chương trình rồi chạy `dulieu\dat-lai-du-lieu.bat`, hoặc xóa `dulieu/cstt.db`. Đề, bài làm và câu đang chờ duyệt sẽ mất.

## Giấy phép

Phông chữ Source Sans 3, Archivo và Be Vietnam Pro dùng giấy phép SIL Open Font License 1.1 (`web/OFL.txt`). Câu hỏi lấy từ đề thi cũ và chữ của slide môn Hệ điều hành thuộc về tác giả của tài liệu gốc, chỉ dùng cho mục đích học tập.
