import subprocess,sys,os
CH=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
for n in sys.argv[1:]:
    out=os.path.abspath(f"shots/s{n}.png")
    subprocess.run([CH,"--headless=new","--disable-gpu","--hide-scrollbars","--force-prefers-reduced-motion","--window-size=1280,720","--virtual-time-budget=6000",f"--screenshot={out}",f"http://127.0.0.1:8767/full.html#slide-{n}"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=60)
    print(n,os.path.exists(out))
