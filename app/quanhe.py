"""Tập H và R của mô hình tri thức: 102 liên kết, 8 loại quan hệ."""
# STT nguon | loai | A (KT) | B (KT).  A <loai> B.  '+' sau STT = lien ket bo sung lay tu cot quy tac / file Khai niem
LOAI={'LL':'là một loại của','TP':'là thành phần của','SD':'sử dụng','GR':'gây ra','GQ':'giải quyết','CT':'chuyển thành','DK':'cần thỏa','KV':'khác với'}
RAW="""
2|TP|Hệ điều hành@1.1|Hệ thống máy tính@1.2
5|TP|Các thành phần quản lý (tiến trình, bộ nhớ, file, I/O...)@2.1|Hệ điều hành@1.1
11|KV|Đơn chương@1.7|Đa chương@1.7
13|LL|Đa xử lý đối xứng, bất đối xứng@1.6|Hệ thống đa bộ xử lý@1.6
14|SD|Đa xử lý đối xứng@1.6|Tự định thời trên từng bộ xử lý@4.10
15|SD|Đa xử lý bất đối xứng@1.6|Bộ xử lý master@4.10
16|GR|Bộ xử lý master@4.10|Nghẽn cổ chai@4.10
19|LL|Hệ thống gom cụm@1.6|Hệ thống đa bộ xử lý@1.6
20|SD|Hệ điều hành@1.1|Ngắt@1.4
21|SD|Hệ điều hành@1.1|Chế độ người dùng và hạt nhân@1.8
22|SD|Tiến trình@3.1|Lời gọi hệ thống@2.3
24|SD|API@2.3|Lời gọi hệ thống@2.3
25|TP|Hệ thống thông dịch lệnh@2.2|Hệ điều hành@1.1
28|SD|Cấu trúc vi nhân@2.4|Truyền thông điệp@3.6
28+|TP|Nhân@1.3|Cấu trúc vi nhân@2.4
31|CT|Chương trình@3.1|Tiến trình@3.1
32|TP|Text, data, heap, stack section@3.2|Tiến trình@3.1
33|TP|Biến toàn cục@3.2|Data section@3.2
34|TP|Biến cục bộ@3.2|Stack section@3.2
35|TP|Vùng nhớ cấp phát động@3.2|Heap section@3.2
36|TP|PCB@3.4|Tiến trình@3.1
37|TP|PCB@3.4|Hàng đợi định thời@4.1
38|CT|Running@3.3|Waiting@3.3
39|CT|Waiting@3.3|Ready@3.3
40|CT|Running@3.3|Ready@3.3
42|SD|Tiến trình ở trạng thái ready@3.3|Bộ định thời ngắn@4.1
43|SD|Tiến trình ở trạng thái new@3.3|Bộ định thời dài@4.1
44|SD|Bộ định thời trung gian@4.1|Không gian tráo đổi@8.1
44+|SD|Bộ định thời dài, trung gian@4.1|Mức độ đa chương@1.7
45|SD|Chuyển ngữ cảnh@3.4|PCB@3.4
46|TP|Chuyển ngữ cảnh@3.4|Dispatch latency@4.1
47|LL|fork()@3.5|Lời gọi hệ thống@2.3
48|SD|fork()@3.5|Không gian địa chỉ của tiến trình@3.2
49|CT|Tiến trình gọi exit()@3.5|Trạng thái terminated@3.3
50|SD|Tiến trình@3.1|Giao tiếp liên tiến trình@3.6
51|SD|Tiểu trình@3.7|Code, data của tiến trình@3.2
52|TP|Thanh ghi, stack riêng@3.2|Tiểu trình@3.7
53|CT|Tiểu trình người dùng@3.7|Tiểu trình hạt nhân@3.7
54|DK|Lời giải vùng tranh chấp@5.1|Ba yêu cầu của lời giải@5.2
55|TP|Hàm chọn lựa, chế độ quyết định@4.3|Giải thuật định thời@4.3
56|DK|Định thời không trưng dụng@4.3|Running sang waiting hoặc terminated@3.3
57|GR|Định thời trưng dụng@4.3|Running về ready@3.3
57+|GQ|Định thời trưng dụng@4.3|Thời gian đáp ứng lớn@4.2
60|SD|FCFS@4.4|Hàng đợi FIFO@4.4
61|LL|SJF@4.5|Định thời theo độ ưu tiên@4.6
62|SD|SRTF@4.5|Chế độ trưng dụng@4.3
63|GR|Định thời theo độ ưu tiên@4.6|Đói tài nguyên@4.6
63+|GR|SJF, SRTF@4.5|Đói tài nguyên@4.6
64|CT|Round Robin@4.7|FCFS@4.4
66+|GQ|HRRN@4.8|Đói tài nguyên@4.6
67+|SD|Multilevel Queue@4.9|Round Robin@4.7
68|KV|Multilevel Queue@4.9|Multilevel Feedback Queue@4.9
69|GR|Truy cập đồng thời dữ liệu chia sẻ@5.1|Race condition@5.1
71|LL|Giải pháp phần mềm@5.3|Busy waiting@5.9
71+|LL|Giải pháp phần cứng@5.4|Busy waiting@5.9
73|SD|Peterson@5.3|Biến flag, turn@5.3
74|DK|Peterson@5.3|Ba yêu cầu của lời giải@5.2
75|SD|Peterson@5.3|Memory barrier@5.4
77|DK|Cấm ngắt@5.4|Hệ thống một bộ xử lý@1.6
78|GQ|TestAndSet@5.4|Loại trừ tương hỗ@5.2
80|KV|Mutex lock@5.5|Binary semaphore@5.6
81|LL|Counting, binary semaphore@5.6|Semaphore@5.6
84|SD|Bounded-buffer@5.8|Semaphore@5.6
85|SD|Readers-writers@5.8|Semaphore@5.6
86|TP|Biến điều kiện@5.7|Monitor@5.7
87|GQ|Critical region@5.7|Loại trừ tương hỗ@5.2
88|DK|Deadlock@6.1|Bốn điều kiện cần@6.1
89|TP|Cạnh yêu cầu, cạnh cấp phát@6.2|Đồ thị cấp phát tài nguyên@6.2
90|DK|Deadlock@6.1|Chu trình trong đồ thị cấp phát@6.2
91|GR|Chu trình, mỗi loại một thực thể@6.2|Deadlock@6.1
92|CT|Đồ thị cấp phát tài nguyên@6.2|Đồ thị wait-for@6.5
93|DK|Deadlock, mỗi loại một thực thể@6.1|Chu trình trong đồ thị wait-for@6.5
94|LL|Ngăn, tránh, phát hiện, phục hồi@6.3,6.4,6.5,6.6|Phương pháp xử lý deadlock@6.1
95|GQ|Ngăn deadlock@6.3|Điều kiện cần của deadlock@6.1
96|DK|Tránh deadlock@6.4|Trạng thái an toàn@6.4
97|TP|Available, Allocation, Max@6.4|Trạng thái cấp phát tài nguyên@6.4
98|GR|Trạng thái không an toàn@6.4|Deadlock@6.1
99|LL|Giải thuật Banker@6.4|Tránh deadlock@6.4
100|GQ|Phục hồi: chấm dứt tiến trình, lấy lại tài nguyên@6.6|Deadlock@6.1
101|GQ|Lời giải bất đối xứng (triết gia ăn tối)@5.8|Chu trình đợi@6.1
103|CT|Địa chỉ luận lý@7.1|Địa chỉ vật lý@7.1
104|LL|Địa chỉ tương đối@7.1|Địa chỉ luận lý@7.1
107|GR|Phân vùng cố định@7.3|Phân mảnh nội@7.3
108|GR|Phân vùng động@7.3|Phân mảnh ngoại@7.3
109|GQ|Kết khối@7.3|Phân mảnh ngoại@7.3
109+|DK|Kết khối@7.3|Chuyển đổi địa chỉ lúc thực thi@7.2
200|LL|First-fit, next-fit, best-fit@7.4|Chiến lược placement@7.4
200+|SD|Chiến lược placement@7.4|Phân vùng động@7.3
201|GQ|Phân trang@7.5|Phân mảnh ngoại@7.3
202|SD|Phân trang@7.5|Bảng phân trang@7.6
202+|SD|Phân trang@7.5|Địa chỉ luận lý, vật lý@7.1
203|TP|PTBR, PTLR@7.6|Cài đặt bảng phân trang@7.6
204|GQ|TLB@7.7|Thời gian tra bảng phân trang@7.6
207|SD|Bộ nhớ ảo@8.1|Phân trang theo yêu cầu@8.2
209|DK|Cài đặt bộ nhớ ảo@8.2|Phần cứng hỗ trợ phân trang@7.5
210|TP|Không gian tráo đổi@8.1|Bộ nhớ thứ cấp@1.5
211|GR|Truy xuất trang chưa nạp@8.2|Lỗi trang@8.2
212|GQ|Giải thuật thay trang@8.3|Lỗi trang@8.2
213|GR|FIFO@8.3|Nghịch lý Belady@8.3
216|LL|Cấp phát tĩnh, cấp phát động@8.4|Cấp phát khung trang@8.4
217|GR|Thiếu khung trang@8.4|Thrashing@8.5
218|GQ|Tập làm việc@8.5|Thrashing@8.5
"""
F=[1,3,4,6,7,8,9,10,12,23,26,27,29,30,58,59,66,67,70,72,79,82,83,102,105,106,208,214,215]
BO=[17,18,76,205,206]; HAM=[65]
R=[]
for l in RAW.strip().splitlines():
    s,t,a,b=l.split('|'); A,ka=a.split('@'); B,kb=b.split('@'); R.append((s,t,A,ka,B,kb))
