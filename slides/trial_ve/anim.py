# animated illustration builders (blue theme)
BG="#0b2070";ST="#1b3a9a";AC="#5ac8fa";HI="#1a73ff";TX="#e8f0ff";DM="#a9c4f5"
MONO="JetBrains Mono,monospace"
def defs(i):
    return f'<defs><marker id="mk{i}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="13" markerHeight="13" markerUnits="userSpaceOnUse" orient="auto"><path d="M1 1L9 5L1 9z" fill="{AC}"/></marker></defs>'
def rect(x,y,w,h,fill=BG,stroke=ST,rx=8,cls="",extra=""):
    return f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5" {extra}/>'
def text(x,y,s,size=15,fill=TX,anchor="start",weight=500,mono=False,cls=""):
    f=f' font-family="{MONO}"' if mono else ''
    return f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{f}>{s}</text>'
def arrow(x1,y1,x2,y2,i,w=2.5,col=AC):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{col}" stroke-width="{w}" fill="none" marker-end="url(#mk{i})"/>'
def dot(path,dur,begin,r=5,col="#fff"):
    return f'<circle r="{r}" fill="{col}" style="filter:drop-shadow(0 0 6px {AC})"><animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path}"/></circle>'

def im2col():
    cell=40;o='<svg viewBox="0 0 900 330" aria-label="im2col">'+defs(8)
    for r in range(7):
        for c in range(7):
            o+=rect(c*cell,r*cell+10,cell-3,cell-3,BG,ST,6)+text(c*cell+cell/2-1,r*cell+10+cell/2+4,f"{r}{c}",13,TX,"middle",500,True)
    o+='<g class="win">'+rect(-3,7,3*cell+1,3*cell+1,"rgba(26,115,255,.16)",AC,10,extra='stroke-width="3.5"')
    for j in range(9):
        ky,kx=divmod(j,3)
        o+=f'<rect class="fl" style="animation-delay:{j*70}ms" x="{kx*cell}" y="{ky*cell+10}" width="{cell-3}" height="{cell-3}" rx="6" fill="{HI}"/>'
    o+='</g>'+text(0,305,"ảnh 7×7, kernel 3×3: cửa sổ trượt từng bước",16,DM)
    mx=420
    for k in range(5):
        for j in range(9):
            ky,kx=divmod(j,3)
            o+=rect(mx+j*48,40+k*38,45,34,BG,ST,6)+text(mx+j*48+22,40+k*38+22,f"{ky}{k+kx}",14,TX,"middle",500,True)
        o+=text(mx-8,40+k*38+22,f"{k}",13,DM,"end",500,True)
    o+=text(mx,26,"ma trận X: mỗi cửa sổ là một hàng (K = 9)",16,DM)+text(mx,260,"… 25 hàng (5×5 vị trí cửa sổ)",16,DM)
    o+='<g class="rowh">'+rect(mx-3,38,9*48+1,38,"rgba(26,115,255,.16)",AC,9,extra='stroke-width="3"')
    for j in range(9):
        o+=f'<rect class="fl" style="animation-delay:{j*70+120}ms" x="{mx+j*48}" y="40" width="45" height="34" rx="6" fill="{HI}"/>'
    o+=arrow(mx-60,57,mx-14,57,8)+'</g></svg>'
    return o

def systolic():
    o='<svg viewBox="0 0 760 330" aria-label="mảng systolic">'+defs(12)
    for r in range(4):
        o+=text(2,32+r*62+4,f"a{r}",15,DM,"start",600,True)+arrow(34,47+r*62,140,47+r*62,12)
        for c in range(4):
            x=140+c*150;y=24+r*62
            o+=f'<g class="pe" style="animation-delay:{(r+c)*0.45}s">'+rect(x,y,96,46,"#0e3fc4","#5b8cff",10)+text(x+48,y+30,f"PE{r}{c}",17,"#fff","middle",600)+'</g>'
            if c<3:o+=arrow(x+96,y+23,x+150,y+23,12,2)
        o+=dot(f"M34 {47+r*62}H740",3.6,r*0.45,4.5)
    for c in range(4):
        x=188+c*150
        o+=arrow(x,24+3*62+46,x,24+3*62+46+26,12,2)+text(x,312,f"c{c}",14,DM,"middle",600,True)
    for c in range(4): o+=dot(f"M{188+c*150} 8V300",3.6,c*0.45,4,AC)
    return o+'</svg>'

def pe_detail():
    o='<svg viewBox="0 0 640 300" aria-label="PE">'+defs(13)
    o+=rect(150,40,330,200,"rgba(14,63,196,.5)","#5b8cff",18)+text(315,64,"PE (pe.sv)",16,DM,"middle",600)
    o+=arrow(20,130,230,130,13)+text(20,118,"a_in (INT8)",15,DM)
    o+=arrow(315,0,315,60,13)+text(325,16,"psum_in (INT32)",15,DM)
    o+=f'<circle cx="260" cy="130" r="26" fill="{HI}" stroke="#fff" stroke-width="2"/>'+text(260,140,"×",30,"#fff","middle",700)
    o+=f'<circle cx="370" cy="130" r="26" fill="{HI}" stroke="#fff" stroke-width="2"/>'+text(370,141,"+",30,"#fff","middle",700)
    o+=arrow(286,130,344,130,13)
    o+=rect(240,176,60,38,"#0b2070",AC,8)+text(270,200,"w",18,"#fff","middle",700)+arrow(270,176,262,155,13,2)
    o+=arrow(315,60,370,104,13,2)
    o+=rect(410,108,50,44,BG,AC,8)+text(435,136,"reg",15,"#fff","middle",600)+arrow(396,130,410,130,13,2)
    o+=arrow(435,152,435,300,13)+text(445,282,"psum_out",15,DM)
    o+=arrow(230,130,230,200,13,2)+rect(215,200,0,0)+arrow(230,200,480,200,13,2)+text(560,206,"a_out",15,DM)
    o+=dot("M20 130H260",1.6,0,5)+dot("M260 130H370V152H435V300",2.2,0.9,5,AC)+dot("M315 0V60L370 104V130",1.6,0.3,4,AC)
    return o+'</svg>'

def quant_line():
    x0,x1=60,840
    o='<svg viewBox="0 0 900 260" aria-label="lượng tử hóa">'+defs(6)
    o+=text(x0,40,"float32: −0,80",15,DM)+text(x1,40,"+0,80",15,DM,"end")
    o+=f'<path d="M{x0} 70H{x1}" stroke="{ST}" stroke-width="3"/>'
    o+=text(x0,215,"INT8: −127",15,DM)+text(x1,215,"127",15,DM,"end")
    o+=f'<path d="M{x0} 180H{x1}" stroke="{ST}" stroke-width="3"/>'
    for i in range(0,255,6):
        x=x0+(x1-x0)*i/254
        o+=f'<path d="M{x:.1f} 176V184" stroke="{ST}" stroke-width="1.5"/>'
    ex=x0+(x1-x0)*(0.42+0.8)/1.6
    o+=f'<path d="M{ex} 70V180" stroke="{AC}" stroke-width="1.5" stroke-dasharray="5 5"/>'
    o+=f'<circle cx="{ex}" cy="70" r="9" fill="{AC}"/><circle cx="{ex}" cy="180" r="9" fill="{HI}" stroke="#fff" stroke-width="2"/>'
    o+=text(ex+14,62,"w = 0,42",16,"#fff","start",700)+text(ex+14,172,"q = 67",16,"#fff","start",700)+text((x0+x1)/2,125,"s = 0,80 / 127 = 0,0063",16,DM,"middle")
    # sweeping scanner
    o+=f'<g><path d="M0 64V186" stroke="#fff" stroke-width="2" opacity=".8"/><circle cy="70" r="5" fill="#fff"/><circle cy="180" r="5" fill="#fff"/><animateTransform attributeName="transform" type="translate" values="{x0} 0;{x1} 0;{x0} 0" dur="7s" repeatCount="indefinite"/></g>'
    return o+'</svg>'

def tiling():
    o='<svg viewBox="0 0 900 260" aria-label="chia tile">'+defs(10)
    o+=text(0,24,"X: M × K, chia K thành các đoạn N cột",15,DM)
    for k in range(5):
        o+=f'<g class="kb" style="animation-delay:{k*1.2}s">'+rect(k*66,40,60,150,"#0e3fc4","#5b8cff",8)+text(k*66+30,120,f"k{k}",18,"#fff","middle",700,True)+'</g>'
    o+=arrow(340,115,420,115,10)+rect(420,60,130,110,"#0b2070",AC,14)+text(485,110,"Mảng",18,"#fff","middle",700)+text(485,134,"N × N",16,DM,"middle")
    o+=arrow(550,115,620,115,10)
    o+=rect(620,70,130,90,BG,ST,12)+text(685,62,"CBUF (INT32)",14,DM,"middle")
    o+=f'<rect class="cb" x="628" y="78" width="114" height="74" rx="8" fill="{HI}"/>'
    o+=arrow(750,115,790,115,10)+f'<g class="qb">'+rect(790,80,100,70,"rgba(110,231,183,.25)","#6ee7b7",12)+text(840,120,"QBUF",16,"#6ee7b7","middle",700)+'</g>'
    o+=text(685,196,"ACCUM: cộng dồn qua các đoạn K",14,DM,"middle")+text(840,196,"QUANT ở đoạn cuối",14,"#6ee7b7","middle")
    return o+'</svg>'

def soc():
    o='<svg viewBox="0 0 960 420" aria-label="SoC">'+defs(11)
    o+=rect(0,0,960,420,"rgba(255,255,255,.04)","#5b8cff",22,extra='stroke-dasharray="8 6"')+text(18,24,"FPGA Cyclone V (DE10-Nano)",14,DM)
    for i,(t,s) in enumerate([("CPU RISC-V","PicoRV32"),("RAM","mã + dữ liệu"),("JTAG UART","terminal"),("lcd_pio","LCD 2004")]):
        o+=rect(20,50+i*86,150,66,"#0e3fc4","#5b8cff",12)+text(95,86+i*86,t,17,"#fff","middle",700)+text(95,106+i*86,s,13,DM,"middle")
        o+=arrow(170,83+i*86,212,83+i*86,11,2)
    o+=rect(214,44,34,340,"#1a73ff","#5ac8fa",10)+f'<text transform="translate(238 214) rotate(-90)" font-size="15" fill="#fff" text-anchor="middle" font-weight="700">Avalon-MM interconnect</text>'
    o+=arrow(248,130,290,130,11)
    o+=rect(292,44,420,340,"rgba(14,63,196,.45)","#5b8cff",18)+text(310,68,"npu_avmm (0x2000_0000, 64 KiB)",15,"#fff","start",700)
    o+=rect(310,88,110,44,BG,ST,8)+text(365,115,"Thanh ghi",14,"#fff","middle",600)
    o+=rect(310,150,110,44,BG,AC,8)+text(365,177,"ABUF",15,"#fff","middle",700)
    o+=rect(310,212,110,44,BG,AC,8)+text(365,239,"WEIGHT",15,"#fff","middle",700)
    o+=rect(470,130,130,130,HI,"#fff",14)+text(535,190,"sa_top",18,"#fff","middle",700)+text(535,212,"N×N PE",13,"#d6e8ff","middle")
    o+=arrow(420,172,470,172,11,2)+arrow(420,234,470,234,11,2)
    o+=arrow(600,170,640,150,11,2)+rect(640,110,60,44,BG,"#6ee7b7",8)+text(670,137,"CBUF",13,"#6ee7b7","middle",700)
    o+=arrow(600,225,640,262,11,2)+rect(640,240,60,44,BG,"#6ee7b7",8)+text(670,267,"QBUF",13,"#6ee7b7","middle",700)
    o+=text(500,330,"N = 8, DEPTH = 64 hàng",14,DM)
    o+=rect(760,70,170,90,"#030a30","#5b8cff",12)+text(845,108,"PC · Quartus + JTAG",14,"#fff","middle",600)+text(845,134,"NPU 24/24 PASS",13,"#6ee7b7","middle",600,True)
    o+=rect(760,200,170,90,"#0f5a34","#6ee7b7",12)+text(845,238,"LCD 2004",15,"#fff","middle",700)+text(845,264,"CNN PASS img 7",12,"#d8ffe9","middle",600,True)
    o+=f'<path d="M95 83V8H845V70" stroke="#6ee7b7" stroke-width="2" stroke-dasharray="6 5" fill="none"/>'
    o+=dot("M95 83H231V130H292H365V150",2.6,0,5)+dot("M95 169H231V172H292H420V172",2.6,0.9,5,AC)+dot("M600 225H640V262",2.2,1.8,4,"#6ee7b7")
    return o+'</svg>'

def memmap():
    o='<svg viewBox="0 0 420 330" aria-label="bản đồ địa chỉ">'
    items=[("0x0000","Thanh ghi","#0b2070",AC,40),("0x1000","QBUF (đọc)","rgba(110,231,183,.2)","#6ee7b7",50),("0x4000","WEIGHT (ghi)","rgba(26,115,255,.35)",AC,70),("0x8000","ABUF (ghi)","rgba(26,115,255,.35)",AC,70),("0xC000","CBUF (đọc)","rgba(110,231,183,.2)","#6ee7b7",70)]
    y=6
    for i,(a,n,f,s,h) in enumerate(items):
        o+=f'<g class="mm" style="animation-delay:{i*1.1}s">'+rect(110,y,290,h-6,f,s,10)+text(255,y+(h-6)/2+6,n,17,"#fff","middle",700)+'</g>'+text(100,y+(h-6)/2+5,a,14,DM,"end",600,True)
        y+=h
    return o+f'<text x="10" y="320" font-size="13" fill="{DM}">address[13:12] chọn vùng 16 KiB</text></svg>'

def skew():
    cw=44;o='<svg viewBox="0 0 900 300" aria-label="skew">'
    for t in range(0,17):
        o+=f'<path d="M{80+t*cw} 30V250" stroke="{ST}" stroke-width="1" opacity=".6"/>'
        if t<16:o+=text(80+t*cw+cw/2,22,str(t),12,DM,"middle",500,True)
    for r in range(4):
        y=40+r*52
        o+=text(66,y+24,f"a{r}",16,"#fff","end",700,True)
        for m in range(4):
            x=80+(r+m)*cw
            o+=rect(x+2,y+4,cw-4,34,HI,"#9ccfff",6)+text(x+cw/2,y+27,f"A{m}",13,"#fff","middle",700,True)
    o+=text(80,280,"hàng i vào trễ i chu kỳ: cùng một thời điểm, PE ở đường chéo làm cùng một hàng",15,DM)
    o+=f'<g><path d="M0 28V252" stroke="#fff" stroke-width="2.5"/><animateTransform attributeName="transform" type="translate" values="80 0;{80+16*cw} 0" dur="8s" repeatCount="indefinite"/></g>'
    return o+'</svg>'

def bars(rows,unit=""):
    mx=max(v for _,v,_,_ in rows)
    o='<div class="bars reveal">'
    for lab,v,txt,hi in rows:
        o+=f'<div class="br"><span class="bl2">{lab}</span><span class="tr"><i class="{"hi" if hi else ""}" style="--w:{v/mx*100:.1f}%"></i></span><span class="bv">{txt}</span></div>'
    return o+'</div>'

CSS='''
  .slide.visible .win{animation:winx 7.5s cubic-bezier(.65,0,.25,1) infinite}
  .slide.visible .rowh{animation:rowy 7.5s cubic-bezier(.65,0,.25,1) infinite}
  @keyframes winx{0%,12%{transform:translate(0,0)}20%,32%{transform:translate(40px,0)}40%,52%{transform:translate(80px,0)}60%,72%{transform:translate(120px,0)}80%,92%{transform:translate(160px,0)}100%{transform:translate(0,0)}}
  @keyframes rowy{0%,12%{transform:translate(0,0)}20%,32%{transform:translate(0,38px)}40%,52%{transform:translate(0,76px)}60%,72%{transform:translate(0,114px)}80%,92%{transform:translate(0,152px)}100%{transform:translate(0,0)}}
  .fl{opacity:0}.slide.visible .fl{animation:fl 1.5s ease-out infinite}
  @keyframes fl{0%{opacity:0}8%{opacity:.9}60%{opacity:.35}100%{opacity:0}}
  .pe rect{transition:fill .2s}.slide.visible .pe{animation:peg 3.6s ease-in-out infinite}
  @keyframes peg{0%,60%,100%{filter:none}12%{filter:drop-shadow(0 0 10px #5ac8fa) brightness(1.7)}}
  .slide.visible .kb{animation:kbg 6s infinite}
  @keyframes kbg{0%,18%{filter:drop-shadow(0 0 10px #5ac8fa) brightness(1.8)}22%,100%{filter:none}}
  .cb{transform-box:fill-box;transform-origin:left;transform:scaleX(0)}
  .slide.visible .cb{animation:cbf 6s linear infinite}
  @keyframes cbf{0%{transform:scaleX(0)}90%,100%{transform:scaleX(1)}}
  .qb{opacity:.15}.slide.visible .qb{animation:qbf 6s infinite}
  @keyframes qbf{0%,84%{opacity:.15}92%,100%{opacity:1}}
  .slide.visible .mm{animation:mmg 5.5s infinite}
  @keyframes mmg{0%,18%{filter:drop-shadow(0 0 12px #5ac8fa) brightness(1.6)}22%,100%{filter:none}}
  .flow.glow .n{position:relative}
  .slide.visible .flow.glow .n{animation:nglow 7s infinite;animation-delay:calc(var(--i)*.8s)}
  @keyframes nglow{0%,14%{background:#1a73ff;border-color:#9ccfff;box-shadow:0 0 18px rgba(90,200,250,.7)}20%,100%{box-shadow:none}}
  .flow .n small.v{display:block;font:600 12px var(--font-mono);color:var(--accent);margin-top:2px}
  .bars{display:grid;gap:14px}.br{display:grid;grid-template-columns:minmax(120px,190px) 1fr 110px;gap:14px;align-items:center;font-size:clamp(14px,1.5vw,18px)}
  .br .bl2{color:var(--text-dim)}.br .tr{height:22px;border-radius:11px;background:rgba(20,50,140,.45);overflow:hidden}
  .br .tr i{display:block;height:100%;width:0;border-radius:11px;background:#3a6fe0;transition:width 1.6s cubic-bezier(.2,.8,.2,1)}
  .br .tr i.hi{background:linear-gradient(90deg,#1a73ff,#5ac8fa)}
  .slide.visible .br .tr i{width:var(--w)}.br .bv{font:700 clamp(14px,1.5vw,18px) var(--font-mono);color:#fff}
  #shbg,#fxc{position:fixed;left:0;top:0;width:100vw;height:100vh;object-fit:cover;pointer-events:none}
  #shbg{z-index:0}#fxc{z-index:1}
  body{background:#02061a}.deck{position:relative;z-index:2}
  #fxc{opacity:.16}
  .slide{background:transparent}
  .slide::before{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(2,6,26,.55),rgba(2,6,26,.35));z-index:-1}
'''
