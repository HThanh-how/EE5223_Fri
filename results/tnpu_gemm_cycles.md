# tiny-NPU (harishsg993010/tiny-NPU) — ước lượng chu kỳ GEMM cho LeNet-5

Phương pháp: mỗi lớp LeNet-5 (sau im2col) là một Gemm ONNX riêng (trọng số ngẫu nhiên, cùng kích thước),
biên dịch bằng `python/onnx_compiler/compile.py`, chạy bằng `onnx_smoke_sim` (Verilator 5.020, graph mode).
DMA trong testbench này do C++ mô phỏng, nên chu kỳ KHÔNG gồm độ trễ DMA/AXI thật.

| Lớp | M×K×C | chu kỳ tiny-NPU | kết quả so golden của compiler |
|---|---|---|---|
| conv1 | 576×25×6 | 48.152 | FAIL (2019/3456 byte lệch) |
| conv2 | 64×150×16 | 80.160 | PASS |
| fc1 | 1×256×120 | 104.088 | FAIL (73/120 byte lệch) |
| fc2 | 1×120×84 | 35.496 | PASS |
| fc3 | 1×84×10 | 3.148 | (golden rỗng) |
| tổng | | 271.044 | |

Mốc hiện tại (PicoRV32 + npu_avmm, N=8, RTL sim, ảnh 0): tổng thời gian các lớp GEMM 865.760 chu kỳ
(conv1 163.847, conv2 144.132, fc1 398.253, fc2 139.801, fc3 19.727), trong đó phần lớn là CPU chép
trọng số/kích hoạt qua MMIO. Phần im2col/pool trên CPU (1.232.930 chu kỳ) không đổi.
Ước lượng thô: 1,23 triệu + 0,27 triệu + chi phí điều phối/DMA, tức khoảng 1,5 triệu chu kỳ/ảnh
so với 1,95 triệu hiện tại. Chưa kiểm chứng bằng mô phỏng SoC đầy đủ.

Ghi chú lượng tử: requant của tiny-NPU là (acc*scale + 2^(shift-1)) >>> shift, scale 8 bit không dấu;
bias được cộng SAU requant (INT8 bão hòa), khác `npu_avmm` (bias INT32 cộng trước requant).
`scripts/tnpu_requant_check.py` cho thấy chỉ đổi mult 16 bit sang scale 8 bit thì dự đoán không đổi,
|dlogit| tối đa 1; chưa mô hình hóa bias INT8 sau requant.
