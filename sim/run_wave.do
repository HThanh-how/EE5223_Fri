# =====================================================================
# run_wave.do  -  xem waveform của "make wave N=8" trong ModelSim / Questa
#
# Bước 1: sinh VCD (Verilator, 26 testcase unit test của mảng systolic)
#     make wave N=8                      -> ./sa_top.vcd
# Bước 2: đổi VCD sang WLF (định dạng gốc của ModelSim, mở nhanh hơn)
#     vcd2wlf sa_top.vcd sa_top.wlf
# Bước 3: mở WLF và chạy file này
#     vsim -view sa_top.wlf -do sim/run_wave.do
#
# Ghi chú: Verilator ghi top scope là "TOP", module sa_top nằm ngay dưới.
# VCD dùng timescale 1 ps và mỗi nửa chu kỳ clock = 1 đơn vị, nên
# 1 chu kỳ = 2 ps (không phải thời gian thật, chỉ là thứ tự sự kiện).
# =====================================================================

quietly set TOP /TOP/sa_top

configure wave -signalnamewidth 1
configure wave -timelineunits ps
configure wave -namecolwidth 190
configure wave -valuecolwidth 110

# ---- 1. Clock và reset -------------------------------------------------
add wave -noupdate -divider {Clock / reset}
add wave -noupdate -color Gold -label clk   $TOP/clk
add wave -noupdate -color Gold -label rst_n $TOP/rst_n

# ---- 2. Nạp weight (weight-stationary): w_we phải lên 1 trong 2N cycle -
add wave -noupdate -divider {Nap weight}
add wave -noupdate -color Orange                  $TOP/w_we
add wave -noupdate -color Orange -radix unsigned  $TOP/w_widx
add wave -noupdate -color Orange -radix hexadecimal $TOP/w_wdata

# ---- 3. Đưa input vào mảng: mỗi cycle một hàng A (N byte INT8) ---------
add wave -noupdate -divider {Input A}
add wave -noupdate -color Cyan                      $TOP/in_valid
add wave -noupdate -color Cyan -radix hexadecimal   $TOP/a_in

# ---- 4. Kết quả C = A x W: mỗi cycle một hàng, N cột INT32 -------------
add wave -noupdate -divider {Ket qua C}
add wave -noupdate -color {Lime Green}                    $TOP/out_valid
add wave -noupdate -color {Lime Green} -radix hexadecimal $TOP/c_out

# ---- 5. Bên trong mảng: weight đứng yên trong PE[0][0..1] --------------
add wave -noupdate -divider {Ben trong mang (PE hang 0)}
add wave -noupdate -radix decimal "$TOP/w\[0\]\[0\]"
add wave -noupdate -radix decimal "$TOP/w\[0\]\[1\]"
add wave -noupdate -radix decimal "$TOP/a_bus\[0\]\[0\]"
add wave -noupdate -radix decimal "$TOP/a_bus\[0\]\[1\]"
add wave -noupdate -radix decimal "$TOP/ps_bus\[1\]\[0\]"

# ---- 6. Hiển thị --------------------------------------------------------
TreeUpdate [SetDefaultTree]
# ca test dau tien (identity, M=8) nam trong khoang dau; N=8 nap 16 word weight nen in_valid bat dau muon hon N=4
wave zoom range 0ps 220ps
view wave
echo "run_wave.do: xong. Dat cursor o canh len dau tien cua in_valid va out_valid de do do tre 2N-1 = 15 cycle (N=8)."
