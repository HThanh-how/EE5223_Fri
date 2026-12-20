import copy
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
F="Be Vietnam Pro"; INK=RGBColor(0x0F,0x17,0x2A); MUT=RGBColor(0x47,0x55,0x69); BLUE=RGBColor(0x00,0x4B,0x93); ORG=RGBColor(0xD9,0x77,0x06); LIGHT=RGBColor(0xF1,0xF5,0xF9)
p=Presentation("nhom5_orig.pptx"); L=p.slide_layouts.get_by_name("Blank") or p.slide_layouts[0]
def tb(s,x,y,w,h,text,sz=14,b=False,col=INK,al=PP_ALIGN.LEFT):
    t=s.shapes.add_textbox(Emu(x),Emu(y),Emu(w),Emu(h)); tf=t.text_frame; tf.word_wrap=True
    tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
    for i,line in enumerate(text.split("\n")):
        para=tf.paragraphs[0] if i==0 else tf.add_paragraph(); para.alignment=al
        r=para.add_run(); r.text=line; r.font.size=Pt(sz); r.font.bold=b; r.font.color.rgb=col; r.font.name=F
    return t
def table(s,x,y,w,rows,colw,sz=12,rh=380000,hl=()):
    gt=s.shapes.add_table(len(rows),len(rows[0]),Emu(x),Emu(y),Emu(w),Emu(rh*len(rows))); tbl=gt.table
    tblPr=gt._element.graphic.graphicData.tbl.tblPr
    for a in ("bandRow","firstRow"): tblPr.set(a,"0")
    for j,cw in enumerate(colw): tbl.columns[j].width=Emu(int(w*cw))
    for i,row in enumerate(rows):
        tbl.rows[i].height=Emu(rh)
        for j,v in enumerate(row):
            c=tbl.cell(i,j); c.margin_left=c.margin_right=Emu(90000); c.vertical_anchor=MSO_ANCHOR.MIDDLE
            c.fill.solid(); c.fill.fore_color.rgb = BLUE if i==0 else (RGBColor(0xDB,0xEA,0xFE) if i in hl else (LIGHT if i%2==0 else RGBColor(255,255,255)))
            tf=c.text_frame; para=tf.paragraphs[0]; para.alignment=PP_ALIGN.LEFT if j==0 else PP_ALIGN.RIGHT
            r=para.add_run(); r.text=v; r.font.size=Pt(sz); r.font.name=F
            r.font.bold = (i==0 or i in hl); r.font.color.rgb = RGBColor(255,255,255) if i==0 else INK
def title(s,t): tb(s,609600,666750,11000000,400000,t,25.5,True)
def move(prs,old,new):
    ids=prs.slides._sldIdLst; el=list(ids)[old]; ids.remove(el); ids.insert(new,el)
S=list(p.slides)
# --- footnotes on existing slides (additive only)
tb(S[11],609600,5300000,11000000,600000,"Trên board DE10-Nano (PicoRV32 + NPU N=8, đo 07/12/2026): selftest 24/24 PASS; LeNet-5 8/8 ảnh đúng; LSTM 16/16 đúng.",13,False,MUT)
tb(S[12],609600,6150000,11000000,500000,"Số liệu trên là mô phỏng RTL @50 MHz. Đo thực trên DE10-Nano: LeNet-5 tăng tốc 6,74× (CPU 19,46 triệu → NPU 2,89 triệu chu kỳ); LSTM batch 16 đạt 16,0×.",12,False,MUT)
# --- new slide A: stage profile
a=p.slides.add_slide(L); title(a,"Phân rã chu kỳ theo từng giai đoạn LeNet-5")
tb(a,609600,1150000,11000000,300000,"Ảnh 0, mô phỏng PicoRV32 + NPU (N=8), đo bằng rdcycle() trong cnn.c",13,False,MUT)
rows=[["Giai đoạn","CPU thuần","CPU + NPU","Ghi chú"],
["Lượng tử hóa đầu vào","25.901","25.901","CPU"],
["im2col lớp 1","550.124","550.124","CPU"],
["Conv1 (GEMM)","4.175.822","163.847","NPU"],
["Max-pool 1","105.014","105.014","CPU"],
["im2col lớp 2","366.660","366.660","CPU"],
["Conv2 (GEMM)","6.213.454","144.132","NPU"],
["Pool 2 + flatten","37.783","37.783","CPU"],
["FC1","1.224.349","398.253","NPU"],
["FC2","411.784","139.801","NPU"],
["FC3","35.838","19.727","NPU"],
["Tổng (cả ảnh)","13.147.001","1.951.517","Tăng tốc 6,74×"]]
table(a,609600,1550000,10970000,rows,[.34,.22,.22,.22],12,330000,hl=(11,))
tb(a,609600,5650000,10970000,700000,"Nhận xét: sau khi GEMM chạy trên NPU, phần im2col + pooling còn lại trên CPU (≈1,23 triệu chu kỳ) chiếm khoảng 63% thời gian ⇒ hướng mở rộng hợp lý là phần cứng hóa im2col/Max-Pooling.",13,False,INK)
# --- new slide B: tiny-NPU trial
b=p.slides.add_slide(L); title(b,"Thử nghiệm sơ bộ: so sánh với tiny-NPU (AXI4)")
tb(b,609600,1150000,11000000,300000,"Lõi 16×16 INT8 giao tiếp AXI4-Lite + DMA AXI4 (github.com/harishsg993010/tiny-NPU) – kết quả sơ bộ, chưa tích hợp vào SoC",13,False,MUT)
rows=[["Lớp (sau im2col)","NPU của nhóm (N=8)","tiny-NPU 16×16","Kết quả so golden"],
["Conv1 576×25×6","163.847","48.152","lệch (cần kiểm tra)"],
["Conv2 64×150×16","144.132","80.160","khớp"],
["FC1 1×256×120","398.253","104.088","lệch (cần kiểm tra)"],
["FC2 1×120×84","139.801","35.496","khớp"],
["FC3 1×84×10","19.727","3.148","—"],
["Tổng GEMM","865.760","271.044",""]]
table(b,609600,1550000,10970000,rows,[.28,.24,.22,.26],12,360000,hl=(6,))
tb(b,609600,4250000,10970000,2300000,
"• Lượng tử lại LeNet-5 để requant 8 bit (scale ≤ 255): sai số hệ số chỉ 0,04–0,19%, cả 8 ảnh giữ đúng nhãn, logits lệch tối đa 1.\n"
"• Chu kỳ tiny-NPU lấy từ mô phỏng Verilator, DMA do testbench C++ mô phỏng nên chưa gồm độ trễ AXI thật (cận dưới).\n"
"• Ước lượng thô: im2col/pool 1,23 triệu + GEMM 0,27 triệu ≈ 1,5 triệu chu kỳ/ảnh (so với 1,95 triệu), tức khoảng 8,7× so với CPU thuần.\n"
"• Còn phải làm: cầu PicoRV32 → AXI4-Lite, bộ nhớ dùng chung cho DMA, kiểm tra lại bias INT8 sau requant.",13,False,INK)
# order: A after slide 13 (index 12) -> index 13 ; B before last
n=len(p.slides._sldIdLst); move(p,n-2,13); move(p,n-1,n-2)
p.save("nhom5_partC.pptx"); print("saved",len(p.slides._sldIdLst))
