# Fine-grained profile of the LeNet-5 NPU path (N=8, Verilator RTL sim, image 0)

Firmware: `fw/cnn_prof.c` (copy of `fw/cnn.c` with `rdcycle` counters around im2col, pooling and input
quantisation). Run: `make soc N=8 FW=cnn_prof FWFLAGS=-DNRUN=1`. Log: `results/cnn_prof_N8.log`.
Result unchanged: logits match golden (0/0 mismatches), `RESULT: ALL PASS`.

Total NPU-path cycles per image: 1,923,802 (CPU only: 13,254,803).

| Part | Cycles | Share |
|---|---:|---:|
| im2col conv1 | 550,109 | 28.6% |
| im2col conv2 | 366,529 | 19.1% |
| pool conv1 | 105,006 | 5.5% |
| pool conv2 | 37,765 | 2.0% |
| input quantisation | 25,901 | 1.3% |
| other loop/glue ("other" minus the above) | 126,745 | 6.6% |
| weight writes (MMIO) | 279,357 | 14.5% |
| activation writes (MMIO) | 257,523 | 13.4% |
| run + poll | 141,576 | 7.4% |
| result reads | 33,291 | 1.7% |

## Upper bounds (assumptions, not measurements)

Amdahl on the measured split. The 80% and 75% removal rates are assumptions.

| Scenario | Cycles | vs now | vs CPU only |
|---|---:|---:|---:|
| now | 1,923,802 | 1.0x | 6.9x |
| hardware im2col, 80% removed | 1,190,492 | 1.6x | ~11x |
| hardware im2col, 100% removed | 1,007,164 | 1.9x | ~13x |
| + hardware pooling (ideal) | 864,393 | 2.2x | ~15x |
| DMA only, 75% of transfers removed | 1,496,174 | 1.3x | ~9x |
| im2col + pooling (80%) + DMA (75%) | 648,647 | 3.0x | ~20x |
| all ideal (ceiling) | 294,222 | 6.5x | ~45x |

None of the three directions is implemented; these are bounds, not results.
