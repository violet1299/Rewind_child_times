import re, urllib.request, urllib.parse, time, os
base = "https://violet1299.github.io/Rewind_child_times/"
html = open(r"f:\桌面\旧时光倒带游戏UI\index.html", encoding="utf-8").read()
srcs = re.findall(r'src="([^"]+\.png)"', html)
srcs = list(dict.fromkeys(srcs))
print("unique imgs in html:", len(srcs))
bad = []
for s in srcs:
    url = base + urllib.parse.quote(s)
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
        r = urllib.request.urlopen(req, timeout=20)
        code = r.status
        data = r.read()
        sz = len(data)
        dt = time.time()-t0
        flag = "" if code==200 and sz>1000 else "  <<< CHECK"
        print(f"{code} {dt:5.1f}s {sz//1024:5d}KB  {s[:42]}{flag}")
        if code!=200 or sz<1000:
            bad.append((s,code,sz))
    except Exception as e:
        print(f"ERR {type(e).__name__}: {s[:42]}  {str(e)[:50]}")
        bad.append((s,"ERR",str(e)[:40]))
print("\n=== BAD / SUSPECT ===")
for b in bad: print(b)