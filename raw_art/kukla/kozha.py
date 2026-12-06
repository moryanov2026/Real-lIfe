# Цвят на кожата: пребоядисва кожата на тялото, като пази светлото и сянката.
# Употреба: from kozha import боядисай_кожа; нов = боядисай_кожа(кадър_RGBA, "смугла")
import numpy as np
from PIL import Image
from kukla import части

# средният цвят на кожата (средните тонове). Светлината и сянката се пазят от оригинала.
ТОНОВЕ = {
    "светла":  (232, 186, 160),
    "розова":  (226, 166, 140),
    "средна":  (204, 148, 108),
    "смугла":  (170, 116, 80),
    "мургава": (128, 84, 58),
    "тъмна":   (92, 60, 42),
}


def боядисай_кожа(кадър, тон, рамка=None, средна_глава=None, маска_глава=None, не_кожа=None):
    a = np.array(кадър.convert("RGBA")).astype(float)
    м = части(a.astype(np.uint8))["кожа"]
    if не_кожа is not None:
        м &= ~не_кожа                             # косата, мустаците и брадата не са кожа
    if not м.any():
        return кадър
    rgb = a[..., :3]
    # ръбът на кожата: тъмни червеникави пиксели точно до кожата (контурът) - и тях пребоядисваме
    from scipy import ndimage as nd
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    ръб = nd.binary_dilation(м) & ~м & (a[..., 3] > 128) & (R > G + 12) & (R > B + 20) & (rgb.mean(-1) < 140)
    м = м | ръб
    яркост = rgb.mean(-1)
    средна = np.median(яркост[м])                 # колко светла е кожата средно в този кадър
    цел = np.array(ТОНОВЕ[тон], float)
    дел = np.full(яркост.shape, средна)
    if рамка is not None:                          # лицето е друга картинка - мерим го отделно от тялото
        x0, y0, x1, y1 = рамка
        гл = np.zeros_like(м)
        гл[max(0, y0 - 2):y1 + 4, max(0, x0 - 3):x1 + 3] = True
        if маска_глава is not None:
            гл = маска_глава                     # само пикселите на новото лице
        if средна_глава:
            дел[гл] = средна_глава
        elif (м & гл).sum() > 30:
            дел[гл] = np.median(яркост[м & гл])
    к = (яркост / дел)[..., None]                   # светлото остава по-светло, сянката - по-тъмна
    нов = np.clip(цел * к, 0, 255)
    rgb[м] = нов[м]
    a[..., :3] = rgb
    return Image.fromarray(a.astype(np.uint8))


if __name__ == "__main__":
    import sys
    лист = Image.open(sys.argv[1] if len(sys.argv) > 1 else "m_slab/listove/hodi_otpred.png")
    k = лист.crop((0, 0, 176, 176))
    out = Image.new("RGBA", (176 * len(ТОНОВЕ), 176), (235, 230, 220, 255))
    for i, т in enumerate(ТОНОВЕ):
        out.alpha_composite(боядисай_кожа(k, т), (i * 176, 0))
    out.save("kozha_proba.png"); print("kozha_proba.png")


def средна_на_главата(кадър, рамка, маска=None):
    """Колко светла е кожата на главата - мери се преди косата (иначе косата се брои за кожа)."""
    a = np.array(кадър.convert("RGBA"))
    м = части(a)["кожа"]
    x0, y0, x1, y1 = рамка
    гл = np.zeros_like(м)
    гл[max(0, y0 - 2):y1 + 4, max(0, x0 - 3):x1 + 3] = True
    if маска is not None:
        гл = маска
    if (м & гл).sum() <= 30:
        return None
    return float(np.median(a[..., :3].astype(float).mean(-1)[м & гл]))
