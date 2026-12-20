# =====================================================================
# run_soc_wave.do  -  xem waveform của "make soc-wave N=8 FW=selftest"
#
# Bước 1: sinh VCD (PicoRV32 + NPU Avalon-MM chạy firmware selftest)
#     make soc-wave N=8 FW=selftest      -> build_soc_N8/soc.vcd
#   tb_soc chỉ dump cây dut.u_npu (NPU + mảng u_sa), không dump CPU/RAM
#   để file không quá lớn.
# Bước 2: đổi VCD sang WLF
#     vcd2wlf build_soc_N8/soc.vcd build_soc_N8/soc.wlf
# Bước 3: mở WLF và chạy file này
#     vsim -view build_soc_N8/soc.wlf -do sim/run_soc_wave.do
#
# timescale của tb_soc là 1ns/1ps, clock 100 MHz (chu kỳ 10 ns).
# =====================================================================

quietly set NPU /tb_soc/dut/u_npu
quietly set SA  /tb_soc/dut/u_npu/u_sa

configure wave -signalnamewidth 1
configure wave -timelineunits ns
configure wave -namecolwidth 200
configure wave -valuecolwidth 110

# ---- 1. Clock / reset ---------------------------------------------------
add wave -noupdate -divider {Clock / reset}
add wave -noupdate -color Gold $NPU/clk
add wave -noupdate -color Gold $NPU/reset_n

# ---- 2. Giao tiếp Avalon-MM từ CPU (slave: readLatency=1, waitrequest=0)
add wave -noupdate -divider {Avalon-MM slave}
add wave -noupdate -radix hexadecimal $NPU/avs_address
add wave -noupdate                    $NPU/avs_write
add wave -noupdate -radix hexadecimal $NPU/avs_writedata
add wave -noupdate                    $NPU/avs_read
add wave -noupdate -radix hexadecimal $NPU/avs_readdata
add wave -noupdate                    $NPU/avs_readdatavalid
add wave -noupdate                    $NPU/avs_waitrequest

# ---- 3. Điều khiển: START -> busy -> done ------------------------------
add wave -noupdate -divider {Dieu khien}
add wave -noupdate -color Orange                  $NPU/start_req
add wave -noupdate -color Orange                  $NPU/busy
add wave -noupdate -color Orange                  $NPU/done
add wave -noupdate -color Orange -radix unsigned  $NPU/m_cnt
add wave -noupdate                                $NPU/accum_f
add wave -noupdate                                $NPU/quant_f

# ---- 4. Sequencer đưa hàng A vào mảng và nhận hàng C --------------------
add wave -noupdate -divider {Sequencer}
add wave -noupdate -radix unsigned $NPU/sent
add wave -noupdate -radix unsigned $NPU/recv
add wave -noupdate -color Cyan                      $SA/in_valid
add wave -noupdate -color Cyan -radix hexadecimal   $SA/a_in
add wave -noupdate -color {Lime Green}                    $SA/out_valid
add wave -noupdate -color {Lime Green} -radix hexadecimal $SA/c_out

# ---- 5. Hậu xử lý: (acc + bias) * QMULT >> QSHIFT -> clamp -> ACT -------
add wave -noupdate -divider {Hau xu ly (requant)}
add wave -noupdate                             $NPU/va
add wave -noupdate -radix unsigned             $NPU/arow
add wave -noupdate -radix decimal              "$NPU/prod\[0\]"
add wave -noupdate -radix decimal              "$NPU/prod\[1\]"
add wave -noupdate -radix decimal              $NPU/q_mult
add wave -noupdate -radix unsigned             $NPU/q_shift
add wave -noupdate -radix unsigned             $NPU/q_act
add wave -noupdate -radix hexadecimal          $NPU/q_row_data

# ---- 6. Hiển thị ----------------------------------------------------------
TreeUpdate [SetDefaultTree]
wave zoom full
view wave

# Cửa sổ gợi ý (lấy từ lần chạy mẫu; thời điểm đổi theo N và firmware, hãy
# tìm lại bằng "wave zoom full" rồi kéo vùng quanh lần start_req đầu tiên):
#   wave zoom range 24550ns 24800ns   ;# CPU ghi dữ liệu qua Avalon
#   wave zoom range 27980ns 28220ns   ;# start_req -> busy -> done
#   wave zoom range 1259900ns 1261us  ;# ACCUM + QUANT, a_in vào, c_out ra
echo "run_soc_wave.do: xong."
