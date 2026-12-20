import re
s=open(r"D:\Phd\EE5223_Fri\proj\slides\deck_n3\index.html",encoding="utf-8").read()
s=s[s.index('<div class="deck">'):s.index('id="ctl"')]
secs=re.split(r'(?=<section class="slide)',s)[1:]
for i in (16,17,19,20,21,22,26):
    sec=secs[i-1]
    imgs=re.findall(r'<img[^>]*>',sec)
    svgs=re.findall(r'<svg.*?</svg>',sec,flags=re.S)
    print(i,[ (len(x),x[:90]) for x in imgs],[len(x) for x in svgs])
