"""Cut the festive Phuu (art-src/phuu_festive.png) into two layers for the card:
  art/phuu-static.webp  everything except the waving forearm
  art/phuu-arm.webp     the waving forearm (drawn UNDER the static layer, so her hair stays on top)
Run from the card folder:  ../../.venv-mac/bin/python tools/cut_phuu.py
Prints the arm's pivot (the elbow) as CSS transform-origin percentages."""
import os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, 'art-src', 'phuu_festive.png')
OUT_H = 1100          # px, height of the saved layers
PIVOT = (338, 822)    # elbow, in source pixels

# forearm outline in source pixels; the right-hand side follows the edge of her hair
ARM = [(160, 465), (346, 465), (346, 600), (326, 622), (326, 690), (331, 706), (341, 730), (350, 748),
       (352, 770), (350, 786), (346, 798), (338, 812), (330, 828), (322, 840), (300, 850), (215, 850),
       (215, 700), (160, 640)]
# the same outline pushed 16 px under the hair, so no gap opens when the arm swings away
UNDER = [(x + 16, y) if 690 <= y <= 840 and x > 300 else (x, y) for x, y in ARM]


def mask(size, pts):
    m = Image.new('L', size)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.array(m) > 0


im = Image.open(SRC).convert('RGBA')
a = np.array(im)
al = a[..., 3]
al[al < 16] = 0          # drop the faint glow ChatGPT leaves around the cut-out
al[al >= 236] = 255
a[..., 3] = al

static, arm = a.copy(), a.copy()
static[mask(im.size, ARM), 3] = 0
arm[~mask(im.size, UNDER), 3] = 0

ys, xs = np.nonzero(a[..., 3])
pad = 8
x0, y0, x1, y1 = max(0, xs.min() - pad), max(0, ys.min() - pad), xs.max() + 1 + pad, ys.max() + 1 + pad
s = OUT_H / (y1 - y0)
for name, layer in (('phuu-static', static), ('phuu-arm', arm)):
    out = Image.fromarray(layer[y0:y1, x0:x1], 'RGBA')
    out = out.resize((round(out.width * s), OUT_H), Image.LANCZOS)
    out.save(os.path.join(HERE, 'art', name + '.webp'), quality=90, method=6)
    print(name, out.size, os.path.getsize(os.path.join(HERE, 'art', name + '.webp')) // 1024, 'KB')
print('transform-origin: %.2f%% %.2f%%' % ((PIVOT[0] - x0) / (x1 - x0) * 100, (PIVOT[1] - y0) / (y1 - y0) * 100))
