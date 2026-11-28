# Учениците в училищна униформа (Claude, 28.11.2026): по две момчета и две момичета с чанта.
# Носят ги родените в селото деца от 6 до 16 години (zhivot.py, data/uchilishte.json "униформа").
# Пускане от папката "Real Life":   python tools/pixelart/make_uchenici.py
#   assets/persons/uchenik_m1, uchenik_m2, uchenik_zh1, uchenik_zh2 (+ _walk, _dance), смалени като децата
import os
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
import chovek
from chovek import M, SHIRT

СИНЬО = M('#5a7ab8', '#3e5a96', '#2a4070', '#1a2a4c')
СИВО = M('#8a8a94', '#6a6a74', '#4e4e58', '#34343c')
ОБУВКИ = M('#3a3230', '#262020', '#181414', '#0c0a0a')
УЧЕНИЦИ = {
    "uchenik_m1": dict(коса=M('#c89a5a', '#a87a40', '#82582a', '#5a3a18'), риза=SHIRT, елек=СИНЬО, крачоли=СИВО, обувки=ОБУВКИ, торба=True),
    "uchenik_m2": dict(коса=M('#3a2a20', '#2a1e16', '#1c140e', '#100a06'), риза=SHIRT, дреха=СИНЬО, крачоли=СИВО, обувки=ОБУВКИ, торба=True),
    "uchenik_zh1": dict(жена=True, коса=M('#5a3a2a', '#40281c', '#2c1a12', '#1a0e08'), риза=SHIRT, рокля=СИНЬО,
                        престилка=M('#ffffff', '#efebe2', '#d4ccbc', '#a8a090'), обувки=ОБУВКИ, бузи=True, торба=True),
    "uchenik_zh2": dict(жена=True, коса=M('#9a5a3a', '#7a4026', '#582c18', '#3a1c0e'), риза=SHIRT, рокля=СИНЬО,
                        обувки=ОБУВКИ, бузи=True, торба=True, шевици=True),
}

if __name__ == "__main__":
    chovek.ХОРА.update(УЧЕНИЦИ)
    import make_hora
    make_hora.главна(list(УЧЕНИЦИ))
    import make_deca
    for д in УЧЕНИЦИ:
        for край in ("", "_walk", "_dance"):
            п = os.path.join(make_deca.ИГРА, "assets", "persons", д + край + ".png")
            if os.path.exists(п):
                make_deca.смали(п)
    print("assets/persons/uchenik_*")
