# Маска на кавала в листа "sviri": права линия от устата до долния край, само по дървените (оранжеви) пиксели.
import json, numpy as np, colorsys
from PIL import Image
HD = 176
def маска(тяло):
    L = np.array(Image.open(f"{тяло}/listove/sviri.png").convert("RGBA")).astype(int)
    гл = json.load(open(f"{тяло}/listove/info.json"))["глави"]["sviri"]
    r, g, b = L[..., 0] / 255, L[..., 1] / 255, L[..., 2] / 255
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    оранж = (L[..., 3] > 0) & (s > 0.4) & (r >= g) & (g >= b) & (mx > 0.25)
    M = np.zeros(L.shape[:2], bool)
    yy, xx = np.mgrid[0:HD, 0:HD]
    for i, (x0, y0, x1, y1) in enumerate(гл):
        o = оранж[:, i * HD:(i + 1) * HD]
        ys, xs = np.nonzero(o & (yy > y1) & (yy < 130) & (xx > (x0 + x1) / 2 + 12))
        if not len(ys):
            continue
        k = np.argmax(xs + ys); ex, ey = xs[k], ys[k]          # долният край на кавала
        sx, sy = x1 - 5, y1 - 4                                  # устата
        dx, dy = ex - sx, ey - sy; n = np.hypot(dx, dy)
        t = np.clip(((xx - sx) * dx + (yy - sy) * dy) / n ** 2, 0, 1)
        d = np.hypot(xx - (sx + t * dx), yy - (sy + t * dy))
        M[:, i * HD:(i + 1) * HD] = (d <= 3.2) & o
    return M
if __name__ == "__main__":
    import sys
    т = sys.argv[1] if len(sys.argv) > 1 else "m_slab"
    M = маска(т); L = np.array(Image.open(f"{т}/listove/sviri.png").convert("RGBA"))
    o = np.zeros_like(L); o[M] = L[M]
    c = Image.new("RGBA", (L.shape[1], L.shape[0] * 2), (40, 40, 40, 255))
    c.alpha_composite(Image.fromarray(L)); c.alpha_composite(Image.fromarray(o), (0, L.shape[0])); c.save("/tmp/kaval.png")
