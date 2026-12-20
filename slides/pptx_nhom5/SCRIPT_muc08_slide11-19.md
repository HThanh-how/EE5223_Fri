# Script thuyết trình — từ mục 08 "Thực nghiệm đánh giá" (slide 11) đến hết (bản Google Slides hiện tại)

Nhóm 5 · EE5223 · INT8 Systolic-Array NPU trên SoC RISC-V (PicoRV32), DE10-Nano.
Thời lượng ước tính: khoảng 7 phút (nói chậm, rõ). Chữ **in đậm** là con số cần nhấn.
Mục "Nếu thầy hỏi" ở cuối mỗi slide là phần dự phòng, không cần đọc ra.

---

## Slide 11 — Thực nghiệm đánh giá, quy trình (≈ 40 giây)

"Em xin phép trình bày phần 08, thực nghiệm đánh giá. Một lần suy luận LeNet-5 chạy qua bốn bước.

Bước 1, **tiền xử lý trên CPU**: chạy im2col để biến phép tích chập thành phép nhân ma trận, và chia khối (tiling) cho vừa mảng 8×8.
Bước 2, **tăng tốc bằng NPU**: nhân ma trận GEMM kèm ReLU.
Bước 3, **gộp mẫu trên CPU**: lớp Max-Pooling 2×2.
Bước 4, **dự đoán**: tính argmax để chọn nhãn chữ số.

Điểm cần lưu ý: chỉ bước 2 chạy trên NPU, ba bước còn lại vẫn do CPU. Điều này sẽ giải thích kết quả ở các slide sau."

---

## Slide 12 — Kết quả kiểm chứng bit-exact (≈ 50 giây)

"Trước khi nói về tốc độ, nhóm kiểm tra tính đúng đắn, vì tăng tốc mà sai kết quả thì vô nghĩa.

Con số đầu tiên: **100%** các kịch bản kiểm chứng đạt, ghi trên slide là 54/54, và kết quả **trùng khớp từng bit** với golden model. Bit-exact nghĩa là không phải 'gần đúng' mà đầu ra INT8 giống hệt từng giá trị.

Con số thứ hai: **98,85%** độ chính xác của LeNet-5 INT8 trên **10.000 ảnh kiểm tra MNIST**, trong khi bản float là 98,83%. Tức là lượng tử hoá INT8 không làm mất độ chính xác, thậm chí cao hơn một chút do sai số làm tròn ngẫu nhiên."

> **Lưu ý trước khi thuyết trình:** nhóm chưa tìm được nguồn của số "54". Trong repo chỉ xác nhận 26 unit test và 24 lần selftest. Nếu bạn không nhớ 54 gồm những gì, khi nói hãy nói "bộ kịch bản kiểm chứng của nhóm" và đừng giải thích chi tiết, hoặc hỏi người làm phần kiểm chứng.

**Nếu thầy hỏi** — *Golden model là gì?* Mô hình tham chiếu viết bằng phần mềm tính đúng quy tắc INT8 (làm tròn, bão hoà) để so từng giá trị với đầu ra phần cứng. *Vì sao float và INT8 gần bằng nhau?* Mạng nhỏ, MNIST dễ, lượng tử hoá theo hệ số tỉ lệ nên sai số rất bé.

---

## Slide 13 — Tăng tốc so với CPU (≈ 70 giây)

"Đây là kết quả chính. Cấu hình: mảng systolic **N = 8**, so sánh CPU thuần với CPU cộng NPU, thử trên **8 ảnh**.

CPU thuần cần trung bình **13,147 triệu chu kỳ** cho một ảnh. Khi có NPU chỉ còn **1,951 triệu chu kỳ**. Tỉ số là **6,73 lần**, tương đương giảm khoảng **85,15%** số chu kỳ. Cả **8 trên 8** ảnh phân loại đúng, 0 sai lệch so với tham chiếu.

Đây là số đo từ mô phỏng RTL: PicoRV32 cộng NPU chạy trong Verilator, đếm chu kỳ bằng `rdcycle`. Nhóm cũng chạy trên board DE10-Nano và được tỉ số **6,74 lần** (19,46 triệu so với 2,89 triệu chu kỳ), rất sát với mô phỏng. Điều đó cho thấy kết quả mô phỏng đáng tin."

**Nếu thầy hỏi** — *Vì sao chỉ 8 ảnh?* Mô phỏng RTL chậm; mỗi ảnh vài triệu chu kỳ. Độ chính xác trên 10.000 ảnh đã đo riêng (slide 12) bằng mô hình phần mềm bit-exact. *Số này phụ thuộc N không?* Có; N lớn hơn thì GEMM nhanh hơn nhưng phần CPU không đổi, nên tăng tốc bị giới hạn bởi định luật Amdahl (slide 18).

---

## Slide 14 — Tăng tốc theo từng lớp (≈ 70 giây)

"Chi tiết hơn, nhóm tách tăng tốc theo từng lớp. **Conv1: 25,48 lần. Conv2: 43,11 lần.** Trong khi **FC1: 3,07, FC2: 2,95, FC3: 1,82 lần.**

Lý do nằm ở tham số **M**, số hàng của ma trận đầu vào GEMM. Với lớp tích chập, sau im2col thì Conv1 có **M = 576** hàng và Conv2 có **M = 64** hàng, tất cả dùng chung **một bộ trọng số**. Bộ trọng số 8×8 nạp vào mảng một lần rồi được dùng lại cho hàng trăm hàng dữ liệu, nên chi phí nạp được chia nhỏ ra.

Còn lớp fully-connected có **M = 1**: chỉ có một vector đầu vào. Bộ trọng số 8×8 vừa nạp xong chỉ phục vụ đúng một hàng rồi phải nạp bộ tiếp theo. Mảng systolic nhàn rỗi phần lớn thời gian, nên tăng tốc chỉ khoảng 2–3 lần.

Nói gọn: NPU mạnh khi **tái sử dụng trọng số** nhiều, và yếu khi bị giới hạn bởi băng thông nạp trọng số."

**Nếu thầy hỏi** — *Làm sao cải thiện FC?* Gộp nhiều ảnh thành batch (M = batch). Trên LSTM, nhóm đo được 16× với batch 16, đúng nguyên lý này. *Vì sao Conv2 cao hơn Conv1?* Conv2 có nhiều phép nhân hơn mỗi hàng (K lớn hơn), nên phần tính toán chiếm tỉ lệ lớn hơn so với phần nạp.

---

## Slide 15 — Tài nguyên phần cứng DE10-Nano (≈ 50 giây)

"Về tài nguyên trên FPGA Cyclone V của DE10-Nano.

Tần số tối đa **Fmax 72,56 MHz**, cao hơn xung nhịp 50 MHz của board, nên đạt định thời với dư địa. Cấu hình này là SoC Nios V/g.

Mức dùng: **ALM 6.758 trên 41.910, khoảng 16%.** Bộ nhớ nhúng **M10K 2,43 trên 5,66 Mbit, khoảng 43%.** Khối nhân cứng **DSP 51 trên 112, khoảng 46%.** Và **8.603 thanh ghi** flip-flop.

Nhận xét: logic chiếm ít, nên còn nhiều chỗ để mở rộng mảng lên lớn hơn 8×8. Bộ nhớ và DSP là hai tài nguyên sẽ chạm trần trước."

> **Lưu ý:** các số tài nguyên lấy từ báo cáo biên dịch của cấu hình SoC có Nios V/g, không phải riêng lõi PicoRV32. Nếu thầy hỏi, nói rõ như trên thay vì nói đây là con số của PicoRV32.

---

## Slide 16 — Hình ảnh triển khai (≈ 20 giây)

"Đây là hình ảnh thực tế: board DE10-Nano và kết quả chạy. Nhóm đã triển khai và chạy thật trên phần cứng, không chỉ dừng ở mô phỏng."

> Slide này chỉ có hình. Nếu hình là ảnh chụp board và kết quả terminal, nói đúng như vậy. Nếu là hình khác, sửa câu cho khớp.

---

## Slide 17 — Mở rộng: thử bộ tăng tốc tiny-NPU AXI4 (≈ 60 giây)

"Theo gợi ý của thầy, nhóm thử so sánh với bộ tăng tốc **tiny-NPU** có giao diện AXI4, mảng 16×16.

Cần nói rõ: đây là **ước lượng từ mô phỏng, chưa đo trên SoC đầy đủ.**

Hai con số trên slide: GEMM của tiny-NPU 16×16 mất **271.044 chu kỳ** (DMA là mô hình mô phỏng), còn GEMM của NPU hiện tại N = 8 mất **865.760 chu kỳ** gồm cả chi phí sao chép qua MMIO. Hai con số này không so sánh hoàn toàn công bằng, vì tiny-NPU có DMA còn của nhóm CPU chép từng word.

Về lượng tử hoá: tiny-NPU dùng hệ số 8 bit. Nhóm đổi hệ số nhân sang dạng đó và chạy lại, **8/8 ảnh vẫn đúng nhãn**, logit lệch tối đa **1**.

Tuy nhiên CPU vẫn phải làm im2col và pooling, chiếm khoảng **63%**, nên cả hệ thống ước lượng còn **≥ 1,5 triệu chu kỳ mỗi ảnh**, so với 1,95 triệu hiện tại.

Phần còn lại cần làm: viết **cầu AXI4-Lite cho PicoRV32** và bộ nhớ chung giữa CPU và DMA, rồi kiểm tra lại độ khớp golden của Conv1 và FC1, vì hai lớp này trong mô phỏng của tiny-NPU chưa khớp."

**Nếu thầy hỏi** — *Vì sao chưa chạy trọn SoC?* PicoRV32 dùng giao diện đơn giản riêng, chưa có cầu AXI4-Lite; tích hợp cần viết cầu và dùng chung bộ nhớ, nhóm để làm bước tiếp. *Có thể nói tiny-NPU nhanh hơn 3 lần không?* Không nên, đó là 271k so với 866k của riêng GEMM trong mô hình có DMA lý tưởng; toàn hệ thống chỉ từ 1,95M xuống khoảng ≥1,5M.

---

## Slide 18 — Hướng phát triển (≈ 70 giây)

"Đây là kết luận và định hướng. Dữ liệu profile ảnh số 0 cho thấy: phần **CPU làm** chiếm **63,17%**, tương đương **1.232.930 chu kỳ**. Còn lõi NPU chỉ **bận 0,89%** trên tổng chu kỳ suy luận.

Nghĩa là NPU **không phải nút thắt cổ chai**. Thời gian còn lại nằm ở việc CPU tự chạy im2col, pooling, truyền dữ liệu và điều khiển qua MMIO và polling. Tăng thêm kích thước mảng không giúp nhiều vì phần chiếm thời gian không nằm trong mảng. Đây chính là định luật Amdahl.

Từ đó nhóm đề xuất hai hướng. Một, **thiết kế phần cứng cho im2col và khối Max-Pooling** để bỏ phần CPU nặng nhất. Hai, thêm **bộ điều khiển DMA** để dữ liệu di chuyển không phải qua CPU từng word. Hướng thứ hai cũng nối với phần thử tiny-NPU ở slide trước."

**Nếu thầy hỏi** — *0,89% là NPU chạy thật 0,89%?* Là tỉ lệ chu kỳ tín hiệu `npu_busy` lên cao trên tổng chu kỳ của một lần suy luận, đo bằng bộ đếm phần cứng. Phần còn lại gồm nạp dữ liệu qua MMIO, im2col, pooling.

---

## Slide 19 — Kết (≈ 10 giây)

"Nhóm 5 xin cảm ơn Quý Thầy đã lắng nghe. Nhóm sẵn sàng trả lời câu hỏi."

---

## Tóm tắt một câu cho phần mở đầu / chuyển tiếp

"NPU nhanh hơn CPU thuần **6,73 lần**, đúng từng bit, tốn ít tài nguyên; nhưng nút thắt giờ là khâu CPU chuẩn bị dữ liệu, nên bước tiếp theo là im2col, pooling và DMA bằng phần cứng."

## Danh sách số cần thuộc

| Số | Ý nghĩa |
|---|---|
| 13,147M → 1,951M | chu kỳ/ảnh, CPU thuần → CPU+NPU |
| 6,73× (RTL), 6,74× (board) | tăng tốc toàn hệ thống |
| 85,15% | giảm số chu kỳ |
| 25,48× / 43,11× / 3,07× / 2,95× / 1,82× | Conv1 / Conv2 / FC1 / FC2 / FC3 |
| M = 576 / 64 / 1 | số hàng GEMM của Conv1 / Conv2 / FC |
| 98,85% (float 98,83%) | độ chính xác LeNet-5 INT8, 10.000 ảnh MNIST |
| 72,56 MHz; 16% ALM; 43% M10K; 46% DSP | tài nguyên |
| 63,17% / 1.232.930 / 0,89% | CPU-side / chu kỳ CPU-side / NPU bận |
| 271.044 vs 865.760 | GEMM tiny-NPU vs NPU hiện tại (ước lượng) |
