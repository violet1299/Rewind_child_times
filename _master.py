# -*- coding: utf-8 -*-
import os, sys, subprocess

FOLDER = r"F:\桌面\旧时光倒带游戏UI"
SRC_PDF = r"F:\桌面\简历.pdf"
OUT_PDF = r"F:\桌面\简历_含作品集.pdf"
LINK = "https://violet1299.github.io/Rewind_child_times/"

def run(cmd):
    print(">>>", cmd)
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=FOLDER)
    if r.stdout: print(r.stdout.strip()[:2000])
    if r.stderr: print("ERR:", r.stderr.strip()[:1500])
    return r

# 1. optimize images
print("===== STEP 1: optimize images =====")
from PIL import Image
files = [f for f in os.listdir(FOLDER) if f.lower().endswith(".png")]
tb0 = tb1 = 0; changed = 0
for f in files:
    p = os.path.join(FOLDER, f)
    b0 = os.path.getsize(p); tb0 += b0
    try:
        im = Image.open(p); w, h = im.size; me = max(w, h)
        if f == "游戏开始界面.png":
            cap, resample, quant = 1400, Image.LANCZOS, False
        elif any(k in f for k in ["场景", "地图", "CG", "标题界面"]):
            cap, resample, quant = 900, Image.NEAREST, True
        elif "UI" in f:
            cap, resample, quant = 800, Image.NEAREST, True
        else:
            cap, resample, quant = 512, Image.NEAREST, True
        if me > cap:
            s = cap / me; im = im.resize((round(w * s), round(h * s)), resample)
        if quant:
            if im.mode != "P":
                im = im.convert("RGBA").convert("RGB") if im.mode == "RGBA" else im.convert("RGB")
            im = im.quantize(colors=256, method=Image.MEDIANCUT)
        else:
            im = im.convert("RGB")
        im.save(p, "PNG", optimize=True)
    except Exception as e:
        print("ERR", f, e); tb1 += b0; continue
    b1 = os.path.getsize(p); tb1 += b1
    if b0 != b1: changed += 1
print(f"images: {changed} changed, {tb0//1024}KB -> {tb1//1024}KB")

# 2. build resume
print("===== STEP 2: build resume =====")
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

H = 842
pdfmetrics.registerFont(TTFont('rg', r'C:\Windows\Fonts\msyh.ttc', subfontIndex=0))
pdfmetrics.registerFont(TTFont('bd', r'C:\Windows\Fonts\msyhbd.ttc', subfontIndex=0))
F, FB = 'rg', 'bd'
INK = Color(0.102, 0.102, 0.180); BLUE = Color(0.306, 0.522, 0.749)
WHITE = Color(1, 1, 1); CARD = Color(0.969, 0.976, 0.988)

src = fitz.open(SRC_PDF)
right_edge = 524.0
for b in src[1].get_text("dict")["blocks"]:
    if b.get("type") != 0: continue
    for line in b["lines"]:
        for s in line["spans"]:
            if abs(s["size"] - 9.5) < 0.1 and s["font"].startswith("MicrosoftYaHei-0") and 160 < s["bbox"][1] < 200:
                if s["bbox"][2] > right_edge: right_edge = s["bbox"][2]
TEXT_X = 71.4; TEXT_W = right_edge - TEXT_X; CHIP_LEFT = 71.4; CHIP_RIGHT = 522.0

def sw(t, f, s): return pdfmetrics.stringWidth(t, f, s)
def wrap(text, font, size, mw):
    lines = []; cur = ""
    for ch in text:
        test = cur + ch
        if sw(test, font, size) <= mw or not cur: cur = test
        else: lines.append(cur); cur = ch
    if cur: lines.append(cur)
    return lines

TITLE = "旧时光倒带"; TAG = "像素风 RPG · 游戏策划 · Web 展示"
DESC = ("以「回到小学三年级弥补遗憾」为核心的 90 年代怀旧校园像素风治愈冒险游戏。"
        "独立完成世界观剧情、遗憾碎片收集与八维成长属性系统设计，绘制全套像素美术"
        "（角色 / 场景 / UI / 道具 / CG），并用 HTML / CSS / JS 搭建游戏设计展示网站，"
        "已部署至 GitHub Pages 公网可访问。")
CHIPS = ["HTML5", "CSS3", "JavaScript", "像素美术", "游戏策划", "系统设计", "GitHub Pages"]

title_f = 657.9; card_x0, card_x1 = 62.4, 532.9
card_y0_f = title_f - 9.0; tag_f = title_f + 2.0; desc0_f = title_f + 17.7
desc_lines = wrap(DESC, F, 9.5, TEXT_W)
last_desc_f = desc0_f + 15 * (len(desc_lines) - 1)
chip_base0_f = last_desc_f + 19.3

pad = 12.0; buf = 8.0; gap = 18.0
chip_rows = []; row = []; x = CHIP_LEFT
for c in CHIPS:
    w = sw(c, F, 8) + 2 * pad + buf
    if row and x + w > CHIP_RIGHT:
        chip_rows.append(row); row = []; x = CHIP_LEFT
    row.append((c, w, x)); x += w + gap
if row: chip_rows.append(row)
chip_row_pitch = 17.0
last_chip_base_f = chip_base0_f + chip_row_pitch * (len(chip_rows) - 1)
link_f = last_chip_base_f + 19.6; card_y1_f = link_f + 18.4
print(f"desc={len(desc_lines)} chips_rows={len(chip_rows)} link={link_f:.1f}")

overlay_path = os.path.join(FOLDER, "_overlay.pdf")
c = canvas.Canvas(overlay_path, pagesize=(595, H))
def cy(fy): return H - fy
c.setFillColor(CARD); c.rect(card_x0, cy(card_y1_f), card_x1 - card_x0, card_y1_f - card_y0_f, stroke=0, fill=1)
c.setFillColor(INK); c.setFont(FB, 11); c.drawString(TEXT_X, cy(title_f), TITLE)
tag_x = TEXT_X + sw(TITLE, FB, 11) + 8; c.setFillColor(BLUE); c.setFont(FB, 8.5); c.drawString(tag_x, cy(tag_f), TAG)
c.setFillColor(INK); c.setFont(F, 9.5)
for i, ln in enumerate(desc_lines): c.drawString(TEXT_X, cy(desc0_f + 15 * i), ln)
for ri, row in enumerate(chip_rows):
    bf = chip_base0_f + chip_row_pitch * ri; top_f = bf - 4.0; bot_f = top_f + 15.0
    for (txt, w, x0) in row:
        c.setFillColor(BLUE); c.roundRect(x0, cy(bot_f), w, 15.0, 4, stroke=0, fill=1)
        c.setFillColor(WHITE); c.setFont(F, 8); tx = x0 + (w - sw(txt, F, 8)) / 2; c.drawString(tx, cy(bf), txt)
c.setFillColor(BLUE); c.setFont(F, 8.8); link_text = "↗ " + LINK; c.drawString(TEXT_X, cy(link_f), link_text)
c.save()

out = fitz.open(); out.insert_pdf(src, from_page=0, to_page=0)
Y_CUT = 643.5
np2 = out.new_page(width=595, height=H)
np2.show_pdf_page(fitz.Rect(0, 0, 595, Y_CUT), src, 1, clip=fitz.Rect(0, 0, 595, Y_CUT))
ov = fitz.open(overlay_path); np2.show_pdf_page(fitz.Rect(0, 0, 595, H), ov, 0)
TOP_M = 42.0; bot_h = H - Y_CUT
np3 = out.new_page(width=595, height=H)
np3.show_pdf_page(fitz.Rect(0, TOP_M, 595, TOP_M + bot_h), src, 1, clip=fitz.Rect(0, Y_CUT, 595, H))
if os.path.exists(OUT_PDF): os.remove(OUT_PDF)
out.save(OUT_PDF); out.close(); src.close(); ov.close(); os.remove(overlay_path)
lw = sw(link_text, F, 8.8); d2 = fitz.open(OUT_PDF)
d2[1].insert_link({"kind": fitz.LINK_URI, "uri": LINK, "from": fitz.Rect(TEXT_X, link_f - 9, TEXT_X + lw, link_f + 3)})
d2.saveIncr(); d2.close()
print("resume done:", OUT_PDF, os.path.getsize(OUT_PDF) // 1024, "KB")

# 3. git commit & push
print("===== STEP 3: git commit & push =====")
run('git config http.sslVerify false')
run("git add -A")
r = run('git commit -m "optimize images; use start-screen on homepage; align resume project style"')
print("commit rc:", r.returncode)
r = run("git push origin main")
print("push rc:", r.returncode)

# 4. verify online
print("===== STEP 4: online verify (wait 35s) =====")
import time, urllib.request, urllib.parse
time.sleep(35)
samples = ["游戏开始界面.png", "像素场景-游戏世界大地图.png", "像素场景-学校校门.png",
           "俯视地图-学校操场可走.png", "像素场景-教学楼外观.png", "像素UI-开始界面五菜单完整版.png"]
for s in samples:
    try:
        req = urllib.request.Request(LINK + urllib.parse.quote(s), headers={"User-Agent": "Mozilla/5.0"})
        rr = urllib.request.urlopen(req, timeout=15); data = rr.read()
        print(f"{rr.status} {len(data)//1024:5d}KB  {s}")
    except Exception as e:
        print(f"FAIL {type(e).__name__}  {s}  {str(e)[:40]}")
print("ALL DONE.")