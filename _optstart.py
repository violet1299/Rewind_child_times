from PIL import Image
import os
src = r"F:\桌面\旧时光倒带游戏UI\游戏开始界面.png"
im = Image.open(src)
print("orig:", im.size, im.mode, round(os.path.getsize(src)/1024,1), "KB")
# 这是写实插画，用 LANCZOS 高质量缩放
w, h = im.size
target_w = 1400
nh = round(h * target_w / w)
im2 = im.resize((target_w, nh), Image.LANCZOS).convert("RGB")
im2.save(src, "PNG", optimize=True)
print("after resize:", im2.size, round(os.path.getsize(src)/1024,1), "KB")