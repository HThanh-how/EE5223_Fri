import sys
from pptx import Presentation
from pptx.util import Emu
p=Presentation(sys.argv[1]); print("size",p.slide_width,p.slide_height,len(p.slides))
for i,s in enumerate(p.slides,1):
    print("=== slide",i,s.slide_layout.name)
    for sh in s.shapes:
        t=sh.text_frame.text.replace("\n"," | ")[:90] if sh.has_text_frame else ""
        print(" ",sh.shape_id,sh.shape_type,sh.name,sh.left,sh.top,sh.width,sh.height,repr(t))
