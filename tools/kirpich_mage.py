# Съоръженията на кирпичаря от картинките в Mage (Claude, 30.11.2026).
# Като tools/mebeli_mage.py, но маха и сивите сенки под предметите (Mage ги рисува на белия фон).
# Пускане от папката "Real Life":
#   python tools/kirpich_mage.py <картинка> <име>:<ширина в клетки>[:<макс. височина в клетки>] ...
#   (предметите се взимат отляво надясно)
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
import mebeli_mage                      # noqa: E402


def предмети(път):
    a = np.array(Image.open(път).convert("RGB")).astype(int)
    мн, мх = a.min(axis=2), a.max(axis=2)
    фон = (мн > 100) & (мх - мн < 26)                          # бяло и сивото на сянката
    lab, n = ndimage.label(фон)
    ръб = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    маска = ~np.isin(lab, list(ръб))
    маска = ndimage.binary_opening(маска, iterations=2)
    lab2, n2 = ndimage.label(маска)
    if not n2:
        return []
    размери = ndimage.sum(маска, lab2, range(1, n2 + 1))
    голям = max(размери)
    части = []
    for и in range(n2):
        if размери[и] < голям * 0.08:
            continue
        м = ndimage.binary_fill_holes(lab2 == и + 1)
        ys, xs = np.where(м)
        rgba = np.dstack([a.astype(np.uint8), (м * 255).astype(np.uint8)])
        части.append((xs.min(), Image.fromarray(rgba).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))))
    return [ч for _, ч in sorted(части, key=lambda ч: ч[0])]


if __name__ == "__main__":
    път, описания = sys.argv[1], sys.argv[2:]
    части = предмети(път)
    print("%d предмета на картинката" % len(части))
    for ч, оп in zip(части, описания):
        п = оп.split(":")
        mebeli_mage.запиши(ч, п[0], int(п[1]), float(п[2]) if len(п) > 2 and п[2] else None)
