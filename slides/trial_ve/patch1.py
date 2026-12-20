import re
s=open("mk_full.py",encoding="utf-8").read()
def block(a,b,new):
    global s
    i=s.index(a); j=s.index(b)
    s=s[:i]+new+"\n"+s[j:]
s=s.replace("import re, os, html","import re, os, html, anim\nfrom anim import fig_dummy") if False else s.replace("import re, os, html","import re, os, html\nimport anim")
# flow with glow/vals
i=s.index("def flow(nodes):"); j=s.index("def fig(")
s=s[:i]+'''def flow(nodes):
    o=[]
    for i,nd in enumerate(nodes):
        x,hi=nd[0],nd[1]; v=f'<small class="v">{nd[2]}</small>' if len(nd)>2 else ''
        o.append(f'<span class="n{" hi" if hi else ""}" style="--i:{i}">{x}{v}</span>')
        if i<len(nodes)-1: o.append('<span class="a">→</span>')
    return '<div class="flow glow reveal">'+''.join(o)+'</div>'
'''+s[j:]
block("# 3 problem","# 4 lenet",'''# 3 problem
sec("Phần 1 · Mô hình","CPU RISC-V chạy một ảnh LeNet-5 mất 19,46 triệu chu kỳ",
 '<div class="two"><div><div class="big reveal">6,74×</div><p class="cap reveal">LeNet-5 nhanh hơn khi có NPU, đo trên board</p></div>'+anim.bars([("CPU thuần",19.46,"19,46 triệu",False),("CPU + NPU N=8",2.89,"2,89 triệu",True)])+'</div>'
 +ul(["Mạng chủ yếu là <b>phép nhân ma trận (GEMM)</b>; CPU không có đơn vị nhân ma trận.","Ý tưởng: mọi lớp thành GEMM INT8 chạy trên một <b>mảng systolic</b>; CPU chỉ nạp dữ liệu và gọi START."]))
''')
block("# 6 ptq","# 7 requant",'''# 6 ptq
sec("Phần 2 · Lượng tử INT8","Lượng tử hóa đối xứng: một thang đo cho mỗi tensor",fig(anim.quant_line())+ul(["Thang đo: <b>s = max|x| / 127</b>, zero-point = 0.","Lượng tử: <b>q = clamp(round(x / s), −127, 127)</b>."]))
sec("Phần 2 · Lượng tử INT8","Ví dụ một trọng số và đổi thang đầu ra",'<div class="two"><div>'+code('<span class="c"># scripts/quantize.py</span>\\ns = np.abs(x).max() / 127\\nq = np.clip(np.floor(x/s + 0.5),\\n            -127, 127).astype(np.int8)\\n\\n<span class="c"># w = 0,42; max|w| = 0,80</span>\\ns = 0,80 / 127 = 0,0063\\nq = round(66,7) = 67\\n67 × 0,0063 = 0,422')+'</div><div>'+ul(["Bias sang INT32 cùng thang với a·w.","Đổi thang đầu ra: <b>≈ mult / 2^shift</b>.","PTQ: không train lại. LeNet-5 INT8 đạt <b>98,85%</b>."])+'</div></div>')
''')
block("# 7 requant","# 8 im2col",'''# 7 requant
sec("Phần 2 · Lượng tử INT8","Requantize trong phần cứng: INT32 về INT8",flow([("acc",0,"900"),("+ bias[j]",0,"1000"),("× QMULT",1,"10.713.000"),("+ 2^(sh−1)",0,"10.844.072"),(">>> QSHIFT",0,"41"),("clamp",0,"41"),("ReLU",1,"41")])
 +code('y = ACT( clamp8( ((acc + bias[j]) · QMULT + 2^(QSHIFT−1)) >>> QSHIFT ) )')
 +'<p class="cap reveal">Ví dụ QMULT = 10713, QSHIFT = 18, bias = 100. Phần cứng chỉ nhân và dịch; sigmoid/tanh tra bảng LUT 256 phần tử.</p>')
''')
s=s.replace("fig(i2c())","fig(anim.im2col())")
block("# 10 tiling","# 11 system",'''# 10 tiling
sec("Phần 3 · CNN, im2col, GEMM","Chia tile: GEMM lớn chạy trên mảng N×N",fig(anim.tiling())+'<p class="cap reveal">Ví dụ conv2: 19 đoạn K × 2 tile cột = <b>38 lần chạy NPU</b> (N = 8, DEPTH = 64 hàng).</p>')
sec("Phần 3 · CNN, im2col, GEMM","Ba kiểu ghi CTRL cho các đoạn K",table(["Đoạn K","CTRL ghi vào NPU","Ý nghĩa"],[("đầu tiên","START","ghi đè CBUF, bỏ kết quả cũ"),("giữa","START | ACCUM","cộng thêm vào CBUF (INT32)"),("cuối","START | ACCUM | QUANT","cộng nốt, bias + requant + ACT → QBUF")]))
''')
block("# 11 system","# 12 systolic",'''# 11 system
sec("Phần 4 · Phần cứng","SoC: CPU RISC-V và NPU nối qua Avalon-MM",fig(anim.soc()))
''')
block("# 12 systolic","# 13 PE",'''# 12 systolic
sec("Phần 4 · Phần cứng","Mảng systolic: a chảy sang phải, psum chảy xuống",'<div class="two"><div class="fig reveal">'+anim.systolic()+'</div>'+ul(["<b>Weight-stationary:</b> W nạp một lần, đứng yên trong PE.","<b>a</b> chảy sang phải, <b>psum</b> chảy xuống.","Hàng C đầu tiên ra sau <b>2N − 1</b> chu kỳ."])+'</div>')
sec("Phần 4 · Phần cứng","Skew và de-skew: căn thời gian cho mảng",fig(anim.skew())+ul(["<b>Skew:</b> hàng i của A vào trễ i chu kỳ.","<b>De-skew:</b> cột kết quả ra lệch nhau, căn lại thành một hàng C mỗi chu kỳ."]))
''')
block("# 13 PE","# 14 npu_avmm",'''# 13 PE
sec("Phần 4 · Phần cứng","Một PE: nhân, cộng, chuyển tiếp",'<div class="two"><div class="fig reveal">'+anim.pe_detail()+'</div><div>'+code('a_out    &lt;= a_in\\npsum_out &lt;= psum_in + a_in × w')+ul(["Nhân INT8 × INT8 có dấu, cộng dồn INT32.","A[m][k] tới PE(k, j) ở chu kỳ <b>m + k + j</b>."])+'</div></div>')
''')
block("# 14 npu_avmm","# 15a registers",'''# 14 npu_avmm
sec("Phần 4 · Phần cứng","Bên trong npu_avmm: bốn bộ đệm và thanh ghi",'<div class="two"><div class="fig reveal">'+anim.memmap()+'</div><div>'+ul(["Ghi W/A chỉ khi <b>!busy</b>.","CBUF và QBUF chỉ đọc; chỉ sequencer ghi.","Không có byteenable: ghi đủ word 32 bit (4 byte INT8 little-endian)."])+'</div></div>')
''')
block("# 26 board","# 27 conclusion",'''# 25b speedup chart
sec("Phần 7 · Kết quả","Tăng tốc: mô phỏng và đo trên board",anim.bars([("LeNet-5 sim N=4",3.86,"3,86×",False),("LeNet-5 sim N=8",6.89,"6,89×",False),("LeNet-5 board N=8",6.74,"6,74×",True),("LSTM b16 sim N=4",9.19,"9,19×",False),("LSTM b16 sim N=8",16.38,"16,38×",False),("LSTM b16 board N=8",16.0,"16,0×",True)])+'<p class="cap reveal">Thanh sáng: đo trên board. LSTM batch 1 trên board: 3,15×.</p>')
'''+s[s.index("# 26 board"):s.index("# 27 conclusion")])
# canvases + scripts
s=s.replace("css+\"</style>\\n</head>\")","css+anim.CSS.replace('#shbg','#sh-title').replace('#fxc','#fx')+\"</style>\\n</head>\")")
s=s.replace('open("full.html","w",encoding="utf-8").write(pre.replace','''SH=open(r"C:\\Users\\Admin\\AppData\\Local\\Temp\\claude\\s\\341570546415\\scratchpad\\shd\\shaderbg.js",encoding="utf-8").read().replace("</script","<\\\\/script")
FX=open(r"C:\\Users\\Admin\\AppData\\Local\\Temp\\claude\\s\\341570546415\\scratchpad\\shd\\fx.js",encoding="utf-8").read()
pre2=pre.replace('<div class="deck">','<div id="stage" data-kind="title" style="display:none"></div><canvas id="sh-title" width="1280" height="720"></canvas><canvas id="fx" width="1280" height="720"></canvas>\\n<div class="deck">')
post2=post.replace("</body>","<script>"+SH+"</script><script>"+FX+"</script></body>")
open("full.html","w",encoding="utf-8").write(pre2.replace''')
s=s.replace('''+"\\n\\n"+''.join(S)+post)''','''+"\\n\\n"+''.join(S)+post2)''')
open("mk_full.py","w",encoding="utf-8").write(s)
