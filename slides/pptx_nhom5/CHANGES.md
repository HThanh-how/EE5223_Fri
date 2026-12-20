# Các chỗ đã sửa (phần C) để áp dụng tay lên Google Slides

Slide | Chữ cũ | Chữ mới
---|---|---
12 | Trên 10.000 ảnh kiểm tra MNIST | Trên 10.000 ảnh kiểm tra MNIST (float: 98,83%)
13 | N=8 systolic array / CPU-only baseline vs. CPU + NPU / 8-image test run | N=8 Systolic Array / So sánh CPU thuần và CPU + NPU / Thử nghiệm 8 ảnh
13 | AVERAGE CPU CYCLES | CHU KỲ CPU TRUNG BÌNH
13 | 13.147M | 13,147M
13 | cycles / image | chu kỳ / ảnh
13 | AVERAGE CPU + NPU | CHU KỲ CPU + NPU TRUNG BÌNH
13 | 1.951M | 1,951M
13 | cycles / image | chu kỳ / ảnh
13 | END-TO-END SPEEDUP | TĂNG TỐC TOÀN HỆ THỐNG
13 | 6.73× | 6,73×
13 | ~85.15% fewer cycles | giảm ~85,15% số chu kỳ
13 | CLASSIFICATION | PHÂN LOẠI
13 | correct; 0 mismatches | đúng; 0 sai lệch
13 | KEY RESULT | KẾT QUẢ CHÍNH
13 | (inference cycles)  | 
13 | kết quả tham chiếu chuẩn (golden reference). | kết quả tham chiếu chuẩn (golden).
14 | Acceleration is strongest in convolution layers with larger workloads. | Tăng tốc mạnh nhất ở các lớp tích chập có khối lượng tính lớn.
14 | PER-LAYER SPEEDUP | TĂNG TỐC THEO TỪNG LỚP
14 | 25.48× | 25,48×
14 | 43.11× | 43,11×
14 | 3.07× | 3,07×
14 | 2.95× | 2,95×
14 | 1.82× | 1,82×
14 | Lý do Conv1 và Conv2 hưởng lợi nhiều nhất từ mảng systolic 8×8 là M: conv có M lớn (576 và 64 hàng đi qua cùng một bộ trọng số đã nạp), còn FC có M = 1, nên một bộ trọng số 8×8 vừa nạp xong chỉ được dùng cho đúng một hàng. | Conv1 và Conv2 hưởng lợi nhiều nhất vì M lớn (576 và 64 hàng dùng chung một bộ trọng số đã nạp); FC có M = 1 nên bộ trọng số 8×8 vừa nạp chỉ dùng cho một hàng.
14 | Verilator SoC simulation | Mô phỏng SoC bằng Verilator
15 | Đạt chuẩn định thời CLOCK_50 (50 MHz) | Đạt định thời CLOCK_50 (50 MHz); cấu hình SoC Nios V/g
17 | The remaining bottleneck is largely CPU-side data preparation. | Nút thắt còn lại chủ yếu là khâu CPU chuẩn bị dữ liệu.
17 | OTHER / CPU-SIDE | KHÁC / PHÍA CPU
17 | 63.17% | 63,17%
17 | 1,232,930 cycles | 1.232.930 chu kỳ
17 | NPU BUSY SHARE | TỶ LỆ NPU BẬN
17 | 0.886% | 0,89%
17 | of total inference cycles | trên tổng chu kỳ suy luận
17 | ~0.885% tổng thời gian chạy ), cho | ~0,89% tổng thời gian chạy, cho

Thêm slide mới "Mở rộng: thử bộ tăng tốc tiny-NPU (AXI4)" trước slide "Hướng phát triển" (nội dung nằm ở slide 17 của nhom5_phanC_edited.pptx).

Không sửa: slide 16 (chỉ có hình), slide 12 "54/54 kịch bản" (chưa xác minh nguồn).