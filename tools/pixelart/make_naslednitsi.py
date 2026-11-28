# Дрехите на наследниците (Claude, 28.11.2026): когато дъщеря наследи баща си (или син - майка си),
# тя носи женска носия в цветовете на неговата работа, а синът - мъжка. Плюс по трима обикновени
# селяни и селянки за родените в селото, когато пораснат (16 г.).
# Пускане от папката "Real Life":   python tools/pixelart/make_naslednitsi.py
#   assets/persons/<id>_alt.png, <id>_alt_walk.png, <id>_alt_dance.png   (другият пол на всеки от chovek.py)
#   assets/persons/jitel_m1..3, jitel_zh1..3                               (обикновени селяни и селянки)
#   data/naslednitsi.json - кои картинки има (за zhivot.py)
import json
import os
import sys

ТУК = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ТУК)
import chovek
from chovek import M, SHIRT

ДЕЦА = ("vancho", "mimi", "goshko")
БЯЛО = M('#ffffff', '#f2eee6', '#d8d0c0', '#aca492')
ОБУВКИ_Ж = M('#3a3236', '#2a2428', '#1c181a', '#100c0e')
КАФЯВО = M('#8a6a4e', '#6a4e36', '#4e3826', '#322418')


def по_тъмно(мат):
    return (мат[1], мат[2], мат[3], мат[3])


def обратен(х):
    """Същата работа и същите цветове, другият пол."""
    н = dict(х)
    if х.get("жена"):                                    # жена -> мъж
        for к in ("жена", "забрадка", "рокля", "бузи"):
            н.pop(к, None)
        н["елек"] = х.get("рокля", КАФЯВО)
        н["крачоли"] = по_тъмно(х.get("рокля", КАФЯВО)) if not х.get("престилка") else КАФЯВО
        н["мустаци"] = True
        if х.get("забрадка") and not х.get("шапка"):
            н["шапка"] = "калпак"
        н["коса"] = M('#5a4a3a', '#40342a', '#2c241c', '#1a1410') if not х.get("стар") else х["коса"]
    else:                                                # мъж -> жена
        for к in ("мустаци", "брада", "едър", "елек", "дреха", "крачоли"):
            н.pop(к, None)
        н["жена"], н["бузи"] = True, True
        н["рокля"] = х.get("елек") or х.get("дреха") or х.get("крачоли") or КАФЯВО
        if х.get("шапка") in ("калпак", "каскет") or not х.get("шапка"):
            н.pop("шапка", None)
            н.pop("шапка_цвят", None)
            н["забрадка"] = х.get("шапка_цвят") or х.get("пояс") or БЯЛО
        н["обувки"] = ОБУВКИ_Ж
        н["коса"] = M('#7a4a2a', '#5a341c', '#402412', '#28160a') if not х.get("стар") else х["коса"]
    н.setdefault("риза", SHIRT)
    return н


ОБИКНОВЕНИ = {
    "jitel_m1": dict(коса=M('#5a4a3a', '#40342a', '#2c241c', '#1a1410'), шапка="калпак", мустаци=True, риза=SHIRT,
                     елек=M('#6a8a5a', '#4a6a3e', '#34502a', '#22361a'), пояс=M('#c43a34', '#9a2424', '#721818', '#4a0e10'),
                     крачоли=M('#e6dcc6', '#cfc2a6', '#b0a284', '#867a62'), обувки=M('#4a3a30', '#342822', '#241c18', '#16100c'), шевици=True),
    "jitel_m2": dict(коса=M('#c89a5a', '#a87a40', '#82582a', '#5a3a18'), риза=SHIRT, елек=M('#4a6a9a', '#34507a', '#243a5a', '#16243c'),
                     пояс=M('#f2c230', '#c89a18', '#9a7010', '#6a4a08'), крачоли=M('#8a6a4e', '#6a4e36', '#4e3826', '#322418'),
                     обувки=M('#4a3a30', '#342822', '#241c18', '#16100c')),
    "jitel_m3": dict(коса=M('#3a2a20', '#2a1e16', '#1c140e', '#100a06'), шапка="каскет", шапка_цвят=M('#7a7468', '#5a554c', '#403c36', '#2a2724'),
                     брада=True, мустаци=True, риза=M('#e6dcc6', '#cfc2a6', '#b0a284', '#867a62'),
                     дреха=M('#a07850', '#7e5a38', '#5e4026', '#3e2816'), крачоли=M('#4a4652', '#2e2b34', '#1e1c24', '#121016'),
                     обувки=M('#3a3230', '#262020', '#181414', '#0c0a0a')),
    "jitel_zh1": dict(жена=True, коса=M('#5a3a2a', '#40281c', '#2c1a12', '#1a0e08'), забрадка=M('#e2564e', '#c03430', '#922224', '#601416'),
                      риза=SHIRT, рокля=M('#4a4a6a', '#343452', '#24243a', '#161624'), престилка=M('#ffffff', '#efebe2', '#d4ccbc', '#a8a090'),
                      обувки=ОБУВКИ_Ж, шевици=True, бузи=True),
    "jitel_zh2": dict(жена=True, коса=M('#9a5a3a', '#7a4026', '#582c18', '#3a1c0e'), риза=SHIRT,
                      рокля=M('#9ee08a', '#5cb84a', '#3e8a34', '#245a22'), престилка=M('#ffd85a', '#f0b42a', '#c08a18', '#8a5e0c'),
                      обувки=ОБУВКИ_Ж, бузи=True),
    "jitel_zh3": dict(жена=True, коса=M('#3a2a20', '#2a1e16', '#1c140e', '#100a06'), забрадка=M('#ffffff', '#f2eee6', '#d8d0c0', '#aca492'),
                      риза=SHIRT, рокля=M('#c0506a', '#8a2a48', '#621a34', '#3e0e20'), престилка=M('#9ad0f0', '#4a90c8', '#2e6aa0', '#1c4470'),
                      обувки=ОБУВКИ_Ж, шевици=True, бузи=True),
}


def главна():
    for пид, х in list(chovek.ХОРА.items()):
        if пид not in ДЕЦА and not пид.endswith("_alt") and not пид.startswith("jitel_"):
            chovek.ХОРА[пид + "_alt"] = обратен(х)
    chovek.ХОРА.update(ОБИКНОВЕНИ)
    нови = [к for к in chovek.ХОРА if к.endswith("_alt") or к.startswith("jitel_")]
    import make_hora
    make_hora.главна(нови)
    import make_baba as обща
    with open(os.path.join(обща.ИГРА, "data", "naslednitsi.json"), "w", encoding="utf-8") as f:
        json.dump({"_бележка": "Картинките за наследниците (make_naslednitsi.py): <id>_alt е другият пол на героя; jitel_* - пораснали деца.",
                   "другия_пол": sorted(к[:-4] for к in нови if к.endswith("_alt")),
                   "м": sorted(к for к in нови if к.startswith("jitel_m")),
                   "ж": sorted(к for к in нови if к.startswith("jitel_zh"))}, f, ensure_ascii=False, indent=1)
    print("data/naslednitsi.json")


if __name__ == "__main__":
    главна()
