# Листовете на бай Стефан (selyanin) от кадрите от Mage: ходене без мотика (3 реда x 8) и копаене (2 реда x 8).
import numpy as np
from PIL import Image
from izrezhi import кадри_от
HD = 176
РЪСТ = {0: 161, 1: 161, 2: 160}           # колко е висок в листа за ходене (отпред, отзад, профил)
ДОЛУ = 173                                 # краката

def клетка(k, ръст, долу=ДОЛУ, център=None):
    м = ръст / k.height
    w, h = max(1, round(k.width * м)), max(1, round(k.height * м))
    kk = k.resize((w, h), Image.LANCZOS)
    al = np.array(kk)[..., 3]; kk.putalpha(Image.fromarray(np.where(al > 120, 255, 0).astype(np.uint8)))
    c = Image.new('RGBA', (HD, HD))
    x = HD // 2 - w // 2 if център is None else int(round(HD / 2 - център * м))
    c.paste(kk, (x, долу + 1 - h), kk)
    return c

def ред(кадри, ръст, център_по=None):
    л = Image.new('RGBA', (HD * len(кадри), HD))
    for i, k in enumerate(кадри):
        ц = None
        if център_по == "тяло":               # центрирай по горната част (главата/тялото), не по краката
            a = np.array(k)[..., 3] > 0
            горе = a[: k.height // 2]
            xs = np.where(горе.any(axis=0))[0]
            ц = (xs.min() + xs.max()) / 2
        л.paste(клетка(k, ръст, център=ц), (i * HD, 0))
    return л
