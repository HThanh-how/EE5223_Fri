# Script thuyết trình – Phần C (Phạm Huy Thanh)
File slide: `nhom5_partC.pptx` (slide 11 → 17). Tổng ≈ 8–9 phút nếu đọc chậm rãi. Chữ **đậm** là ý phải nói; (…) là gợi ý thao tác.

---
## Slide 11 – 08. Thực nghiệm đánh giá: phân công CPU và NPU trên LeNet-5 (~1 phút)

"Sau khi thiết kế xong phần cứng, nhóm đánh giá bằng cách chạy **cùng một mạng LeNet-5 INT8** trên hai cấu hình: CPU PicoRV32 chạy một mình, và PicoRV32 kèm NPU. Hai cấu hình dùng chung firmware `cnn.c`, chung dữ liệu và chung golden model, chỉ khác hàm nhân ma trận gọi CPU hay gọi NPU – nên so sánh là công bằng.

Luồng xử lý một ảnh gồm bốn bước:
1. **Tiền xử lý trên CPU:** lượng tử ảnh 28×28 về INT8, rồi `im2col` – trải mỗi cửa sổ tích chập thành một hàng của ma trận, để phép tích chập trở thành phép nhân ma trận (GEMM). Ma trận lớn được chia khối (tiling) cho vừa mảng N×N.
2. **Tăng tốc NPU:** nhân ma trận INT8, cộng bias, nhân hệ số tỉ lệ, dịch, bão hòa và ReLU – tất cả cứng trong NPU.
3. **Gộp mẫu trên CPU:** Max-Pooling 2×2.
4. **Dự đoán:** argmax trên 10 logits để ra chữ số.

Điểm cần lưu ý là NPU **chỉ lo phần GEMM**, còn im2col và pooling vẫn do CPU làm – điều này giải thích các con số ở slide sau."

(Bổ sung: nhắc nhanh "ảnh nào cũng được so với golden nên kết quả đúng/sai kiểm tra được từng ảnh".)

---
## Slide 12 – Kết quả kiểm chứng bit-exact (~1,5 phút)

"Trước khi nói tới tốc độ, phải chắc là **NPU tính đúng**. Nhóm kiểm chứng ba mức:

- **100% – 54/54 kịch bản PASS:** đầu ra phần cứng so với golden model bằng phần mềm **từng bit một**. Bit-exact nghĩa là không có sai số làm tròn nào được chấp nhận; nếu lệch 1 bit là FAIL.
- **98,85% – độ chính xác LeNet-5 INT8** trên 10.000 ảnh kiểm tra MNIST. Đây là độ chính xác của mô hình sau lượng tử INT8; lượng tử làm mất rất ít so với bản float.
- **97,50% – LSTM INT8**, dùng bảng tra (LUT) cho Sigmoid và Tanh vì phần cứng không tính hàm mũ trực tiếp.

Ngoài mô phỏng, nhóm đã chạy trên **board DE10-Nano** (PicoRV32 + NPU N=8, đo 07/12/2026): selftest 24/24 PASS, LeNet-5 8/8 ảnh đúng, LSTM 16/16 đúng. Nghĩa là phần cứng thật cho đúng kết quả như mô phỏng."

(Câu hỏi hay gặp: "Vì sao bit-exact mà accuracy chỉ 98,85%?" → Bit-exact so với **golden INT8**, còn 98,85% là sai số của chính mô hình INT8 so với nhãn thật; hai chuyện khác nhau.)

---
## Slide 13 – Tăng tốc độ suy luận so với CPU (~1,5 phút)

"Đây là kết quả chính. Ở 50 MHz:

- LeNet-5 trên CPU thuần: **13,25 triệu chu kỳ ≈ 265 ms/ảnh**. Có NPU (N=8): **38,5 ms/ảnh – tăng tốc khoảng 6,9×**.
- LSTM trên CPU: 3,56 triệu chu kỳ, 71 ms. Với **batch 16** và NPU: 4,35 ms – **tăng 16,4×**.

Vì sao LSTM tăng tốc nhiều hơn? LSTM là phép nhân ma trận–vector; batch 16 gom 16 vector thành một ma trận nên **mảng systolic được dùng đầy** và chi phí nạp trọng số được chia cho 16 mẫu. LeNet-5 thì còn im2col và pooling trên CPU nên bị chặn trên theo định luật Amdahl.

Số liệu mô phỏng RTL; còn **đo trên board thật** cho LeNet-5 6,74× (CPU 19,46 triệu → NPU 2,89 triệu chu kỳ) và LSTM batch 16 là 16,0× – rất sát mô phỏng."

(Lưu ý: chênh nhỏ giữa 6,9× và 6,74× là do mô phỏng và board khác nhau về chu kỳ truy cập bộ nhớ.)

---
## Slide 14 (mới) – Phân rã chu kỳ theo từng giai đoạn (~1,5 phút)

"Để hiểu 6,74× đến từ đâu, nhóm chèn lệnh `rdcycle` vào từng giai đoạn của `cnn.c` và in ra bảng profile.

Nhìn cột CPU thuần: **hai lớp tích chập chiếm gần như toàn bộ** – Conv1 4,18 triệu và Conv2 6,21 triệu trên tổng 13,15 triệu chu kỳ. Khi chuyển sang NPU, hai lớp này tụt xuống 164 nghìn và 144 nghìn chu kỳ – **nhanh khoảng 25× và 43×**. FC1 từ 1,22 triệu xuống 0,40 triệu.

Nhưng tổng chỉ giảm còn 1,95 triệu chu kỳ vì **các bước CPU không đổi**: im2col hai lớp, pooling và lượng tử đầu vào cộng lại khoảng **1,23 triệu chu kỳ – khoảng 63% thời gian còn lại**. Nói cách khác: sau khi tăng tốc GEMM, **nút cổ chai chuyển sang CPU**. Đó là lý do hướng mở rộng của nhóm là phần cứng hóa im2col và Max-Pooling, và dùng DMA thay cho việc CPU chép dữ liệu."

(Số kiểm tra: 25.901+550.124+163.847+105.014+366.660+144.132+37.783+398.253+139.801+19.727 ≈ 1,95 triệu.)

---
## Slide 15 – Tài nguyên phần cứng DE10-Nano (~1 phút)

"Về tài nguyên trên Cyclone V của DE10-Nano: **Fmax 72,56 MHz**, đạt định thời với xung CLOCK_50 là 50 MHz – còn dư khoảng 45%.
- **ALM 6.758 / 41.910 (16%)**
- **M10K 2,43 / 5,66 Mbit (43%)** – chủ yếu là bộ nhớ đệm ABUF/CBUF/QBUF và bộ nhớ chương trình
- **DSP 51 / 112 khối (46%)** – các PE nhân INT8
- Flip-flop 8.603.

Thiết kế dùng chưa đến nửa tài nguyên DSP và bộ nhớ nên còn chỗ để tăng mảng từ N=8 lên lớn hơn."

⚠ **Kiểm tra trước khi báo cáo:** báo cáo build ngày 07/12 ghi 3.699 ALM cho cấu hình PicoRV32 + NPU N=8, còn slide ghi 6.758 ALM. Hai số khác cấu hình (N, có LSTM/LCD hay không?). Hỏi lại bạn nào làm slide này đang dùng cấu hình nào rồi nói rõ "ở cấu hình N=…".

---
## Slide 16 (mới) – Thử nghiệm sơ bộ với tiny-NPU qua AXI4 (~1,5 phút)

"Thầy gợi ý thử với một lõi NPU mã nguồn mở là **tiny-NPU**, giao tiếp theo chuẩn AXI4, để xem tốc độ có tăng không. Đây là **kết quả sơ bộ**, nhóm nói rõ giới hạn.

- tiny-NPU là mảng **16×16 INT8**, điều khiển qua AXI4-Lite và đọc/ghi bộ nhớ qua DMA AXI4 128 bit.
- Nhóm biên dịch từng lớp của LeNet-5 thành một phép GEMM cùng kích thước và chạy trong mô phỏng của nó. Tổng chu kỳ GEMM chỉ **271 nghìn so với 866 nghìn** của NPU nhóm – nhanh khoảng 3,2× – chủ yếu vì mảng lớn hơn (256 PE so với 64).
- Requant của tiny-NPU chỉ có hệ số tỉ lệ 8 bit, còn NPU của nhóm dùng 16 bit. Nhóm **lượng tử lại**: sai số hệ số chỉ 0,04–0,19%, cả 8 ảnh giữ đúng nhãn, logits lệch tối đa 1.
- Ước lượng toàn mạng: phần im2col/pooling trên CPU (1,23 triệu chu kỳ) không đổi, cộng GEMM 0,27 triệu ≈ **1,5 triệu chu kỳ/ảnh so với 1,95 triệu** – tăng tốc so với CPU thuần khoảng 8,7× thay vì 6,74×.

**Nhóm xin nêu các điểm chưa chắc:** (1) conv1 và fc1 ra kết quả lệch golden của chính compiler tiny-NPU, chưa tìm ra nguyên nhân; (2) testbench giả lập DMA nên con số 271 nghìn là cận dưới, chưa có độ trễ AXI thực; (3) chưa nối PicoRV32 qua AXI4 vào tiny-NPU nên chưa có số đo toàn hệ thống; (4) lõi 16×16 tốn diện tích lớn hơn nhiều."

(Nếu thầy hỏi "vậy tăng hay không?": "Về GEMM thì có, nhưng toàn mạng bị chặn bởi im2col/pooling trên CPU nên mức tăng thêm chỉ khoảng 1,3× so với NPU hiện tại; cần tích hợp thật để chốt." 1,95/1,5 ≈ 1,3.)

---
## Slide 17 – Tổng kết và định hướng mở rộng (~0,5 phút)

"Tóm lại: NPU systolic INT8 của nhóm **đúng từng bit**, chạy được trên board DE10-Nano, tăng tốc **6,74× cho LeNet-5 và 16× cho LSTM** với chưa đến nửa tài nguyên. Nút cổ chai còn lại là im2col và pooling trên CPU, nên hướng tiếp theo là **DMA master, phần cứng hóa im2col/Max-Pooling, đo công suất thực tế** và thử tích hợp lõi AXI4 như tiny-NPU. Em xin cảm ơn thầy và các bạn."

---
## Câu hỏi thầy có thể hỏi (chuẩn bị)
1. **Bit-exact là gì, khác độ chính xác thế nào?** (xem slide 12)
2. **Tại sao LSTM tăng tốc hơn LeNet?** Batch 16 làm đầy mảng; LeNet bị im2col/pool trên CPU (Amdahl).
3. **Tăng N lên 16 thì sao?** GEMM giảm thêm, nhưng tổng bị chặn bởi phần CPU 1,23 triệu chu kỳ → tăng tốc toàn mạng bão hòa quanh 8–9×; muốn hơn phải phần cứng hóa im2col/pool.
4. **Vì sao dùng INT8?** Giảm 4× băng thông bộ nhớ so với FP32, PE nhân 8 bit nhỏ, độ chính xác chỉ giảm nhẹ.
5. **Fmax 72,56 MHz nhưng chạy 50 MHz?** Fmax là giới hạn định thời; chạy 50 MHz theo xung CLOCK_50 của board, còn dư biên.
6. **Số trên mô phỏng hay board?** Cả hai; board 6,74× / 16,0× (07/12/2026).
