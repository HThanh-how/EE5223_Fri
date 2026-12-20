import sys
from pptx import Presentation
p=Presentation(sys.argv[1])
for i,s in enumerate(p.slides,1): print(i,[sh.text_frame.text[:40] for sh in s.shapes if sh.has_text_frame and sh.text_frame.text][:1])
