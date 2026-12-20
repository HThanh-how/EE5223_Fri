s=open("mk_full.py",encoding="utf-8").read()
add='''<script>(function(){function k(key){document.dispatchEvent(new KeyboardEvent('keydown',{key:key,bubbles:true}))}
addEventListener('click',function(e){if(e.button!==0||e.target.closest('button,a,input,textarea,.deck-panel,.deck-dots,pre,.table-scroll'))return;k('ArrowRight')});
addEventListener('contextmenu',function(e){if(e.target.closest('.deck-panel,.deck-dots'))return;e.preventDefault();k('ArrowLeft')})})();</script>'''
s=s.replace('post2=post.replace("</body>","<script>"+SH+"</script><script>"+FX+"</script></body>")','post2=post.replace("</body>","<script>"+SH+"</script><script>"+FX+"</script>'+add.replace("\n","")+'</body>")')
open("mk_full.py","w",encoding="utf-8").write(s)
