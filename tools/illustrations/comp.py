import sys, numpy as np
from PIL import Image
TH = {'svizzero': ('#f1f1ef', '#2b2b2b'), 'grafite': ('#1b1d20', '#d9c79a'), 'salvia': ('#e4eae2', '#3d6a4e'), 'sabbia': ('#efe9df', '#d9a514')}
def hx(c): return np.array([int(c[i:i+2], 16) for i in (1, 3, 5)]) / 255
def comp(base, theme, size=None):
    bg, acc = TH[theme]
    im = np.asarray(Image.open(base + '.png').convert('RGBA')).astype(float) / 255
    try: m = np.asarray(Image.open(base + '_acc.png').convert('L')).astype(float)[..., None] / 255
    except FileNotFoundError: m = np.zeros(im.shape[:2] + (1,))
    rgb = im[..., :3]; a = im[..., 3:]
    # un-premultiplied colour; tint accent by multiply (base renders accent ~white)
    rgb = rgb * (1 - m) + rgb * hx(acc) * 1.2 * m
    out = hx(bg) * (1 - a) + np.clip(rgb, 0, 1) * a
    img = Image.fromarray((out * 255).astype(np.uint8))
    return img.resize((size, size), Image.LANCZOS) if size else img
if __name__ == '__main__':
    ids = sys.argv[1].split(','); ths = sys.argv[2].split(','); s = int(sys.argv[3]) if len(sys.argv) > 3 else 240
    rows = [np.hstack([np.asarray(comp('out/' + i, t, s)) for i in ids]) for t in ths]
    Image.fromarray(np.vstack(rows)).save('out/_sheet.png')
