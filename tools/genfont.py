"""Regenerates the embedded FONT_BLOB of lrcplay from a TTF (needs ffmpeg with drawtext).
Usage: python3 genfont.py /path/to/Font.ttf [preview text]  -> writes blob.txt, paste it into FONT_BLOB."""
import subprocess, sys, json, zlib, base64
F = sys.argv[1]
SIZE, W, H, BASE = 40, 90, 120, 70          # baseline row = BASE-1 (see probe)
chars = [chr(c) for c in range(33, 127)] + list("çÇğĞıİöÖşŞüÜâêîôûéèáàíóúñäëïÿæœß’‘“”…–—¡¿♪")
chars = list(dict.fromkeys(chars))

def render(ch):
    open("t.txt", "w", encoding="utf-8").write(ch)
    vf = f"drawtext=fontfile={F}:textfile=t.txt:expansion=none:fontsize={SIZE}:fontcolor=white:x=10:y={BASE}-ascent"
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{H}", "-vf", vf,
                        "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    d = r.stdout
    if len(d) < W * H:
        return None
    return [[1 if d[y * W + x] > 110 else 0 for x in range(W)] for y in range(H)]

glyphs = {}
for ch in chars:
    img = render(ch)
    if img is None:
        print("skip", repr(ch)); continue
    ys = [y for y in range(H) if any(img[y])]
    xs = [x for x in range(W) if any(img[y][x] for y in range(H))]
    if not ys:
        continue
    glyphs[ch] = (ys[0], ys[-1] + 1, xs[0], xs[-1] + 1, img)
top = min(g[0] for g in glyphs.values()); bot = max(g[1] for g in glyphs.values())
out = {"win": bot - top, "base": BASE - top, "g": {}}
for ch, (y0, y1, x0, x1, img) in glyphs.items():
    w, h = x1 - x0, y1 - y0
    bits = "".join("".join(str(img[y][x]) for x in range(x0, x1)) for y in range(y0, y1))
    out["g"][ch] = [y0 - top, w, h, hex(int(bits, 2))[2:] if bits else "0"]
blob = base64.b85encode(zlib.compress(json.dumps(out, ensure_ascii=False, separators=(",", ":")).encode(), 9)).decode()
open("blob.txt", "w").write(blob)
print("glyphs", len(out["g"]), "win", out["win"], "base", out["base"], "blob bytes", len(blob))
# preview
def show(s):
    for r in range(out["win"]):
        line = ""
        for ch in s:
            if ch not in out["g"]: continue
            yoff, w, h, hx = out["g"][ch]
            bits = bin(int(hx, 16))[2:].zfill(w * h)
            row = r - yoff
            line += ("".join("█" if bits[row * w + x] == "1" else " " for x in range(w)) if 0 <= row < h else " " * w) + " "
        print(line.rstrip())
if len(sys.argv) > 2: show(sys.argv[2])
