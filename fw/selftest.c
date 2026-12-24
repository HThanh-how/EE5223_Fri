// Kiểm thử hai K-chunk, CBUF, bias, requant và bốn activation so với C reference.
// In tham số và PASS/FAIL từng trial, sau đó RESULT; dữ liệu RNG có seed cố định.
// Chạy: make soc N=8 FW=selftest (N là kích thước mảng, FW chọn selftest).
// NPU post-processing self-test: K-chunk accumulation, bias, requant, ReLU/sigmoid/tanh vs. C reference.
#include "common.h"
#include "npu.h"

// A có chiều K=2*NN; W0/W1 là hai tile nối nhau dọc K, không phải hai output tile.
// acc_ref lưu dot product đầy đủ trước bias để kiểm tra CBUF độc lập post-processing.
#define MAXM 64
static int8_t  A[MAXM][2 * NN], W0[NN][NN] __attribute__((aligned(4))), W1[NN][NN] __attribute__((aligned(4)));
static int32_t bias[NN], acc_ref[MAXM][NN];

#ifdef USE_DMA
// DMA check: strided load of W and A, strided store of Q. The gap between rows of the
// destination is filled with a pattern and must survive (no write outside the block).
#define SSTR (3 * NN)
#define DSTR (NN + 8)
static int8_t src[MAXM + NN][SSTR] __attribute__((aligned(4)));
static int8_t dst[MAXM + 1][DSTR] __attribute__((aligned(4)));
#ifdef USE_CONV
// Conv + pooling check: random maps, kernels 3 and 5, several channel counts and sizes.
// Both FMAP maps and the bytes after the output map are compared.
#include "nn.h"
static int8_t fin[1024] __attribute__((aligned(4))), fout[FM_BYTES] __attribute__((aligned(4)));
static int8_t wc[160][32] __attribute__((aligned(4)));
static int32_t bc[32];
static int conv_test(void) {
    static const uint8_t cfg[][4] = {{1, 28, 5, 6}, {6, 12, 5, 16}, {3, 10, 3, 5}, {1, 8, 5, 1}, {2, 16, 3, 7}, {4, 14, 5, 9}};
    int err = 0;
    for (int t = 0; t < 6; t++) {
        int C = cfg[t][0], IW = cfg[t][1], kz = cfg[t][2], CO = cfg[t][3];
        int OW = IW - kz + 1, W2 = OW / 2, K = C * kz * kz, e = 0;
        int Kp = (K + NN - 1) / NN * NN, Cp = (CO + NN - 1) / NN * NN;
        int mult = 20000 + (int)(rng() % 12000), shift = 22;
        int in_fm = (t & 1) ? 1024 : 0, out_fm = 1024 - in_fm;
        for (int i = 0; i < 1024; i++) fin[i] = rnd8();
        for (int i = 0; i < FM_BYTES; i++) fout[i] = 0x33;
        for (int k = 0; k < Kp; k++) for (int c = 0; c < Cp; c++) ((int8_t *)wc)[k * Cp + c] = (k < K && c < CO) ? rnd8() : 0;
        for (int c = 0; c < Cp; c++) bc[c] = c < CO ? (int32_t)(rng() % 20001) - 10000 : 0;
        npu_dma(fout, 64, B_FM + out_fm, 16, 16, 0);
        npu_dma(fin, 64, B_FM + in_fm, 16, 16, 0);
        npu_conv_pool(in_fm, C, IW, kz, (int8_t *)wc, Kp, CO, Cp, bc, mult, shift, ACT_NONE, out_fm);
        npu_dma(fout, 64, B_FM, FM_BYTES / 64, 16, 1);
        npu_dma_wait();
        for (int i = 0; i < 1024; i++) if (fout[in_fm + i] != fin[i]) e++;
        for (int i = CO * W2 * W2; i < 1024; i++) if (fout[out_fm + i] != 0x33) e++;
        for (int o = 0; o < CO; o++) for (int y = 0; y < W2; y++) for (int x = 0; x < W2; x++) {
            int best = -128;
            for (int d = 0; d < 4; d++) {
                int32_t a = 0; int k = 0;
                for (int c = 0; c < C; c++) for (int ky = 0; ky < kz; ky++) for (int kx = 0; kx < kz; kx++, k++)
                    a += (int32_t)fin[c * IW * IW + (2 * y + (d >> 1) + ky) * IW + 2 * x + (d & 1) + kx] * ((int8_t *)wc)[k * Cp + o];
                int r = requant_ref(a, bc[o], mult, shift, ACT_NONE);
                if (r > best) best = r;
            }
            if (fout[out_fm + (o * W2 + y) * W2 + x] != best) e++;
        }
        puts_("conv trial "); putu(t); puts_(" in="); putu(C); puts_("x"); putu(IW); puts_(" k="); putu(kz);
        puts_(" out="); putu(CO); puts_("x"); putu(W2); puts_(e ? " FAIL\n" : " PASS\n");
        err += e;
    }
    return err;
}
#endif
static int dma_test(void) {
    int err = 0;
    for (int trial = 0; trial < 16; trial++) {
        int M = (trial == 0) ? 1 : (trial == 1) ? 64 : 1 + rng() % 64;
        int mult = (int)(rng() % 32767) + 1, shift = (int)(rng() % 12) + 16, act = trial % 4;
        int ow = 4 * (rng() % (2 * NN / 4 + 1)), oa = 4 * (rng() % (2 * NN / 4 + 1));
        for (int r = 0; r < MAXM + NN; r++) for (int c = 0; c < SSTR; c++) src[r][c] = rnd8();
        for (int r = 0; r < MAXM + 1; r++) for (int c = 0; c < DSTR; c++) dst[r][c] = 0x5A;
        for (int j = 0; j < NN; j++) bias[j] = (int32_t)(rng() % 20001) - 10000;
        npu_dma(&src[MAXM][ow], SSTR, B_W, NN, NN / 4, 0);
        npu_dma(&src[0][oa], SSTR, B_A, M, NN / 4, 0);
        npu_set_bias(bias); npu_set_quant(mult, shift, act);
        npu_run(M, F_QUANT);
        npu_dma(&dst[0][4], DSTR, B_Q, M, NN / 4, 1);
        npu_dma_wait();
        int e = 0;
        for (int r = 0; r < MAXM + 1; r++) for (int c = 0; c < DSTR; c++) {
            int8_t ref = 0x5A;
            if (r < M && c >= 4 && c < 4 + NN) {
                int32_t a = 0;
                for (int k = 0; k < NN; k++) a += (int32_t)src[r][oa + k] * src[MAXM + k][ow + c - 4];
                ref = requant_ref(a, bias[c - 4], mult, shift, act);
            }
            if (dst[r][c] != ref) e++;
        }
        puts_("dma trial "); putu(trial); puts_(" M="); putu(M); puts_(e ? " FAIL\n" : " PASS\n");
        err += e;
    }
    return err;
}
#endif

int main(void) {
    int err = 0, ntest = 0;
    puts_("selftest N="); putu(NN); puts_("\n");
    // Các trial bao gồm M=1/64, signed multiplier, shift=0/31 và dữ liệu -128.
    // So sánh cả accumulator trước quant lẫn byte sau quant để phân biệt lỗi hai pha.
    for (int trial = 0; trial < 24; trial++) {
        // 24 trial luân phiên ACT_NONE/RELU/SIG/TANH; M=1 và 64 kiểm biên đầu/cuối buffer.
        // Các trial khác chọn M xác định từ RNG, không dùng đồng hồ làm seed.
        // Multiplier âm kiểm tra signed datapath; shift=0 bỏ rounding, shift=31 kiểm biên 5 bit.
        int M = (trial == 0) ? 1 : (trial == 1) ? 64 : 1 + rng() % 64;
        int act = trial % 4;
        int mult = (trial % 5 == 0) ? 32767 : (int)(rng() % 32767) + 1;
        if (trial % 7 == 3) mult = -mult;
        int shift = (trial % 6 == 0) ? 0 : (int)(rng() % 24) + 8;
        if (trial == 5) { shift = 31; mult = 32767; }

        for (int i = 0; i < NN; i++) for (int j = 0; j < NN; j++) { W0[i][j] = rnd8(); W1[i][j] = rnd8(); }
        for (int m = 0; m < M; m++) for (int k = 0; k < 2 * NN; k++) A[m][k] = rnd8();
        for (int j = 0; j < NN; j++) bias[j] = (int32_t)(rng() % 20001) - 10000;
        // Ép cả A/W=-128 tạo tích dương 16384, bắt lỗi dùng INT8/unsigned cho tích.
        // Bias ngẫu nhiên [-10000,10000] kiểm cả cộng/trừ trước requant.
        if (trial == 2) { for (int m = 0; m < M; m++) for (int k = 0; k < 2 * NN; k++) A[m][k] = -128;
                          for (int i = 0; i < NN; i++) for (int j = 0; j < NN; j++) { W0[i][j] = -128; W1[i][j] = -128; } }

        // Golden cộng cả hai nửa K bằng int32_t; không bias, clamp hay activation ở đây.
        // Vì vậy sai CBUF và sai QBUF có thể cùng tăng e, không phải số hàng sai duy nhất.
        for (int m = 0; m < M; m++) for (int j = 0; j < NN; j++) {
            int32_t a = 0;
            for (int k = 0; k < NN; k++) a += (int32_t)A[m][k] * W0[k][j] + (int32_t)A[m][NN + k] * W1[k][j];
            acc_ref[m][j] = a;
        }

        // Mỗi chunk nạp W và lát A khác nhau; ABUF được ghi lại vì chỉ chứa NN feature.
        // Cast uint8_t trước shift để byte âm không sign-extend vào ba byte còn lại.
        for (int c = 0; c < 2; c++) {
            npu_load_w(c ? &W1[0][0] : &W0[0][0], NN);
            for (int m = 0; m < M; m++)
                for (int s = 0; s < NN / 4; s++) {
                    uint32_t w = 0;
                    for (int b = 0; b < 4; b++) w |= (uint32_t)(uint8_t)A[m][c * NN + 4 * s + b] << (8 * b);
                    npu_write_a(m, s, w);
                }
            // Chunk 0 overwrite CBUF và không quant; chunk 1 ACCUM|QUANT mới thêm bias.
            // Quy trình này bắt lỗi vô tình xóa tổng khi đổi W hoặc cộng bias ở mọi chunk.
            if (c == 0) {
                npu_run(M, 0);
            } else {
                npu_set_bias(bias);
                npu_set_quant(mult, shift, act);
                npu_run(M, F_ACCUM | F_QUANT);
            }
        }

        // Đọc CBUF bằng word signed rồi QBUF theo nhóm bốn byte.
        // requant_ref dùng cùng mult/shift/act; tách từng byte Q kiểm cả packing và dấu.
        int e = 0;
        for (int m = 0; m < M; m++) {
            for (int j = 0; j < NN; j++) {
                if (npu_read_c(m, j) != acc_ref[m][j]) e++;
            }
            for (int s = 0; s < NN / 4; s++) {
                uint32_t w = npu_read_q_word(m, s);
                for (int b = 0; b < 4; b++) {
                    int j = 4 * s + b;
                    int8_t ref = requant_ref(acc_ref[m][j], bias[j], mult, shift, act);
                    if ((int8_t)(w >> (8 * b)) != ref) e++;
                }
            }
        }
        // Log từng trial in M/act/mult/shift và PASS/FAIL; err cộng số phần tử sai.
        // ntest được tăng nhưng dòng cuối chỉ in RESULT; main trả 1 nếu có bất kỳ mismatch.
        err += e; ntest++;
        puts_("trial "); putu(trial); puts_(" M="); putu(M); puts_(" act="); putu(act);
        puts_(" mult="); putd(mult); puts_(" shift="); putu(shift);
        puts_(e ? " FAIL\n" : " PASS\n");
    }
#ifdef USE_DMA
    err += dma_test();
#ifdef USE_CONV
    err += conv_test();
#endif
#endif
    puts_(err ? "RESULT: FAIL\n" : "RESULT: ALL PASS\n");
    return err != 0;
}
