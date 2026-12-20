import re, os, html
import anim
t=open("index.html",encoding="utf-8").read()   # already blue-restyled template (4-slide trial)
pre=t[:t.index('<div class="deck">')+len('<div class="deck">')]
post=t[t.index('</div>\n\n<script>'):]
# strip trial's pes script
post=re.sub(r'<script>\(function\(\)\{var g=document.getElementById\(\'pes\'\).*?</script>\n','',post,flags=re.S)

d=open(r"D:\Phd\EE5223_Fri\proj\slides\deck_n3\index.html",encoding="utf-8").read()
d=d[d.index('<div class="deck">'):d.index('id="ctl"')]
secs=re.split(r'(?=<section class="slide)',d)[1:]
def imgs(i): return [re.sub(r'class="rv" ','',x) for x in re.findall(r'<img[^>]*>',secs[i-1])]
def svgs(i): return re.findall(r'<svg.*?</svg>',secs[i-1],flags=re.S)

css='''
  .slide{align-items:stretch}
  .slide--c{display:flex;flex-direction:column;justify-content:center;gap:clamp(12px,2.6vh,26px)}
  .slide--c .slide__heading{max-width:34ch;font-size:clamp(28px,4vw,48px)}
  .bl{list-style:none;display:grid;gap:clamp(8px,1.6vh,16px);font-size:clamp(17px,1.9vw,23px);line-height:1.4;color:var(--text);max-width:70ch}
  .bl li{padding-left:22px;position:relative}.bl li::before{content:'';position:absolute;left:0;top:.62em;width:8px;height:8px;border-radius:50%;background:var(--accent)}
  .bl b{color:#fff}.dim{color:var(--text-dim)}
  .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}
  .card{border:1px solid var(--border);background:rgba(20,50,140,.35);border-radius:14px;padding:16px 18px;font-size:clamp(15px,1.5vw,18px);line-height:1.4;color:var(--text-dim)}
  .card b{display:block;color:#fff;font-size:1.15em;margin-bottom:4px}
  .card .n{font:600 13px var(--font-mono);color:var(--accent);display:block;margin-bottom:6px}
  .card.hl{background:rgba(26,115,255,.45);border-color:var(--border-bright)}
  table.t{border-collapse:collapse;width:100%;font-size:clamp(14px,1.5vw,18px)}
  table.t th{font:600 13px var(--font-mono);color:var(--accent);text-align:left;padding:8px 12px;border-bottom:1px solid var(--border-bright)}
  table.t td{padding:8px 12px;border-bottom:1px solid var(--border);color:var(--text)}
  table.t td:first-child{font-family:var(--font-mono);color:#fff;font-weight:600}
  table.t .ok{color:var(--ok);font-weight:600}
  pre.code{font:500 clamp(12px,1.35vw,16.5px)/1.55 var(--font-mono);background:#030a30;border:1px solid var(--border);border-radius:12px;padding:14px 18px;overflow:auto;color:#dbe8ff;margin:0}
  pre.code .c{color:#7c93c8}
  .two{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:clamp(18px,3vw,40px);align-items:center}
  .fig{width:100%}.fig svg{width:100%;height:auto;max-height:56dvh;display:block}.fig img{max-width:100%;max-height:52dvh;border-radius:10px;display:block}
  .cap{font-size:clamp(14px,1.4vw,17px);color:var(--text-dim)}
  .flow{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
  .flow .n{background:rgba(20,50,140,.55);border:1px solid var(--border);border-radius:10px;padding:10px 14px;font-size:clamp(14px,1.5vw,18px);color:#fff;font-weight:600}
  .flow .n.hi{background:#1a73ff;border-color:#5ac8fa}.flow .a{color:var(--accent)}
  .big{font:700 clamp(40px,7vw,96px)/1 var(--font-display);color:var(--accent);letter-spacing:-.03em}
'''
S=[]
def sec(label,head,inner,cls="slide--c"):
    S.append(f'  <section class="slide {cls}">\n    <p class="slide__label reveal">{label}</p>\n    <h2 class="slide__heading reveal">{head}</h2>\n    {inner}\n  </section>\n')
def ul(items): return '<ul class="bl reveal">'+''.join(f'<li>{x}</li>' for x in items)+'</ul>'
def cards(items,cls=""): return '<div class="cards reveal">'+''.join(f'<div class="card {c}"><b>{h}</b>{b}</div>' for h,b,c in items)+'</div>'
def table(head,rows): return '<table class="t reveal"><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</table>'
def code(txt): return '<pre class="code reveal">'+txt+'</pre>'
def flow(nodes):
    o=[]
    for i,nd in enumerate(nodes):
        x,hi=nd[0],nd[1]; v=f'<small class="v">{nd[2]}</small>' if len(nd)>2 else ''
        o.append(f'<span class="n{" hi" if hi else ""}" style="--i:{i}">{x}{v}</span>')
        if i<len(nodes)-1: o.append('<span class="a">→</span>')
    return '<div class="flow glow reveal">'+''.join(o)+'</div>'
def fig(x,cap=""): return f'<div class="fig reveal">{x}</div>'+(f'<p class="cap reveal">{cap}</p>' if cap else '')

# 1 title
S.append('''  <section class="slide slide--title">
    <p class="slide__label reveal">Đại học Bách Khoa TP.HCM · EE5223 · Nhóm 5</p>
    <h1 class="slide__hero reveal" style="max-width:16ch">Bộ tăng tốc ma trận INT8 Systolic Array</h1>
    <p class="slide__body reveal">Từ mô hình mạng nơ-ron đến phần cứng: tích hợp vào SoC RISC-V cho CNN LeNet-5 và LSTM trên DE10-Nano.</p>
    <p class="slide__meta reveal"><span>GVHD: TS. Trương Quang Vinh</span><span>Phạm Tuấn An, Phạm Huy Thanh, Vũ Tiến Giang</span></p>
  </section>
''')
# 2 roadmap
sec("Nội dung","Từ mô hình đến phần cứng, bảy phần",cards([("Mô hình","LeNet-5, LSTM; vì sao cần tăng tốc",""),("Lượng tử INT8","float32 → INT8, thuật toán PTQ",""),("im2col → GEMM","đưa tích chập về nhân ma trận",""),("Phần cứng","sơ đồ khối, PE, skew/de-skew",""),("Avalon-MM + SRAM","thanh ghi, bộ đệm, waveform",""),("Kiểm chứng","testcase, waveform, ModelSim run.do",""),("Kết quả","mô phỏng và chạy thật trên board","hl")]))
# 3 problem
sec("Phần 1 · Mô hình","CPU RISC-V chạy một ảnh LeNet-5 mất 19,46 triệu chu kỳ",
 '<div class="two"><div><div class="big reveal">6,74×</div><p class="cap reveal">LeNet-5 nhanh hơn khi có NPU, đo trên board</p></div>'+anim.bars([("CPU thuần",19.46,"19,46 triệu",False),("CPU + NPU N=8",2.89,"2,89 triệu",True)])+'</div>'
 +ul(["Mạng chủ yếu là <b>phép nhân ma trận (GEMM)</b>; CPU không có đơn vị nhân ma trận.","Ý tưởng: mọi lớp thành GEMM INT8 chạy trên một <b>mảng systolic</b>; CPU chỉ nạp dữ liệu và gọi START."]))

# 4 lenet
sec("Phần 1 · Mô hình","LeNet-5: mỗi lớp là một phép GEMM",flow([("Ảnh 28×28",0),("Conv1",1),("Pool",0),("Conv2",1),("Pool",0),("FC1",1),("FC2",1),("FC3",1)])
 +table(["Lớp","M (hàng)","K","C","Kp (bội 8)","Cp"],[("Conv1","576","25","6","32","8"),("Conv2","64","150","16","152","16"),("FC1","1","256","120","256","120"),("FC2","1","120","84","120","88"),("FC3","1","84","10","88","16")])
 +'<p class="cap reveal">Xanh: GEMM INT8 + bias + requant + ReLU trên NPU. Pool, im2col, flatten chạy trên CPU. Kp, Cp là số đã đệm 0 lên bội của 8.</p>')
# 5 lstm
sec("Phần 1 · Mô hình","LSTM: mỗi bước thời gian là một GEMM",flow([("x_t (28) + h (16) + đệm",0),("GEMM trên NPU",1),("cổng i, f, g, o",0),("CPU cập nhật c, h",0)])
 +ul(["Mỗi ảnh MNIST = <b>28 bước × 28 đặc trưng</b>; hidden H = 16.","Batch 16 ảnh dùng chung một GEMM: nhanh hơn <b>16,0×</b> (đo trên board).","N=8: 48 lần chạy NPU mỗi bước, 1.344 lần cho một batch."]))
# 6 ptq
sec("Phần 2 · Lượng tử INT8","Lượng tử hóa đối xứng: một thang đo cho mỗi tensor",fig(anim.quant_line())+ul(["Thang đo: <b>s = max|x| / 127</b>, zero-point = 0.","Lượng tử: <b>q = clamp(round(x / s), −127, 127)</b>."]))
sec("Phần 2 · Lượng tử INT8","Ví dụ một trọng số và đổi thang đầu ra",'<div class="two"><div>'+code('<span class="c"># scripts/quantize.py</span>\ns = np.abs(x).max() / 127\nq = np.clip(np.floor(x/s + 0.5),\n            -127, 127).astype(np.int8)\n\n<span class="c"># w = 0,42; max|w| = 0,80</span>\ns = 0,80 / 127 = 0,0063\nq = round(66,7) = 67\n67 × 0,0063 = 0,422')+'</div><div>'+ul(["Bias sang INT32 cùng thang với a·w.","Đổi thang đầu ra: <b>≈ mult / 2^shift</b>.","PTQ: không train lại. LeNet-5 INT8 đạt <b>98,85%</b>."])+'</div></div>')

# 7 requant
sec("Phần 2 · Lượng tử INT8","Requantize trong phần cứng: INT32 về INT8",flow([("acc",0,"900"),("+ bias[j]",0,"1000"),("× QMULT",1,"10.713.000"),("+ 2^(sh−1)",0,"10.844.072"),(">>> QSHIFT",0,"41"),("clamp",0,"41"),("ReLU",1,"41")])
 +code('y = ACT( clamp8( ((acc + bias[j]) · QMULT + 2^(QSHIFT−1)) >>> QSHIFT ) )')
 +'<p class="cap reveal">Ví dụ QMULT = 10713, QSHIFT = 18, bias = 100. Phần cứng chỉ nhân và dịch; sigmoid/tanh tra bảng LUT 256 phần tử.</p>')

# 8 im2col concept (static svg)
def i2c():
    cell=40;o='<svg viewBox="0 0 900 330" aria-label="im2col"><defs><marker id="m8" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path d="M1 1L9 5L1 9z" fill="#5ac8fa"/></marker></defs>'
    for r in range(7):
        for c in range(7):
            hi=(r<3 and 4<=c<7)
            o+=f'<rect x="{c*cell}" y="{r*cell+10}" width="{cell-3}" height="{cell-3}" rx="6" fill="{"#1a73ff" if hi else "#0b2070"}" stroke="#1b3a9a"/><text x="{c*cell+cell/2-1}" y="{r*cell+10+cell/2+4}" text-anchor="middle" font-size="13" fill="#e8f0ff" font-family="JetBrains Mono,monospace">{r}{c}</text>'
    o+='<text x="0" y="305" font-size="16" fill="#a9c4f5">ảnh 7×7, kernel 3×3: cửa sổ ở vị trí (0, 4)</text>'
    mx=420
    for k in range(5):
        for j in range(9):
            ky,kx=divmod(j,3);v=f'{ky}{k+kx}';hi=(k==4)
            o+=f'<rect x="{mx+j*48}" y="{40+k*38}" width="45" height="34" rx="6" fill="{"#1a73ff" if hi else "#0b2070"}" stroke="#1b3a9a"/><text x="{mx+j*48+22}" y="{40+k*38+22}" text-anchor="middle" font-size="14" fill="#e8f0ff" font-family="JetBrains Mono,monospace">{v}</text>'
    o+=f'<text x="{mx}" y="26" font-size="16" fill="#a9c4f5">ma trận X: mỗi cửa sổ là một hàng (K = 9)</text><text x="{mx}" y="260" font-size="16" fill="#a9c4f5">… 25 hàng (5×5 vị trí cửa sổ)</text>'
    o+=f'<path d="M290 40 C350 40 360 {40+4*38+17} 410 {40+4*38+17}" fill="none" stroke="#5ac8fa" stroke-width="3" marker-end="url(#m8)"/></svg>'
    return o
sec("Phần 3 · CNN, im2col, GEMM","im2col: mỗi cửa sổ tích chập thành một hàng",fig(anim.im2col())+'<p class="cap reveal">LeNet-5 conv1: 576 cửa sổ, K = 25 → X[576×25] · W[25×6] = Y[576×6]. Tích chập đã thành một GEMM.</p>')
# 9 im2col algo
sec("Phần 3 · CNN, im2col, GEMM","Thuật toán im2col trong firmware",code('<span class="c">// fw/cnn.c: conv1, ảnh 28×28 → X[576][25]</span>\nfor (y = 0; y &lt; 24; y++)\n  for (x = 0; x &lt; 24; x++)\n    for (ky = 0; ky &lt; 5; ky++)\n      for (kx = 0; kx &lt; 5; kx++)\n        X[y*24+x][ky*5+kx] = img[(y+ky)*28 + (x+kx)];\n<span class="c">// cả lớp là một GEMM trên NPU</span>\nY = ReLU( requant( X · W_conv1 + b ) )   <span class="c">// [576×25]·[25×6]</span>')
 +ul(["Dữ liệu nhân bản ≈ 18 lần (14.400 so với 784 byte), đổi lại <b>một</b> mảng GEMM cho mọi lớp.","Đệm 0: K = 25 → 32, C = 6 → 8, không đổi kết quả."]))
# 10 tiling
sec("Phần 3 · CNN, im2col, GEMM","Chia tile: GEMM lớn chạy trên mảng N×N",fig(anim.tiling())+'<p class="cap reveal">Ví dụ conv2: 19 đoạn K × 2 tile cột = <b>38 lần chạy NPU</b> (N = 8, DEPTH = 64 hàng).</p>')
sec("Phần 3 · CNN, im2col, GEMM","Ba kiểu ghi CTRL cho các đoạn K",table(["Đoạn K","CTRL ghi vào NPU","Ý nghĩa"],[("đầu tiên","START","ghi đè CBUF, bỏ kết quả cũ"),("giữa","START | ACCUM","cộng thêm vào CBUF (INT32)"),("cuối","START | ACCUM | QUANT","cộng nốt, bias + requant + ACT → QBUF")]))

# 11 system
sec("Phần 4 · Phần cứng","SoC: CPU RISC-V và NPU nối qua Avalon-MM",fig(anim.soc()))

# 12 systolic
sec("Phần 4 · Phần cứng","Mảng systolic: a chảy sang phải, psum chảy xuống",'<div class="two"><div class="fig reveal">'+anim.systolic()+'</div>'+ul(["<b>Weight-stationary:</b> W nạp một lần, đứng yên trong PE.","<b>a</b> chảy sang phải, <b>psum</b> chảy xuống.","Hàng C đầu tiên ra sau <b>2N − 1</b> chu kỳ."])+'</div>')
sec("Phần 4 · Phần cứng","Skew và de-skew: căn thời gian cho mảng",fig(anim.skew())+ul(["<b>Skew:</b> hàng i của A vào trễ i chu kỳ.","<b>De-skew:</b> cột kết quả ra lệch nhau, căn lại thành một hàng C mỗi chu kỳ."]))

# 13 PE
sec("Phần 4 · Phần cứng","Một PE: nhân, cộng, chuyển tiếp",'<div class="two"><div class="fig reveal">'+anim.pe_detail()+'</div><div>'+code('a_out    &lt;= a_in\npsum_out &lt;= psum_in + a_in × w')+ul(["Nhân INT8 × INT8 có dấu, cộng dồn INT32.","A[m][k] tới PE(k, j) ở chu kỳ <b>m + k + j</b>."])+'</div></div>')

# 14 npu_avmm
sec("Phần 4 · Phần cứng","Bên trong npu_avmm: bốn bộ đệm và thanh ghi",'<div class="two"><div class="fig reveal">'+anim.memmap()+'</div><div>'+ul(["Ghi W/A chỉ khi <b>!busy</b>.","CBUF và QBUF chỉ đọc; chỉ sequencer ghi.","Không có byteenable: ghi đủ word 32 bit (4 byte INT8 little-endian)."])+'</div></div>')

# 15a registers
sec("Phần 5 · Avalon-MM và SRAM","Thanh ghi điều khiển của NPU",table(["Offset","Tên","R/W","Chức năng"],[("0x00","CTRL","W","bit0 START · bit1 xóa done · bit2 ACCUM · bit3 QUANT"),("0x04","STATUS","R","bit0 busy · bit1 done · bit2 err"),("0x08","M","RW","số hàng đầu vào (1 … DEPTH)"),("0x0C","CYCLES","R","số chu kỳ busy của lần chạy gần nhất"),("0x10","INFO","R","(DEPTH, N): firmware tự kiểm cấu hình"),("0x14","QMULT","W","nhân INT16 có dấu cho requant"),("0x18","QSHIFT","W","dịch phải 0 … 31"),("0x1C","ACT","W","0 không · 1 ReLU · 2 sigmoid · 3 tanh"),("0x40","BIAS[j]","W","INT32, địa chỉ 0x40 + 4j")]))
# 16 avalon
S.append('  <section class="slide slide--c">\n    <p class="slide__label reveal">Phần 5 · Avalon-MM và SRAM</p>\n    <h2 class="slide__heading reveal">Ghi một word: avs_write lên đúng một chu kỳ</h2>\n    '+fig(imgs(16)[0])+ul(["Ghi vào 0x4000 (WEIGHT): <b>avs_address = 0x1000</b> (word), <b>avs_writedata</b> = 4 trọng số INT8.","<b>avs_waitrequest</b> luôn 0; đọc trả dữ liệu sau 1 chu kỳ (readLatency = 1)."])+'\n  </section>\n')
# 17 buffer test
sw=svgs(17)
sec("Phần 5 · Avalon-MM và SRAM","Kiểm tra bộ đệm trọng số: 4 word nạp ma trận đơn vị",fig(sw[0],"Dữ liệu thật từ VCD của sa_top (N=4): w_we lên 4 chu kỳ, w_widx = 0…3, mỗi word là một hàng của W."))
sec("Phần 5 · Avalon-MM và SRAM","Kiểm tra đọc bộ đệm: dữ liệu về sau 1 chu kỳ",fig(sw[1],"Giao thức đọc (vẽ theo RTL, minh họa): đọc liên tiếp STATUS, QBUF[0], QBUF[1]."))
# 18 testcases
sec("Phần 6 · Kiểm chứng","Unit test mảng systolic: 26 ca so với GEMM số nguyên",table(["Testcase","Dữ liệu","Bắt lỗi gì"],[("identity","W = I, 8 hàng","sai thứ tự lane, đổi chỗ cột"),("single-row","M = 1","lỗi fill/drain"),("random-back2back","M = 32, liên tục","thông lượng 1 hàng/chu kỳ"),("random-gaps","M = 32, bỏ 1/3 chu kỳ","valid đúng khi có bubble"),("extreme-neg","tất cả −128","tràn tích lũy"),("extreme-mix","−128/−127 × 126/127","nhân có dấu"),("random-sweep ×20","M = 1…40, gap 0/2/3","biên M, ngẫu nhiên")]))
sec("Phần 6 · Kiểm chứng","Test trên SoC: so với golden NumPy/C",table(["Firmware","Dữ liệu","Kiểm tra"],[("selftest","24 trial ngẫu nhiên","bias, requant, ReLU/σ/tanh khớp C"),("gemm_demo","M = 1, 8, 32, 64","GEMM qua Avalon, tile hàng"),("cnn","8 ảnh MNIST","5 lớp LeNet-5 khớp golden"),("lstm","16 ảnh, batch 1 và 16","28 bước, cổng LUT")])+'<p class="cap reveal">Mỗi ca in PASS/FAIL; sai thì make báo lỗi.</p>')
# 19 sa wave
sec("Phần 6 · Kiểm chứng","Waveform mảng systolic: hàng C đầu ra sau 2N − 1 chu kỳ",fig(svgs(19)[0])+ul(["<b>w_we</b> 4 chu kỳ nạp W; <b>in_valid</b> đưa mỗi chu kỳ một hàng A.","<b>out_valid</b> kéo dài 8 chu kỳ, mỗi chu kỳ một hàng C (N=4: trễ 7)."]))
sec("Phần 6 · Kiểm chứng","SoC: START → busy → done",fig(imgs(20)[0])+ul(["<b>start_req</b> lên 1 chu kỳ, <b>busy</b> lên; sau khi qua mảng, <b>done</b> lên và firmware đọc STATUS."]))
sec("Phần 6 · Kiểm chứng","SoC: ACCUM + QUANT, dữ liệu vào và ra",fig(imgs(21)[0])+ul(["<b>accum_f</b> và <b>quant_f</b> cùng lên: cộng dồn vào CBUF rồi requant.","Sau độ trễ mảng, <b>out_valid</b> bật và <b>c_out</b> trả INT32 từng hàng."]))
sec("Phần 6 · Kiểm chứng","SoC: đường ống requant",fig(imgs(22)[0])+ul(["<b>prod[j]</b> = (acc + bias) · QMULT, 48 bit; <b>q_row_data</b> = 4 byte INT8 sau dịch, clamp, ReLU."]))
# 23-24 run.do
sec("Phần 6 · Kiểm chứng","ModelSim run.do cho make wave N=8",flow([("make wave N=8",0),("vcd2wlf sa_top.vcd sa_top.wlf",0),("vsim -view … -do sim/run_wave.do",1)])
 +code('quietly set TOP /TOP/sa_top\nconfigure wave -namecolwidth 190 -timelineunits ps\nadd wave -color Gold $TOP/clk $TOP/rst_n\nadd wave -color Orange -radix hex $TOP/w_wdata\nadd wave -color Cyan -radix hex $TOP/a_in\nadd wave -color {Lime Green} -radix hex $TOP/c_out\nadd wave -radix decimal "$TOP/w\\[0\\]\\[0\\]"\nwave zoom range 0ps 220ps')
 +'<p class="cap reveal">Đo độ trễ: đặt cursor ở cạnh lên đầu tiên của in_valid và out_valid; N=8 cho 15 chu kỳ = 2N − 1.</p>')
sec("Phần 6 · Kiểm chứng","ModelSim run.do cho make soc-wave N=8 FW=selftest",flow([("make soc-wave N=8 FW=selftest",0),("vcd2wlf soc.vcd soc.wlf",0),("vsim -view … -do sim/run_soc_wave.do",1)])
 +code('quietly set NPU /tb_soc/dut/u_npu\nquietly set SA  /tb_soc/dut/u_npu/u_sa\nadd wave -radix hex $NPU/avs_address $NPU/avs_write $NPU/avs_writedata\nadd wave -color Orange $NPU/start_req $NPU/busy $NPU/done\nadd wave -color Cyan $SA/in_valid -radix hex $SA/a_in\nadd wave -color {Lime Green} $SA/out_valid -radix hex $SA/c_out\nadd wave -radix hex $NPU/q_row_data')
 +'<p class="cap reveal">Clock 100 MHz. Selftest dài, nên wave zoom quanh start_req.</p>')
# 25 sim results
sec("Phần 7 · Kết quả","Kết quả mô phỏng: toàn bộ PASS",table(["Kiểm tra","Cấu hình","Kết quả"],[("Unit test mảng (sa_top)","N=4, N=8","26 ca, <span class='ok'>ALL PASS</span>"),("GEMM demo (PicoRV32 + NPU)","N=4, N=8","M = 1, 8, 32, 64: <span class='ok'>0 sai</span>"),("Selftest hậu xử lý","N=4, N=8","24 trial: <span class='ok'>ALL PASS</span>"),("LeNet-5 INT8","N=4 / N=8","8/8 ảnh; tăng tốc <span class='ok'>3,86× / 6,89×</span>"),("LSTM INT8 (batch 16)","N=4 / N=8","16/16 ảnh; tăng tốc <span class='ok'>9,19× / 16,38×</span>")]))
# 25b speedup chart
sec("Phần 7 · Kết quả","Tăng tốc: mô phỏng và đo trên board",anim.bars([("LeNet-5 sim N=4",3.86,"3,86×",False),("LeNet-5 sim N=8",6.89,"6,89×",False),("LeNet-5 board N=8",6.74,"6,74×",True),("LSTM b16 sim N=4",9.19,"9,19×",False),("LSTM b16 sim N=8",16.38,"16,38×",False),("LSTM b16 board N=8",16.0,"16,0×",True)])+'<p class="cap reveal">Thanh sáng: đo trên board. LSTM batch 1 trên board: 3,15×.</p>')
# 26 board
S.append('  <section class="slide slide--c">\n    <p class="slide__label reveal">Phần 7 · Kết quả</p>\n    <h2 class="slide__heading reveal">Chạy thật trên DE10-Nano</h2>\n    <div class="two"><div class="fig reveal">'+imgs(26)[0]+'</div>'+ul(["Self-test: <b>24/24 PASS</b>.","LeNet-5: 8/8 ảnh đúng, <b>6,74×</b> (19,46 → 2,89 triệu chu kỳ).","LSTM: 16/16 đúng, batch 1 <b>3,15×</b>, batch 16 <b>16,0×</b>.","3.699 ALM; hold slack +0,015 ns."])+'</div>\n  </section>\n')

# 27 conclusion
sec("Tổng kết","Kết luận và hướng phát triển",'<div class="two"><div>'+ul(["Đưa CNN và LSTM về GEMM INT8 trên một mảng systolic N×N.","NPU nhỏ gọn: Avalon-MM, hậu xử lý trong phần cứng, 3.699 ALM.","Kiểm chứng: unit test, SoC test, waveform, chạy thật.","Tăng tốc đo trên board: <b>6,74×</b> (LeNet-5), <b>16,0×</b> (LSTM)."])+'</div><div>'+ul(["im2col, pooling, cell LSTM còn chạy trên CPU.","Mới đo trên board với PicoRV32; cần đo thêm Nios V.","Thử N lớn hơn, batch lớn hơn; lượng tử theo kênh."])+'</div></div><p class="slide__label reveal">Cảm ơn thầy và các bạn đã lắng nghe. Q&amp;A</p>')

SH=open(r"C:\Users\Admin\AppData\Local\Temp\claude\s\341570546415\scratchpad\shd\threebg.js",encoding="utf-8").read().replace("</script","<\\/script")
FX=open(r"C:\Users\Admin\AppData\Local\Temp\claude\s\341570546415\scratchpad\shd\fx.js",encoding="utf-8").read()
pre2=pre.replace('<div class="deck">','<div id="stage" data-kind="title" style="display:none"></div><canvas id="sh-title" width="1280" height="720"></canvas><canvas id="fx" width="1280" height="720"></canvas>\n<div class="deck">')
post2=post.replace("</body>","<script>"+SH+"</script><script>"+FX+"</script><script>(function(){function k(key){document.body.dispatchEvent(new KeyboardEvent('keydown',{key:key,bubbles:true}))}addEventListener('click',function(e){if(e.button!==0||e.target.closest('button,a,input,textarea,.deck-panel,.deck-dots,pre,.table-scroll'))return;k('ArrowRight')});addEventListener('contextmenu',function(e){if(e.target.closest('.deck-panel,.deck-dots'))return;e.preventDefault();k('ArrowLeft')})})();</script></body>")
open("full.html","w",encoding="utf-8").write(pre2.replace("</style>\n</head>",css+anim.CSS.replace('#shbg','#sh-title').replace('#fxc','#fx')+"</style>\n</head>")+"\n\n"+''.join(S)+post2)
print(len(S),"slides")
