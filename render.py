# Рисуване на картата и персоните. Ползват го играта (main.py) и редакторът (editor.py).
import math
import os
import time

import shrift
import pygame

import tiles

ПЛОЧКА = tiles.ПЛОЧКА
ПАПКА_ПЕРСОНИ = os.path.join(tiles.ПАПКА_КАРТИНКИ, "persons")   # картинки на хората: assets/persons/<id>.png
ЦВЯТ_СЯНКА = (40, 30, 30)
КАДРИ_ХОДЕНЕ = 8               # кадри в един цикъл на ходене
СКОРОСТ_АНИМАЦИЯ = 6           # кадри в секунда (8 кадъра = една двойна крачка за ~1.3 с)
# Лист за ходене assets/persons/<id>_walk.png: 8 колони x 3 реда по 64x64.
# Ред 1 = надолу (към нас), ред 2 = нагоре (с гръб), ред 3 = надясно.
# Ред 4 = наляво (по желание; ако го няма, наляво = огледало на надясно).
РЕДОВЕ_ХОДЕНЕ = ("down", "up", "right")
_ШРИФТ_НОТИ = None             # нотките над музиканта, когато свири
_СТРАНА_ХОРО = {}              # накъде я води хорото (за огледалните кадри)


def зареди_картинки(плочки, персони=()):
    """Всички картинки веднъж при старта (GAME_RULES, раздел 3)."""
    картинки = tiles.зареди_картинки(плочки)
    return зареди_персони(картинки, персони)


def _hd_персона(картинки, о, файл, има_прозорец):
    """Подробните картинки на героя (assets/hd/persons/<файл>*.png, кадри 128x128). True = има."""
    п = os.path.join(tiles.ПАПКА_КАРТИНКИ, "hd", "persons", файл)
    if not os.path.exists(п + "_walk.png"):
        return False

    def лист(име):
        if not os.path.exists(п + име):
            return None
        л = pygame.image.load(п + име)
        return л.convert_alpha() if има_прозорец else л

    листове = {име: лист("_%s.png" % име) for име in ("walk", "sit", "dance", "play", "dig", "hug")}
    _нарежи(картинки, о["id"], листове)
    # ризата и потурите (новите герои от части): сив слой + слой за боядисване за всеки лист
    дрехи = {}
    for дреха in ДРЕХИ_СЛОЕВЕ:
        if os.path.exists(п + "_%s_walk.png" % дреха):
            дрехи[дреха] = {име: (лист("_%s_%s.png" % (дреха, име)), лист("_%s_%s_boya.png" % (дреха, име)))
                            for име in ("walk", "sit", "dance", "hug", "play")}   # play: само музикантът
    if дрехи:
        картинки["drehi_src:" + о["id"]] = дрехи
        картинки["base_src:" + о["id"]] = листове
    # шубата (shivachnitsa.py): сив лист + слой за боядисване, боядисва се при първото обличане
    if os.path.exists(п + "_shuba_walk.png") and not дрехи:     # старата шуба е за старите листове
        картинки["coat_src:" + о["id"]] = {име: (лист("_shuba_%s.png" % име), лист("_shuba_%s_boya.png" % име))
                                         for име in ("walk", "sit", "dance", "play", "dig", "hug")}
    return True


ДРЕХИ_СЛОЕВЕ = ("poturi", "riza", "sukman")   # редът на обличане: потурите, после ризата отгоре; сукманът (жените)
ЦВЕТОВЕ_ШУБА = None


def _цвят_шуба(име):
    global ЦВЕТОВЕ_ШУБА
    if ЦВЕТОВЕ_ШУБА is None:
        try:
            import json
            with open(os.path.join(tiles.ПАПКА, "data", "shivachnitsa.json"), encoding="utf-8") as f:
                ЦВЕТОВЕ_ШУБА = json.load(f).get("цветове", {})
        except (OSError, ValueError):
            ЦВЕТОВЕ_ШУБА = {}
    return ЦВЕТОВЕ_ШУБА.get(име)


def _боядисай(основа, слой, цвят):
    """Сивата дреха в цвета: слой (сиво = сянката, алфа = колко) x цвета x 2, върху основата."""
    if основа is None:
        return None
    if слой is None or not цвят:
        return основа
    о = основа.copy()
    б = слой.copy()
    б.fill(tuple(цвят) + (255,), special_flags=pygame.BLEND_RGBA_MULT)
    б.blit(б.copy(), (0, 0), special_flags=pygame.BLEND_RGB_ADD)      # x2: средното сиво е 128
    о.blit(б, (0, 0))
    return о


def облечи(картинки, пид, цвят):
    """id на облечения вариант (с шубата в този цвят); прави кадрите първия път."""
    ключ = "%s#шуба#%s" % (пид, цвят)
    if "walk:" + ключ not in картинки:
        изт = картинки.get("coat_src:" + пид) or {}
        ц = _цвят_шуба(цвят)
        _нарежи(картинки, ключ, {име: _боядисай(осн, сл, ц) for име, (осн, сл) in изт.items()})
        for вид in ("walk", "persona", "sit", "dance", "dance_flip", "play", "dig", "hug"):   # няма лист в шуба - старият
            if вид + ":" + ключ not in картинки and вид + ":" + пид in картинки:
                картинки[вид + ":" + ключ] = картинки[вид + ":" + пид]
    return ключ


def облечи_дрехи(картинки, пид, дрехи):
    """id на героя с ризата и потурите в техните цветове ("riza:бяла|poturi:червена"); кадрите - първия път."""
    ключ = "%s#дрехи#%s" % (пид, дрехи)
    if "walk:" + ключ not in картинки:
        цв = dict(ч.split(":", 1) for ч in дрехи.split("|") if ":" in ч)
        изт = картинки.get("drehi_src:" + пид) or {}
        осн = картинки.get("base_src:" + пид) or {}
        листове = {}
        for име in ("walk", "sit", "dance", "hug", "play"):
            л = осн.get(име)
            if л is None:
                continue
            л = л.copy()
            for дреха in ДРЕХИ_СЛОЕВЕ:
                if дреха not in цв or дреха not in изт:
                    continue
                сл, боя = изт[дреха].get(име, (None, None))
                if сл is None:
                    continue
                л.blit(сл, (0, 0))
                л = _боядисай(л, боя, _цвят_шуба(цв[дреха]))
            листове[име] = л
        _нарежи(картинки, ключ, листове)
        for вид in ("walk", "persona", "sit", "dance", "dance_flip", "play", "hug"):   # без "dig": копането ще е мини игра, облеченият стои с новите дрехи
            if вид + ":" + ключ not in картинки and вид + ":" + пид in картинки:
                картинки[вид + ":" + ключ] = картинки[вид + ":" + пид]
    return ключ


def _нарежи(картинки, пид, листове):
    """Нарязва листовете на героя на кадри: walk, sit, dance, play, dig, hug."""
    import zoom
    Г = ПЛОЧКА * zoom.HD
    лист = листове.get

    def кадри(л, ред, брой):
        return [zoom.остър(л.subsurface((к * Г, ред * Г, Г, Г)).copy()) for к in range(брой)]

    л = лист("walk")
    if л is None:
        return
    Г = л.get_height() // 3                    # размерът на кадъра идва от листа (128 или по-голям)
    ходи = {посока: кадри(л, р, КАДРИ_ХОДЕНЕ) for р, посока in enumerate(РЕДОВЕ_ХОДЕНЕ)}
    ходи["left"] = кадри(л, 3, КАДРИ_ХОДЕНЕ) if л.get_height() >= 4 * Г else [zoom.обърни(к) for к in ходи["right"]]
    картинки["walk:" + пид] = ходи
    картинки["persona:" + пид] = ходи["down"][0]
    л = лист("sit")
    if л is not None:
        седи = {посока: кадри(л, р, 4) for р, посока in enumerate(РЕДОВЕ_ХОДЕНЕ)}
        седи["left"] = [zoom.обърни(к) for к in седи["right"]]
        картинки["sit:" + пид] = седи
    л = лист("dance")
    if л is not None and л.get_height() >= 3 * Г:   # хоро: 3 реда (отпред, отзад, профил надясно) x 8 кадъра
        хоро = {посока: кадри(л, р, л.get_width() // Г) for р, посока in enumerate(РЕДОВЕ_ХОДЕНЕ)}
        хоро["left"] = [zoom.обърни(к) for к in хоро["right"]]
        картинки["dance:" + пид] = хоро
    elif л is not None:
        картинки["dance:" + пид] = кадри(л, 0, л.get_width() // Г)
        картинки["dance_flip:" + пид] = [zoom.обърни(к) for к in картинки["dance:" + пид]]
    л = лист("play")
    if л is not None:
        картинки["play:" + пид] = кадри(л, 0, л.get_width() // Г)
    л = лист("dig")                          # копае с мотиката: ред 1 = отпред, ред 2 = отстрани (надясно)
    if л is not None and л.get_height() >= 2 * Г:
        копае = {"down": кадри(л, 0, л.get_width() // Г), "right": кадри(л, 1, л.get_width() // Г)}
        копае["left"] = [zoom.обърни(к) for к in копае["right"]]
        копае["up"] = копае["right"]
        картинки["dig:" + пид] = копае
    л = лист("hug")                               # прегръдка: ред 1 = отпред, ред 2 = отстрани (надясно), 4 кадъра
    if л is not None and л.get_height() >= 2 * Г:
        пр = {"down": кадри(л, 0, л.get_width() // Г), "right": кадри(л, 1, л.get_width() // Г)}
        пр["left"] = [zoom.обърни(к) for к in пр["right"]]
        пр["up"] = пр["right"]
        картинки["hug:" + пид] = пр


def зареди_персони(картинки, персони):
    """Картинките на хората (и на родените по-късно: "sprite" = чия картинка ползва)."""
    има_прозорец = pygame.display.get_surface() is not None
    for о in персони:
        файл = о.get("sprite") or о["id"]
        if _hd_персона(картинки, о, файл, има_прозорец):      # има подробни (двоен размер) - те
            continue
        път = tiles.намери_картинка(os.path.join("persons", файл + ".png"))
        if път:
            к = pygame.image.load(път)
            картинки["persona:" + о["id"]] = к.convert_alpha() if има_прозорец else к
        път = tiles.намери_картинка(os.path.join("persons", файл + "_walk.png"))
        if път:
            лист = pygame.image.load(път)
            лист = лист.convert_alpha() if има_прозорец else лист
            кадри = {}
            for р, посока in enumerate(РЕДОВЕ_ХОДЕНЕ):
                кадри[посока] = [лист.subsurface((к * ПЛОЧКА, р * ПЛОЧКА, ПЛОЧКА, ПЛОЧКА)).copy()
                                 for к in range(КАДРИ_ХОДЕНЕ)]
            if лист.get_height() >= 4 * ПЛОЧКА:     # нарисуван отделен ред наляво
                кадри["left"] = [лист.subsurface((к * ПЛОЧКА, 3 * ПЛОЧКА, ПЛОЧКА, ПЛОЧКА)).copy()
                                 for к in range(КАДРИ_ХОДЕНЕ)]
            else:                                    # иначе огледало на надясно
                кадри["left"] = [pygame.transform.flip(к, True, False) for к in кадри["right"]]
            картинки["walk:" + о["id"]] = кадри
        път = tiles.намери_картинка(os.path.join("persons", файл + "_sit.png"))
        if път:                                  # сядане: 3 реда (надолу, нагоре, надясно) x 4 кадъра
            лист = pygame.image.load(път)
            лист = лист.convert_alpha() if има_прозорец else лист
            седи = {}
            for р, посока in enumerate(РЕДОВЕ_ХОДЕНЕ):
                седи[посока] = [лист.subsurface((к * ПЛОЧКА, р * ПЛОЧКА, ПЛОЧКА, ПЛОЧКА)).copy() for к in range(4)]
            седи["left"] = [pygame.transform.flip(к, True, False) for к in седи["right"]]
            картинки["sit:" + о["id"]] = седи
        път = tiles.намери_картинка(os.path.join("persons", файл + "_dance.png"))
        if път:                                  # танцува хоро: лист 512x64 (отпред) или 512x192 (отпред, отзад, профил)
            лист = pygame.image.load(път)
            лист = лист.convert_alpha() if има_прозорец else лист
            ред = lambda р: [лист.subsurface((к * ПЛОЧКА, р * ПЛОЧКА, ПЛОЧКА, ПЛОЧКА)).copy()
                             for к in range(лист.get_width() // ПЛОЧКА)]
            if лист.get_height() >= 3 * ПЛОЧКА:
                хоро = {посока: ред(р) for р, посока in enumerate(РЕДОВЕ_ХОДЕНЕ)}
                хоро["left"] = [pygame.transform.flip(к, True, False) for к in хоро["right"]]
                картинки["dance:" + о["id"]] = хоро
            else:
                картинки["dance:" + о["id"]] = ред(0)
            if isinstance(картинки["dance:" + о["id"]], list):
                # огледален вариант: когато хорото я води наляво, свободната ръка води напред
                картинки["dance_flip:" + о["id"]] = [pygame.transform.flip(к, True, False)
                                                     for к in картинки["dance:" + о["id"]]]
        път = tiles.намери_картинка(os.path.join("persons", файл + "_play.png"))
        if път:                                  # поза "свири": лист 128x64 (2 кадъра) или 512x64 (8 кадъра)
            лист = pygame.image.load(път)
            лист = лист.convert_alpha() if има_прозорец else лист
            картинки["play:" + о["id"]] = [лист.subsurface((к * ПЛОЧКА, 0, ПЛОЧКА, ПЛОЧКА)).copy()
                                           for к in range(лист.get_width() // ПЛОЧКА)]
    return картинки


def изглед_хоро(ъгъл):
    """Къде е в кръга около музиканта -> кой ред от листа: всички гледат към средата.
    Отпред на кръга (по-близо до нас) е с гръб, отсреща е с лице, най-отстрани е в профил."""
    if ъгъл is None:
        return "down"
    к, с = math.cos(ъгъл), math.sin(ъгъл)
    if abs(к) > 0.93:
        return "left" if к > 0 else "right"
    return "up" if с > 0 else "down"


def кадър_на_персона(п, картинки, време):
    """Кой кадър да се покаже: при ходене се сменят 8 кадъра, на място стои първият."""
    if п.get("coat") and картинки.get("coat_src:" + п["id"]):     # облечен в шуба (зимата)
        п = dict(п, id=облечи(картинки, п["id"], п["coat"]))
    elif п.get("drehi") and картинки.get("drehi_src:" + п["id"]):   # риза и потури в техните цветове
        п = dict(п, id=облечи_дрехи(картинки, п["id"], п["drehi"]))
    if п.get("hug") and картинки.get("hug:" + п["id"]):         # прегръща: разтваря ръце и остава прегърнал
        пр = картинки["hug:" + п["id"]].get(п.get("dir", "down")) or картинки["hug:" + п["id"]]["down"]
        return пр[min(len(пр) - 1, int(време * 6) % (len(пр) + 4))]
    if п.get("sit") and картинки.get("sit:" + п["id"]):       # седи: 2 кадъра сядане, после 2 кадъра седене
        кадри = картинки["sit:" + п["id"]].get(п["sit"]) or картинки["sit:" + п["id"]]["down"]
        от_кога = time.perf_counter() - п.get("седна_в", 0)
        if от_кога < 0.12:
            return кадри[0]
        if от_кога < 0.24:
            return кадри[1]
        return кадри[2 + int(време * 1.2) % 2]
    if п.get("dance") and isinstance(картинки.get("dance:" + п["id"]), dict):   # хоро с 3 изгледа
        хоро = картинки["dance:" + п["id"]][изглед_хоро(п.get("horo_a"))]
        return хоро[int(време * (6 + 6 * п["dance"])) % len(хоро)]
    if п.get("dance") and картинки.get("dance:" + п["id"]):   # хоро: собствени кадри, по-бързо при хубава музика
        посока = п.get("dir")
        if посока in ("left", "right"):          # нагоре/надолу пазим последната страна
            _СТРАНА_ХОРО[п["id"]] = посока
        наляво = _СТРАНА_ХОРО.get(п["id"]) == "left"
        хоро = картинки["dance_flip:" + п["id"]] if наляво else картинки["dance:" + п["id"]]
        return хоро[int(време * (6 + 6 * п["dance"])) % len(хоро)]
    if п.get("dig") and картинки.get("dig:" + п["id"]):       # копае с мотиката (ferma.py)
        копае = картинки["dig:" + п["id"]].get(п.get("dir", "down")) or картинки["dig:" + п["id"]]["down"]
        return копае[int(време * 8) % len(копае)]
    if п.get("play") and картинки.get("play:" + п["id"]):     # свири: сменя 2 кадъра в такт
        свири = картинки["play:" + п["id"]]
        return свири[int(време * (3 if len(свири) <= 2 else 7)) % len(свири)]   # старият лист: 2 кадъра; новият: 8
    кадри = картинки.get("walk:" + п["id"])
    if not кадри:
        return картинки.get("persona:" + п["id"])
    посока = п.get("dir", "down")
    if посока not in кадри:
        посока = "down"
    if п.get("walk"):
        отместване = sum(ord(б) for б in п["id"]) % КАДРИ_ХОДЕНЕ   # да не крачат всички в такт
        индекс = (int(време * СКОРОСТ_АНИМАЦИЯ) + отместване) % КАДРИ_ХОДЕНЕ
    else:
        индекс = 0
    return кадри[посока][индекс]


КРАКА_НАПРЕД = 12                 # седналият настрани: с колко пиксела стъпалата са пред пейката
СЕДНАЛ_НАПРЕД = 0                 # седналият настрани: с колко пиксела краката излизат пред пейката
СЕДНАЛ_НАДОЛУ = 8
СЕДАЛКА_ГОРЕ = 22                 # колко над точката на сядане е кръстът на седналия с гръб

_КРАКА = {}
_СЕДИ = []


def _нарисувано_седнал():
    """Героите със седнал отстрани, нарисуван наново (data/sedi_otstrani.json, tools/heroi_hd/sedi_mage.py)."""
    if not _СЕДИ:
        try:
            import json
            with open(os.path.join(tiles.ПАПКА, "data", "sedi_otstrani.json"), encoding="utf-8") as f:
                _СЕДИ.append(set(json.load(f)))
        except (OSError, ValueError):
            _СЕДИ.append(set())
    return _СЕДИ[0]


def _крака_напред(к, посока):
    """Седнал настрани: бедрата се извиват напред и стъпалата отиват пред пейката (към масата).
    Под кръста всеки ред се мести напред; надолу все повече, докато стигне КРАКА_НАПРЕД."""
    ключ = (id(к), посока)
    if ключ not in _КРАКА:
        м = pygame.Surface.get_width(к) // max(1, к.get_width())
        W, H = pygame.Surface.get_size(к)
        кутия = pygame.Surface.get_bounding_rect(к)
        кръст = кутия.bottom - int(кутия.height * 0.22)
        нов = pygame.Surface((W, H), pygame.SRCALPHA)
        нов.blit(к, (0, 0), (0, 0, W, кръст))
        дълго = max(1, кутия.bottom - кръст)
        for ред in range(кръст, H):
            т = min(1.0, (ред - кръст) / (дълго * 0.5))
            нов.blit(к, (int(посока * т * КРАКА_НАПРЕД * м), ред), (0, ред, W, 1))
        import zoom
        _КРАКА[ключ] = (к, zoom.остър(нов) if м > 1 else нов)   # пазим и к, за да не се преизползва id
    return _КРАКА[ключ][1]


_СЯНКА = []


def _сянка():
    """Мека сянка под краката: 3 елипси една в друга, полупрозрачни."""
    if not _СЯНКА:
        с = pygame.Surface((40, 12), pygame.SRCALPHA)
        for и, (ш, в, а) in enumerate(((40, 12, 40), (32, 9, 45), (22, 6, 50))):
            pygame.draw.ellipse(с, (30, 22, 20, а), ((40 - ш) // 2, (12 - в) // 2, ш, в))
        _СЯНКА.append(с)
    return _СЯНКА[0]


_ТЪМНИ = {}
_КОН = {}


def _кон_картинка(име):
    if име not in _КОН:
        път = os.path.join(tiles.ПАПКА_КАРТИНКИ, "kon", име + ".png")
        try:
            к = pygame.image.load(път)
            _КОН[име] = к.convert_alpha() if pygame.display.get_surface() else к
        except (OSError, pygame.error):
            _КОН[име] = None
    return _КОН[име]


def нарисувай_на_кон(екран, п, картинки, x, y):
    """Конят (и каруцата) под ездача; ездачът седи на гърба му."""
    посока = п.get("dir", "down")
    кадър = int(pygame.time.get_ticks() / 160) % 2 if п.get("walk") else 0
    с_каруца = п.get("kon") == "к"
    наляво = посока == "left"
    if посока in ("left", "right"):
        кон = _кон_картинка("kon_side_%d" % кадър)
        каруца = _кон_картинка("karutsa_side") if с_каруца else None
        if наляво:
            кон = pygame.transform.flip(кон, True, False) if кон else None
            каруца = pygame.transform.flip(каруца, True, False) if каруца else None
        екран.blit(_сянка(), (x - 20, y - 11))
        if каруца:
            екран.blit(каруца, (x + (18 if наляво else -82), y - каруца.get_height() + 2))
        if кон:
            екран.blit(кон, (x - кон.get_width() // 2, y - кон.get_height() + 2))
        седло_x, седло_y = x + (6 if наляво else -6), y - 40
    else:
        кон = _кон_картинка("kon_%s_%d" % ("up" if посока == "up" else "down", кадър))
        каруца = _кон_картинка("karutsa_front") if с_каруца else None
        if каруца and посока == "down":
            екран.blit(каруца, (x - каруца.get_width() // 2, y - кон.get_height() - 8 if кон else y - 60))
        екран.blit(_сянка(), (x - 20, y - 11))
        if кон:
            екран.blit(кон, (x - кон.get_width() // 2, y - кон.get_height() + 2))
        седло_x, седло_y = x, y - 36
    седи = картинки.get("sit:" + п["id"])
    if седи:
        кадри = седи.get(посока) or седи.get("down")
        к = кадри[0] if кадри else None
    else:
        к = кадър_на_персона(dict(п, walk=False), картинки, 0)
    if к is not None and п.get("cherno"):
        к = тъмни_дрехи(к)
    if к is not None:
        if not седи:                                   # без седнал кадър: краката се скриват зад коня
            к = к.subsurface((0, 0, к.get_width(), max(1, к.get_height() - 18)))
        екран.blit(к, (седло_x - к.get_width() // 2, седло_y - к.get_height() + 14))
    if посока == "up" and каруца:
        екран.blit(каруца, (x - каруца.get_width() // 2, y - 20))


def тъмни_дрехи(к):
    """Същият кадър с тъмни дрехи: лицето и ръцете (кожата) остават, всичко друго потъмнява до черно-сиво."""
    кл = id(к)
    if кл in _ТЪМНИ and _ТЪМНИ[кл][0] is к:
        return _ТЪМНИ[кл][1]
    import zoom
    н = pygame.Surface.copy(к)                  # истинските пиксели (подробните картинки са HD пъти по-големи)
    try:
        import numpy as np
        rgb = pygame.surfarray.pixels3d(н)
        r, g, b = (rgb[..., 0].astype(np.int16), rgb[..., 1].astype(np.int16), rgb[..., 2].astype(np.int16))
        кожа = (r > 95) & (g > 55) & (b > 30) & (r > g) & (g >= b) & ((r - b) > 40) & ((r - g) > 12) & ((r - g) < 90)
        сиво = ((r + g + b) // 3 * 0.42 + 6).astype(np.int16)
        for ки, доб in ((0, 0), (1, 1), (2, 6)):
            канал = rgb[..., ки]
            канал[~кожа] = np.clip(сиво[~кожа] + доб, 0, 255).astype(np.uint8)
        del rgb
    except Exception:                            # без numpy: всичко малко по-тъмно
        н.fill((95, 95, 105), special_flags=pygame.BLEND_RGB_MULT)
    if isinstance(к, zoom.Остър):
        н = zoom.остър(н)
    if len(_ТЪМНИ) > 3000:
        _ТЪМНИ.clear()
    _ТЪМНИ[кл] = (к, н)
    return н


ОДЕЯЛО_ОТ = 41                    # леглото (assets/leglo.png, 64x128): от този ред надолу е одеялото и долната табла
ГЛАВА_НА = 16                     # на кой ред от леглото е горният край на главата (възглавницата е на 22-38)
_ЛЕГЛО = []


def _одеяло():
    """Долната част на леглото (одеялото и таблата) - рисува се върху легналия, за да е завит."""
    if not _ЛЕГЛО:
        try:
            к = pygame.image.load(os.path.join(tiles.ПАПКА_КАРТИНКИ, "leglo.png"))
            к = к.convert_alpha() if pygame.display.get_surface() else к
            _ЛЕГЛО.append(к.subsurface((0, ОДЕЯЛО_ОТ, к.get_width(), к.get_height() - ОДЕЯЛО_ОТ)).copy())
        except (OSError, pygame.error, ValueError):
            _ЛЕГЛО.append(None)
    return _ЛЕГЛО[0]


def нарисувай_легнал(екран, п, картинки, x, y):
    """Лежи в леглото (легло 64x128): x, y = 14 над долния край на леглото. Главата е на възглавницата,
    отгоре се рисува одеялото на самото легло (родопското одеяло на учениците)."""
    горе = y - 2 * ПЛОЧКА + 14                   # горният ръб на леглото
    к = кадър_на_персона(dict(п, dir="down", walk=False, sit="", dance=0, play=False), картинки, 0.0)
    if к and п.get("cherno"):
        к = тъмни_дрехи(к)
    if к:
        кутия = pygame.Surface.get_bounding_rect(к)
        м = max(1, pygame.Surface.get_width(к) // max(1, к.get_width()))   # подробните картинки са по-големи (zoom.HD)
        глава_горе = кутия.top // м
        видимо = min(к.get_height() - глава_горе, ОДЕЯЛО_ОТ - ГЛАВА_НА + 6)   # глава и рамене (долу ги покрива одеялото)
        парче = к.subsurface((0, глава_горе, к.get_width(), видимо))
        екран.blit(парче, (x - к.get_width() // 2, горе + ГЛАВА_НА))
    одеяло = _одеяло()
    if одеяло:
        екран.blit(одеяло, (x - одеяло.get_width() // 2, горе + ОДЕЯЛО_ОТ))
    else:                                          # няма картинка на леглото - старото нарисувано одеяло
        одеяло = pygame.Rect(x - 26, горе + 34, 52, 2 * ПЛОЧКА - 14 - 40)
        pygame.draw.rect(екран, (120, 60, 50), одеяло, border_radius=6)
        pygame.draw.rect(екран, (80, 40, 34), одеяло, 2, border_radius=6)
    т = pygame.time.get_ticks() / 1000.0
    for и in range(3):                             # z z z
        ф = (т * 0.7 + и / 3.0) % 1.0
        шр = _шрифт_z(10 + и * 3)
        z = шр.render("z", True, (230, 235, 255))
        z.set_alpha(int(255 * (1 - ф)))
        екран.blit(z, (x + 14 + и * 6 + int(4 * math.sin(т * 2 + и)), горе - int(ф * 26) - и * 6))


_Z_ШРИФТОВЕ = {}


def _шрифт_z(размер):
    if размер not in _Z_ШРИФТОВЕ:
        _Z_ШРИФТОВЕ[размер] = pygame.font.Font(None, размер + 8)
    return _Z_ШРИФТОВЕ[размер]


def нарисувай_персона(екран, п, картинки, кам_x, кам_y):
    """п е речник с x, y (краката), id, color."""
    x, y = int(п["x"]) - кам_x, int(п["y"]) - кам_y
    if п.get("_спрайт") is not None:            # животно / предмет с готов кадър (кравата - klient_krava.py)
        к = п["_спрайт"]
        ш = п.get("_сянка_ш", 40)
        сянка = pygame.Surface((ш, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(сянка, (0, 0, 0, 60), сянка.get_rect())
        екран.blit(сянка, (x - ш // 2, y - 9))
        екран.blit(к, (x - к.get_width() // 2, y - к.get_height() + 3))
        return
    if п.get("lie"):                            # в леглото: главата на възглавницата, тялото под одеялото
        нарисувай_легнал(екран, п, картинки, x, y)
        return
    if not п.get("sit"):                        # седналият няма сянка на пода (столът е под него)
        екран.blit(_сянка(), (x - 20, y - 11))   # сянката се рисува от кода, не е в картинката: мека, полупрозрачна
    if п.get("kon"):                            # на кон (и с каруца) - selo3.py
        нарисувай_на_кон(екран, п, картинки, x, y)
        return
    к = кадър_на_персона(п, картинки, pygame.time.get_ticks() / 1000.0)
    if к and п.get("cherno"):                   # тъмните (траурни) дрехи - временни, по избор
        к = тъмни_дрехи(к)
    if п.get("sit") and not картинки.get("sit:" + п["id"]):
        # няма нарисувано сядане: героят се снишава на стола (краката се скриват)
        if к:
            ниско = к.subsurface((0, 0, к.get_width(), к.get_height() - 12))
            екран.blit(ниско, (x - к.get_width() // 2, y - к.get_height() + 6))
            return
        y += 10
    if к and п.get("sit") in ("left", "right") and картинки.get("sit:" + п["id"]):
        # седи настрани: кръстът е на пейката, а краката висят пред нея (към масата)
        напред = СЕДНАЛ_НАПРЕД if п["sit"] == "right" else -СЕДНАЛ_НАПРЕД
        if п["id"] not in _нарисувано_седнал():               # нарисуваните (Mage / ученик) си седят правилно
            к = _крака_напред(к, 1 if п["sit"] == "right" else -1)
        екран.blit(к, (x + напред - к.get_width() // 2, y + СЕДНАЛ_НАДОЛУ - к.get_height()))
        return
    if к and п.get("sit") == "up" and картинки.get("sit:" + п["id"]):
        # седи с гръб към нас: краката са под масата и не се виждат, кръстът е върху седалката
        кутия = pygame.Surface.get_bounding_rect(к)
        м = pygame.Surface.get_width(к) // max(1, к.get_width())        # подробните картинки са по-големи (zoom.HD)
        рязане = (кутия.bottom - int(кутия.height * 0.24)) // м
        горе = к.subsurface((0, 0, к.get_width(), рязане))
        ш = кутия.width // м
        сянка = pygame.Surface((ш + 8, 10), pygame.SRCALPHA)          # сянка на седалката под него
        pygame.draw.ellipse(сянка, (30, 20, 16, 90), сянка.get_rect())
        екран.blit(сянка, (x - (ш + 8) // 2, y - СЕДАЛКА_ГОРЕ - 3))
        екран.blit(горе, (x - к.get_width() // 2, y - СЕДАЛКА_ГОРЕ - рязане))
        return
    if п.get("dance") and not картинки.get("dance:" + п["id"]):   # без кадри за хоро: поне подскача в ритъма
        т = pygame.time.get_ticks() / 1000.0
        фаза = sum(ord(б) for б in п["id"]) % 7
        y -= int(abs(math.sin(т * 6.5 + фаза * 0.4)) * (2 + 5 * п["dance"]))
    if к:
        екран.blit(к, (x - к.get_width() // 2, y - к.get_height()))
        return
    # Няма картинка: тяло и глава в цвета на персоната (правило 5)
    цвят = п.get("color", [200, 200, 200])
    тяло = pygame.Rect(x - 14, y - 40, 28, 38)
    глава = pygame.Rect(x - 11, y - 62, 22, 22)
    pygame.draw.rect(екран, цвят, тяло)
    pygame.draw.rect(екран, tiles.ЦВЯТ_КОНТУР, тяло, 1)
    pygame.draw.rect(екран, (235, 200, 170), глава)
    pygame.draw.rect(екран, tiles.ЦВЯТ_КОНТУР, глава, 1)


def _стена_отгоре(картинки):
    """Ръбът на стената отгоре (ако няма картинка: тъмно сив)."""
    if "wall_top" not in картинки:
        к = pygame.Surface((ПЛОЧКА, ПЛОЧКА))
        к.fill((84, 74, 66))
        картинки["wall_top"] = к
    return картинки["wall_top"]


def _ръбове(екран, x, y, клетки, отворени, кам_x, кам_y):
    """Тъмен контур по страните на ръба отгоре, където до стената няма стена."""
    px, py = x * ПЛОЧКА - кам_x, y * ПЛОЧКА - ПЛОЧКА // 2 - кам_y
    ц = (30, 20, 16)
    if (x - 1, y) not in клетки:
        pygame.draw.rect(екран, ц, (px, py, 2, ПЛОЧКА))
    if (x + 1, y) not in клетки:
        pygame.draw.rect(екран, ц, (px + ПЛОЧКА - 2, py, 2, ПЛОЧКА))
    if (x, y - 1) not in клетки:
        pygame.draw.rect(екран, ц, (px, py, ПЛОЧКА, 2))
    if (x, y + 1) not in клетки or (x, y + 1) in отворени:
        pygame.draw.rect(екран, ц, (px, py + ПЛОЧКА - 2, ПЛОЧКА, 2))
        # малка сянка върху пода под ръба
        сянка = pygame.Surface((ПЛОЧКА, 6), pygame.SRCALPHA)
        сянка.fill((0, 0, 0, 60))
        екран.blit(сянка, (px, py + ПЛОЧКА))


def нарисувай_карта(екран, карта, плочки, картинки, кам_x, кам_y, персони=(), под=()):
    """Подът, после предметите и персоните, подредени по долния ръб (Y-сортиране).
    Стените се показват сами по два начина (GAME_RULES 6):
      - под стената има под (не празно) -> лице (wall.png / window.png / door.png), горната стена на стаята;
      - иначе                -> ръб отгоре (wall_top.png / door_top.png), страничните и долната стена."""
    вис = карта["height"]
    стени = {(о["x"], о["y"]): о["name"] for о in карта["objects"] if о["name"] in tiles.СТЕНИ}
    for y, ред in enumerate(карта["floor"]):
        for x, име in enumerate(ред):
            if име in плочки and стени.get((x, y)) not in ("wall", "window"):   # под стените не трябва под
                tiles.нарисувай_плочка(екран, картинки[име], плочки[име], x, y, кам_x, кам_y)
    for (к, x, y, жадно) in под:                 # върху пода: растенията на нивите
        екран.blit(к, (x - кам_x, y - кам_y))
        if жадно:                                # жадно: малка капка
            pygame.draw.circle(екран, (90, 160, 230), (x + 54 - кам_x, y + 10 - кам_y), 4)
    плътни = {к for к, и in стени.items() if и not in ("door", "vrata_kirpich")}      # вратите правят дупка в контура
    # лице има само стената, под която има под (вътрешността на стаята)
    лице = {к for к in стени if к[1] + 1 < вис and (к[0], к[1] + 1) not in стени
            and карта["floor"][к[1] + 1][к[0]]}
    # сянка от стените с лице върху пода под тях
    сянка = pygame.Surface((ПЛОЧКА, 10), pygame.SRCALPHA)
    for i in range(10):
        pygame.draw.line(сянка, (0, 0, 0, 70 - i * 7), (0, i), (ПЛОЧКА, i))
    for (x, y) in лице:
        екран.blit(сянка, (x * ПЛОЧКА - кам_x, (y + 1) * ПЛОЧКА - кам_y))
    за_рисуване = []
    for о in карта["objects"]:
        if о["name"] not in плочки or (о.get("_скрий")):
            continue
        к = (о["x"], о["y"])
        if к in стени and к not in лице:
            за_рисуване.append((о["y"] * ПЛОЧКА + ПЛОЧКА // 2, 0, о))   # ръб отгоре: стърчи 32 px нагоре
        else:
            д = плочки[о["name"]]
            ред = 1 if д.get("sort_top") else д["h"]   # изправена маса/пейка: подрежда се по горната клетка,
            за_рисуване.append(((о["y"] + ред) * ПЛОЧКА + д.get("sort_dy", д.get("dy", 0)), 0, о))   # за да не закрива седналите
    for п in персони:
        # седналият на стол, обърнат нагоре, е зад облегалката; иначе е пред стола
        ключ = п["y"] + (0 if not п.get("sit") else (-14 if п["sit"] == "up" else 14)) + (30 if п.get("lie") else 0)
        за_рисуване.append((ключ, 1, п))
    за_рисуване.sort(key=lambda е: (е[0], е[1]))
    for _, вид, е in за_рисуване:
        if вид == 1:
            нарисувай_персона(екран, е, картинки, кам_x, кам_y)
            continue
        к = (е["x"], е["y"])
        if к in стени and к not in лице:
            if е["name"] in ("door", "vrata_kirpich"):
                картинка = картинки.get("door_top") or _стена_отгоре(картинки)
                x, y = к
                if ((x, y - 1) in стени or (x, y + 1) in стени) and not ((x - 1, y) in стени or (x + 1, y) in стени):
                    # вход в странична стена: минава се хоризонтално -> завъртян
                    if "door_top_side" not in картинки:
                        картинки["door_top_side"] = pygame.transform.rotate(картинка, 90)
                    картинка = картинки["door_top_side"]
            elif е["name"] in ("stena_kirpich", "prozorec_kirpich") and "stena_kirpich_top" in картинки:
                картинка = картинки["stena_kirpich_top"]                 # кирпичената стена отгоре (Новият край)
            else:
                картинка = _стена_отгоре(картинки)
            екран.blit(картинка, (е["x"] * ПЛОЧКА - кам_x, е["y"] * ПЛОЧКА - ПЛОЧКА // 2 - кам_y))
            if е["name"] not in ("door", "vrata_kirpich"):
                _ръбове(екран, е["x"], е["y"], плътни, (), кам_x, кам_y)
        else:
            tiles.нарисувай_плочка(екран, е.get("_img") or картинки[е["name"]], плочки[е["name"]], е["x"], е["y"], кам_x, кам_y)


def нарисувай_хоро(екран, персони, кам_x, кам_y, картинки=None):
    """Хорото: всеки протяга къси ръце към двамата си съседи (ръкав в цвета на дрехата + длан).
    Който има свои кадри за хоро (persons/<id>_dance.png), си има нарисувани ръце - на него не добавяме."""
    картинки = картинки or {}
    играчи = [п for п in персони if п.get("dance")]
    if len(играчи) < 2:
        return
    сx = sum(п["x"] for п in играчи) / len(играчи)
    сy = sum(п["y"] for п in играчи) / len(играчи)
    играчи.sort(key=lambda п: math.atan2((п["y"] - сy) / 0.62, п["x"] - сx))
    for и, п in enumerate(играчи):
        if картинки.get("dance:" + п["id"]):
            continue
        for съсед in (играчи[и - 1], играчи[(и + 1) % len(играчи)]):
            dx, dy = съсед["x"] - п["x"], съсед["y"] - п["y"]
            разстояние = math.hypot(dx, dy)
            if разстояние < 1 or разстояние > 170:
                continue
            if abs(dx) < 12:                     # съседът е точно отпред/отзад: ръката би минала през тялото
                continue
            страна = 1 if dx > 0 else -1             # ръката излиза от страната към съседа
            наклон = max(-0.7, min(0.7, dy / abs(dx)))
            рамо = (int(п["x"] + страна * 14) - кам_x, int(п["y"] - 30) - кам_y)
            дължина = min(24, abs(dx) / 2 - 4)
            if дължина < 4:
                continue
            длан = (int(рамо[0] + страна * дължина), int(рамо[1] + наклон * дължина + 3))
            цвят = п.get("color", [200, 200, 200])
            pygame.draw.line(екран, (30, 20, 16), рамо, длан, 6)
            pygame.draw.line(екран, цвят, рамо, длан, 4)
            pygame.draw.circle(екран, (30, 20, 16), длан, 4)
            pygame.draw.circle(екран, (236, 196, 160), длан, 3)


def нарисувай_имена(екран, шрифт, персони, кам_x, кам_y, мое_id=None):
    """Имената над главите: жълто = играч, сиво = NPC, зелено = ти."""
    for п in персони:
        if п["id"] == мое_id:
            цвят, текст = (120, 255, 120), "%s (ти)" % п["name"]
        elif п.get("ctrl") == "human":
            цвят, текст = (255, 220, 60), "%s [%s]" % (п["name"], п.get("player", ""))
        else:
            цвят, текст = (200, 200, 200), п["name"]
        надпис = шрифт.render(текст, True, цвят)
        x = int(п["x"]) - кам_x - надпис.get_width() // 2
        y = int(п["y"]) - кам_y - 104
        фон = pygame.Surface((надпис.get_width() + 6, надпис.get_height() + 2), pygame.SRCALPHA)
        фон.fill((0, 0, 0, 140))
        екран.blit(фон, (x - 3, y - 1))
        екран.blit(надпис, (x, y))
        if п.get("play"):                       # свири: нотки се вдигат над главата
            т = pygame.time.get_ticks() / 1000.0
            for к in range(3):
                фаза = (т * 0.8 + к / 3.0) % 1.0
                нx = int(п["x"]) - кам_x + int(14 * __import__("math").sin(фаза * 6 + к)) + (к - 1) * 10
                нy = y - 6 - int(фаза * 34)
                global _ШРИФТ_НОТИ
                if _ШРИФТ_НОТИ is None:
                    _ШРИФТ_НОТИ = shrift.шрифт(24, bold=True)
                нота = _ШРИФТ_НОТИ.render("♪♫♪"[к], True, (255, 230, 120))
                нота.set_alpha(int(255 * (1 - фаза)))
                екран.blit(нота, (нx, нy))


# ---------- поръчки: балончета, храна в ръцете, приготвяне на мебелите ----------
_ПРЕДМЕТИ = {}                 # кеш: картинките от assets/items/<ключ>.png


_РАСТЕНИЯ = {}


def картинка_растение(име):
    """assets/rasteniya/<култура>_<етап>.png (64x64) или None."""
    if име not in _РАСТЕНИЯ:
        път = tiles.намери_картинка(os.path.join("rasteniya", име + ".png"))
        к = pygame.image.load(път) if път else None
        if к is not None and pygame.display.get_surface():
            к = к.convert_alpha()
        _РАСТЕНИЯ[име] = к
    return _РАСТЕНИЯ[име]


_ЦВЕТОВЕ_ПРЕДМЕТИ = None


def _цветен_предмет(ключ):
    """Предмет с цвят ("pokrivka:синя", "pokrivka_mrasna:синя"): иконката, боядисана по слоя _boya."""
    global _ЦВЕТОВЕ_ПРЕДМЕТИ
    осн, цвят = ключ.split(":", 1)
    мръсна = осн.endswith("_mrasna")
    осн = осн[:-7] if мръсна else осн
    път = tiles.намери_картинка(os.path.join("items", осн + ".png"))
    if not път:
        return None
    if _ЦВЕТОВЕ_ПРЕДМЕТИ is None:
        try:
            import json
            with open(os.path.join(tiles.ПАПКА, "data", "pokrivki.json"), encoding="utf-8") as f:
                _ЦВЕТОВЕ_ПРЕДМЕТИ = json.load(f).get("цветове", {})
        except (OSError, ValueError):
            _ЦВЕТОВЕ_ПРЕДМЕТИ = {}
    к = pygame.image.load(път)
    сл = път.replace(".png", "_boya.png")
    слой = pygame.image.load(сл) if os.path.exists(сл) else None
    к = _боядисай(к, слой, _ЦВЕТОВЕ_ПРЕДМЕТИ.get(цвят))
    if мръсна:
        к = к.copy()
        к.fill((150, 130, 110, 255), special_flags=pygame.BLEND_RGBA_MULT)
        for x, y in ((9, 13), (19, 17), (14, 20)):
            pygame.draw.circle(к, (70, 45, 30), (x, y), 2)
    return к


def картинка_предмет(ключ, размер=32):
    if (ключ, размер) not in _ПРЕДМЕТИ and ":" in ключ:
        к = _цветен_предмет(ключ)
        if к is not None:
            к = к.convert_alpha() if pygame.display.get_surface() else к
            _ПРЕДМЕТИ[(ключ, размер)] = к if размер == к.get_width() else pygame.transform.scale(к, (размер, размер))
    if (ключ, размер) not in _ПРЕДМЕТИ:
        път = tiles.намери_картинка(os.path.join("items", ключ + ".png"))
        if път:
            к = pygame.image.load(път)
            к = к.convert_alpha() if pygame.display.get_surface() else к
        else:                                  # няма картинка: цветно кръгче с буква
            к = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(к, (230, 180, 90), (16, 16), 13)
            pygame.draw.circle(к, (60, 40, 30), (16, 16), 13, 2)
        if размер != к.get_width():
            к = pygame.transform.scale(к, (размер, размер))
        _ПРЕДМЕТИ[(ключ, размер)] = к
    return _ПРЕДМЕТИ[(ключ, размер)]


def _балонче(екран, x, y, ш, в, ръб=(60, 40, 30)):
    """Бяло балонче с опашка надолу; (x, y) е върхът на опашката."""
    кутия = pygame.Rect(x - ш // 2, y - в - 6, ш, в)
    pygame.draw.rect(екран, (255, 252, 240), кутия, border_radius=8)
    pygame.draw.rect(екран, ръб, кутия, 2, border_radius=8)
    pygame.draw.polygon(екран, (255, 252, 240), [(x - 5, кутия.bottom - 2), (x + 5, кутия.bottom - 2), (x, y)])
    pygame.draw.lines(екран, ръб, False, [(x - 5, кутия.bottom - 1), (x, y), (x + 5, кутия.bottom - 1)], 2)
    return кутия


def нарисувай_поръчки(екран, персони, станции, кам_x, кам_y, търпение=90):
    """Над гостите: какво искат (и колко още ще чакат). В ръцете на персонала: какво носят.
    Над мебелите: лента, докато се приготвя, и готовото нещо отгоре."""
    for с in станции:
        x, y = с["x"] * ПЛОЧКА - кам_x, с["y"] * ПЛОЧКА - кам_y
        if с.get("ready"):
            подскок = int(2 * math.sin(time.time() * 5))
            екран.blit(картинка_предмет(с["item"]), (x + 16, y - 6 + подскок))
            if с.get("n", 1) > 1:                                    # колко порции има в тенджерата
                _брой_порции(екран, с["n"], x + 46, y - 4 + подскок)
        else:
            pygame.draw.rect(екран, (30, 20, 16), (x + 6, y - 10, 52, 9), border_radius=3)
            pygame.draw.rect(екран, (250, 200, 70), (x + 8, y - 8, int(48 * с.get("p", 0)), 5), border_radius=2)
            екран.blit(картинка_предмет(с["item"], 16), (x + 24, y - 30))
    for п in персони:
        x, y = int(п["x"]) - кам_x, int(п["y"]) - кам_y
        if п.get("want"):
            кутия = _балонче(екран, x, y - 108, 44, 44)
            екран.blit(картинка_предмет(п["want"]), (кутия.x + 6, кутия.y + 4))
            дял = max(0.0, min(1.0, п.get("wait", 0) / float(търпение)))
            цвят = (90, 200, 90) if дял > 0.5 else (240, 200, 60) if дял > 0.25 else (230, 70, 50)
            pygame.draw.rect(екран, (60, 50, 40), (кутия.x + 5, кутия.bottom - 7, кутия.w - 10, 4))
            pygame.draw.rect(екран, цвят, (кутия.x + 5, кутия.bottom - 7, int((кутия.w - 10) * дял), 4))
        elif п.get("angry"):
            кутия = _балонче(екран, x, y - 108, 30, 30, ръб=(200, 40, 30))
            pygame.draw.rect(екран, (220, 40, 30), (кутия.centerx - 2, кутия.y + 5, 4, 12))
            pygame.draw.rect(екран, (220, 40, 30), (кутия.centerx - 2, кутия.y + 20, 4, 4))
        if п.get("eat"):                       # яде / пие: нещото е пред него на масата
            отм = {"down": (0, 6), "up": (0, -46), "right": (16, -20), "left": (-16, -20)}.get(п.get("dir"), (0, 6))
            екран.blit(картинка_предмет(п["eat"], 16), (x - 8 + отм[0], y - 8 + отм[1]))
        if п.get("hold"):                      # носи: вдигнато пред гърдите
            екран.blit(картинка_предмет(п["hold"], 32), (x - 16, y - 54))


def ред_с_фон(екран, надпис, x, y):
    """Надпис горе вляво с полупрозрачна тъмна ивица отдолу, за да се чете върху пода."""
    фон = pygame.Surface((надпис.get_width() + 8, надпис.get_height() + 2), pygame.SRCALPHA)
    фон.fill((0, 0, 0, 120))
    екран.blit(фон, (x - 4, y - 1))
    екран.blit(надпис, (x, y))


_ШРИФТ_ПОРЦИИ = []


def _брой_порции(екран, брой, x, y):
    if not _ШРИФТ_ПОРЦИИ:
        _ШРИФТ_ПОРЦИИ.append(shrift.шрифт(14, bold=True))
    т = _ШРИФТ_ПОРЦИИ[0].render("x%d" % брой, True, (255, 245, 210))
    фон = pygame.Surface((т.get_width() + 6, т.get_height()), pygame.SRCALPHA)
    фон.fill((40, 25, 15, 200))
    екран.blit(фон, (x - 3, y))
    екран.blit(т, (x, y))


def нарисувай_табло_поръчки(екран, шрифт, персони, станции, имена, x, y, търпение=90):
    """Таблото в кръчмата (menu_board): кой какво е поръчал, дали е готово (зелено) и колко още ще чака.
    (x, y) е горният ляв ъгъл на клетката на таблото; списъкът е закачен вдясно от него.
    Мерките са в пиксели на света (екранът е 2 пъти по-голям)."""
    поръчки = [п for п in персони if п.get("want")]
    поръчки.sort(key=lambda п: п.get("wait", 0))              # най-нетърпеливите отгоре
    готови = {с["item"] for с in станции if с.get("ready")}
    редове = поръчки[:6]
    ш, в = 132, 16 + max(1, len(редове)) * 11
    кутия = pygame.Rect(x + ПЛОЧКА - 4, y + 4, ш, в)
    pygame.draw.rect(екран, (58, 40, 26), кутия.inflate(4, 4), border_radius=3)        # дървена рамка
    pygame.draw.rect(екран, (34, 46, 36), кутия, border_radius=2)                       # черната дъска
    екран.blit(шрифт.render("Поръчки (%d)" % len(поръчки), True, (250, 240, 210)), (кутия.x + 4, кутия.y + 2))
    if not редове:
        екран.blit(шрифт.render("няма", True, (170, 180, 170)), (кутия.x + 4, кутия.y + 14))
    for и, п in enumerate(редове):
        yy = кутия.y + 15 + и * 11
        екран.blit(картинка_предмет(п["want"], 8), (кутия.x + 3, yy + 1))
        текст = "%s - %s" % (имена.get(п["want"], п["want"]), п.get("name", ""))
        цвят = (150, 230, 140) if п["want"] in готови else (240, 235, 220)
        екран.blit(шрифт.render(текст[:26], True, цвят), (кутия.x + 14, yy))
        дял = max(0.0, min(1.0, п.get("wait", 0) / float(търпение)))
        лента = (90, 200, 90) if дял > 0.5 else (240, 200, 60) if дял > 0.25 else (230, 70, 50)
        pygame.draw.rect(екран, (20, 26, 22), (кутия.right - 20, yy + 4, 16, 3))
        pygame.draw.rect(екран, лента, (кутия.right - 20, yy + 4, int(16 * дял), 3))


def нарисувай_витрина(екран, витрина, x, y):
    """Над витрината: иконките на ястията и колко порции има от всяко."""
    неща = sorted(витрина.items(), key=lambda к: -к[1])[:4]
    for и, (предмет, брой) in enumerate(неща):            # 2 x 2 над шкафа
        xx, yy = x - 8 + (и % 2) * 40, y - 100 + (и // 2) * 22
        екран.blit(картинка_предмет(предмет, 16), (xx, yy))
        _брой_порции(екран, брой, xx + 18, yy + 2)
