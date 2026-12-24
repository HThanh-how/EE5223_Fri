# DMA, hardware im2col and max-pooling

New RTL, the NPU core `npu_avmm` is unchanged:

- `rtl/npu_dma.sv` (`npu_dma_avmm`): wraps the NPU, adds a 2-D block DMA with its own Avalon-MM master.
- `rtl/npu_conv.sv`: 2 KiB feature-map buffer, im2col address generator, 2x2 max-pooling.

While one of these units runs, accesses to the NPU window are held with waitrequest, so the
firmware does not poll them. Firmware switches: `-DUSE_DMA`, `-DUSE_DMA -DUSE_CONV`.
Without them the original firmware runs unchanged on the new hardware.

    make soc N=8 FW=cnn FWFLAGS="-DUSE_DMA -DUSE_CONV"      # remove build_soc_N8/cnn.hex first if FWFLAGS changed

## DE10-Nano, PicoRV32, N=8, 50 MHz

LeNet-5, average of 8 images. The same FPGA build runs all three firmwares.

| Firmware | CPU only (cycles) | NPU path (cycles) | NPU path (ms) | Speedup |
|---|---:|---:|---:|---:|
| no DMA | 19,300,173 | 2,969,190 | 59.4 | 6.50x |
| DMA | 19,240,932 | 2,265,666 | 45.3 | 8.49x |
| DMA + im2col + pooling | 19,207,787 | 580,358 | 11.6 | 33.09x |

LSTM (DMA only applies): batch 1 4.78x, batch 16 26.47x.
All runs: 0 mismatches against the integer golden model, `RESULT: ALL PASS`.
Logs: `de10/reports/board/picorv32_dma_conv_*.log`.

Quartus: 4,195 ALMs, 286 M10K, 52 DSP; worst setup slack of the 50 MHz clock 7.620 ns, no negative slack
(`de10/reports/picorv32_dma_conv/`).

The DMA uses the second port of the on-chip RAM. A first build shared port s1 between CPU and DMA;
the arbiter made the CPU-only run 17 % slower (22.6M cycles), which would inflate the speedup.

## Verilator, N=8

| Firmware | NPU path (cycles) | Speedup |
|---|---:|---:|
| no DMA | 1,923,665 | 6.89x |
| DMA | 1,498,594 | 8.80x |
| DMA + im2col + pooling | 384,902 | 34.35x |

`fw/selftest.c` also checks random strided DMA transfers (including the gaps between rows) and six
conv + pooling configurations; it passes for N = 4, 8, 16, and for N = 8 with the FPGA RTL and random
bus wait states (`de10/sim/run_pico_sim.sh`).

## Limits

- The array itself is busy for only 3.3 % of the NPU path; the rest is per-tile CPU setup and transfers.
- Pooling is 2x2, stride 2, even input width. A feature map must fit in the 2 KiB buffer.
- Only the PicoRV32 system has the DMA; the Nios V system still uses the plain NPU.
