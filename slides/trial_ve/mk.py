import os,re
t=open(os.path.expanduser("~/.claude/skills/visual-explainer/templates/slide-deck.html"),encoding="utf-8").read()
a=t.index('  <section class="slide slide--title">'); b=t.index('</div>\n\n<script>')
slides='''  <section class="slide slide--title">
    <p class="slide__label reveal">EE5223 · Nhóm 5</p>
    <h1 class="slide__hero reveal">Bộ tăng tốc ma trận INT8 Systolic Array</h1>
    <p class="slide__meta reveal"><span>CNN LeNet-5 và LSTM</span><span>SoC RISC-V, DE10-Nano</span></p>
  </section>

  <section class="slide slide--divider">
    <span class="slide__number" aria-hidden="true">01</span>
    <p class="slide__label reveal">Ý tưởng</p>
    <h2 class="slide__heading reveal">Mọi lớp mạng đều quy về một phép nhân ma trận.</h2>
    <p class="slide__body reveal">Tích chập thành GEMM bằng im2col, một mảng systolic INT8 làm phần nặng, CPU chỉ nạp dữ liệu và gọi START.</p>
  </section>

  <section class="slide">
    <h2 class="slide__heading reveal">Dữ liệu chảy qua mảng, mỗi chu kỳ một hàng</h2>
    <svg class="reveal" viewBox="0 0 900 330" role="img" aria-label="Mảng systolic" style="width:100%;max-height:56dvh">
      <defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="16" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto"><path d="M1 1L9 5L1 9z" fill="currentColor"/></marker></defs>
      <g stroke="currentColor" fill="none" stroke-width="2.5">
        <g id="pes"></g>
      </g>
      <text x="0" y="30" font-size="22" fill="currentColor">hàng A vào, trễ i chu kỳ</text>
      <text x="330" y="318" font-size="22" fill="currentColor">hàng C ra sau 2N − 1 chu kỳ</text>
    </svg>
  </section>

  <section class="slide slide--dashboard">
    <h2 class="slide__heading reveal">Đo trên board: nhanh hơn 6,7 đến 16 lần</h2>
    <div class="slide__kpis reveal">
      <div class="kpi"><div class="slide__kpi-val">6,74<small>×</small></div><div class="slide__kpi-label">LeNet-5 · <b>8/8 ảnh đúng</b></div></div>
      <div class="kpi"><div class="slide__kpi-val">16,0<small>×</small></div><div class="slide__kpi-label">LSTM batch 16 · <b>16/16 đúng</b></div></div>
      <div class="kpi"><div class="slide__kpi-val">3.699</div><div class="slide__kpi-label">ALM · SoC + NPU N=8</div></div>
    </div>
  </section>

'''
t=t[:a]+slides+t[b:]
js='''<script>(function(){var g=document.getElementById('pes'),s='';for(var r=0;r<4;r++){for(var c=0;c<4;c++){var x=150+c*130,y=50+r*62;s+='<rect x="'+x+'" y="'+y+'" width="90" height="44" rx="8"/><text x="'+(x+45)+'" y="'+(y+29)+'" font-size="18" text-anchor="middle" fill="currentColor" stroke="none">PE'+r+c+'</text>';if(c<3)s+='<path d="M'+(x+90)+' '+(y+22)+'H'+(x+130)+'" marker-end="url(#ar)"/>';}
s+='<path d="M20 '+(72+r*62)+'H150" marker-end="url(#ar)"/>';}g.innerHTML=s})();</script>
'''
t=t.replace("<script>\n  // ===== DELIVERY CHECK",js+"<script>\n  // ===== DELIVERY CHECK",1)
open("index.html","w",encoding="utf-8").write(t)
print("ok",len(t))

# ---- blue restyle
t=open("index.html",encoding="utf-8").read()
a=t.index("  :root {"); b=t.index("  * { margin: 0;")
root='''  :root {
    color-scheme: dark;
    --font-display: 'Inter', 'Segoe UI', system-ui, sans-serif;
    --font-body: 'Inter', 'Segoe UI', system-ui, sans-serif;
    --font-mono: 'JetBrains Mono', ui-monospace, Consolas, monospace;
    --bg: #050f46; --surface: #0b2070; --border: #1b3a9a; --border-bright: #5b8cff;
    --text: #f4f8ff; --text-dim: #a9c4f5; --accent: #5ac8fa; --accent-dim: rgba(90,200,250,.18);
    --ok: #6ee7b7; --risk: #ff8fb1;
  }
  body { background: radial-gradient(1200px 700px at 85% -10%, #1668e8 0, transparent 60%), radial-gradient(900px 600px at 0% 110%, #0e3fc4 0, transparent 60%), #050f46; }
'''
t=t[:a]+root+t[b:]
t=t.replace("Instrument+Sans:wght@400;500;600&family=Instrument+Serif&family=JetBrains+Mono","Inter:wght@400;500;600;700&family=JetBrains+Mono")
t=t.replace("API Gateway Redesign — Reference Deck","Bộ tăng tốc ma trận INT8 Systolic Array")
t=t.replace(".slide__hero { font: 400",".slide__hero { font: 700").replace(".slide__heading { font: 400",".slide__heading { font: 700").replace("var(--font-display); font-variant-numeric","var(--font-display); font-weight:700; font-variant-numeric")
t=t.replace("letter-spacing: .08em; text-transform: uppercase; color: var(--accent)","letter-spacing: 0; text-transform: none; color: var(--accent)")
t=t.replace("fill='%23111111'","fill='%230a2488'").replace("stroke='%23ff6e50'","stroke='%235ac8fa'")
open("index.html","w",encoding="utf-8").write(t)
