# Дърводелницата и гората (част от света - world.Свят ги наследява). Данните са в data/darvodelnitsa.json.
# Сечене на борове (мини игра Сечене), изделия (мини игра Рендосване): бъчви за избата,
# мебели за кръчмата (наполовина по-евтини в режима за строене), дървени лъжици.
import json
import math
import os

import tiles

ПЪТ = os.path.join(tiles.ПАПКА, "data", "darvodelnitsa.json")


class ДърводелницаМиксин:
    def _дърводелница_начало(self):
        try:
            with open(ПЪТ, encoding="utf-8") as f:
                self.дърв_данни = json.load(f)
        except (OSError, ValueError):
            self.дърв_данни = {"изделия": {}}
        self.дърва = self.дърв_данни.get("дърва_начало", 4)
        self.отсечени = {}                         # "x,y" на бора -> в кой ден е отсечен
        self.готови_мебели = {}                    # masa/stol/peyka -> колко чакат кръчмата
        self.дърв_работа = 0

    def дърводелец(self):
        return next((п for п in self.персони.values() if п.роля == "дърводелец"), None)

    # ---------- гората ----------
    def бор_до(self, п):
        if п.карта != "selo":
            return None
        for к in self.село_инфо.get("гора", []):
            ц = self.център(tuple(к))
            if math.hypot(ц[0] - п.x, ц[1] - п.y) <= 70:
                return к
        return None

    def бор_цял(self, к):
        ден = self.отсечени.get("%d,%d" % tuple(к))
        return ден is None or self.ден - ден >= self.дърв_данни.get("бор_расте_дни", 10)

    def отсечи(self, п, качество):
        к = self.бор_до(п)
        if к is None:
            return False, "Иди до бор в гората (отвъд реката)"
        if not self.бор_цял(к):
            return False, "Това е пън - борът ще порасне пак"
        if качество < 0.3:
            return False, "Брадвата отскочи - опитай пак"
        self.отсечени["%d,%d" % tuple(к)] = self.ден
        брой = max(1, int(round(self.дърв_данни.get("дърва_от_бор", 3) * (0.5 + 0.6 * качество))))
        self.дърва += брой
        return True, "Отсече бора: +%d дърва в дърводелницата (има %d)" % (брой, self.дърва)

    # ---------- изделията ----------
    def направи(self, п, изделие, качество):
        д = self.дърв_данни.get("изделия", {}).get(изделие)
        if not д:
            return False, ""
        if self.дърва < д.get("дърва", 1):
            return False, "Трябват %d дърва (има %d) - секат се в гората" % (д["дърва"], self.дърва)
        if изделие == "bachva" and len(getattr(self, "бъчви", [])) >= self.дърв_данни.get("бъчви_най_много", 6):
            return False, "Избата е пълна с бъчви"
        if качество < 0.3:
            return False, "Не стана - дървото се нацепи"
        self.дърва -= д["дърва"]
        if изделие == "bachva":
            self.бъчви.append({"вид": "празна", "литри": 0, "дни": 0})
            текст = "Направи бъчва - вече в избата (бъчви: %d)" % len(self.бъчви)
        elif изделие == "lazhitsi":
            п.пари += д.get("продава", 6)
            текст = "Направи дървени лъжици и ги продаде за %d лв" % д.get("продава", 6)
        else:
            self.готови_мебели[изделие] = self.готови_мебели.get(изделие, 0) + 1
            текст = "Направи %s - кръчмата ще я купи наполовина по-евтино (B)" % д["име"]
        if изделие != "lazhitsi":
            self.обявления.append("Дърводелецът: %s." % текст.split(" - ")[0].replace("Направи", "направи"))
        return True, текст

    def мебел_отстъпка(self, име):
        """Режимът за строене: ако дърводелецът има готова такава мебел - половин цена."""
        for к, д in self.дърв_данни.get("изделия", {}).items():
            if име in д.get("мебели", []) and self.готови_мебели.get(к, 0) > 0:
                return к
        return None

    def _нужно_изделие(self):
        if len(getattr(self, "бъчви", [])) < self.дърв_данни.get("бъчви_най_много", 6) and self.дърва >= 4:
            return "bachva"
        for к in ("stol", "masa", "peyka"):
            if self.готови_мебели.get(к, 0) < 1 and self.дърва >= self.дърв_данни["изделия"][к]["дърва"]:
                return к
        return "lazhitsi" if self.дърва >= 6 else None          # пази дърва за поръчките

    # ---------- E ----------
    def _дърводелница_действие(self, п):
        if п.карта != "selo":
            return None
        if self.бор_до(п) and п.роля in self.дърв_данни.get("секат", []):
            if п.контролер is None:
                return self.отсечи(п, 0.6)
            return None                                       # мини играта
        if self.до_точка(п, "дърводелница", 100) and п.роля in self.дърв_данни.get("правят", []) and п.контролер is None:
            изделие = self._нужно_изделие()
            return self.направи(п, изделие, 0.7) if изделие else (False, "Няма достатъчно дърва")
        return None

    def дърводелница_клиент(self, п, оп, качество):
        if оп == "sechene" and п.роля in self.дърв_данни.get("секат", []):
            return self.отсечи(п, качество)
        if оп.startswith("dyrvo:") and п.роля in self.дърв_данни.get("правят", []) and self.до_точка(п, "дърводелница", 100):
            return self.направи(п, оп[6:], качество)
        return False, ""

    def _дърводелница_минута(self):
        д = self.дърводелец()
        if (д and д.контролер is None and getattr(self, "хан_поръчан", False) and not self.хан_построен
                and self.дърва >= 1 and self.минути % 30 == 0):
            self.влож_дърва(3)                              # строи хана
        if д and д.контролер is None and self.дърва >= 1 and 8 * 60 <= self.минути <= 18 * 60:
            self.дърв_работа += 1
            if self.дърв_работа >= self.дърв_данни.get("npc_прави_минути", 90):
                self.дърв_работа = 0
                изделие = self._нужно_изделие()
                if изделие:
                    self.направи(д, изделие, 0.7)

    def _npc_дърводелец(self, п, време):
        """Сече, когато няма дърва; иначе стои в дърводелницата."""
        нужно = 4 if not (getattr(self, "хан_поръчан", False) and not self.хан_построен) else 8
        if self.дърва < нужно and 9 * 60 <= self.минути <= 17 * 60:
            бор = next((к for к in self.село_инфо.get("гора", []) if self.бор_цял(к)), None)
            if бор:
                т = self.център(tuple(бор))
                if self._иди(п, "selo", т, време) or math.hypot(т[0] - п.x, т[1] - п.y) < 30:
                    п.маг_работа += време
                    if п.маг_работа > 3:
                        п.маг_работа = 0.0
                        self.отсечи(п, 0.6)
                return True
        т = self._селска_точка("дърводелница")
        if т is None:
            return False
        if self._иди(п, "selo", т, време):
            п.върви, п.посока = False, "up"
        return True

    def дърводелница_за_клиента(self):
        return {"wood": self.дърва, "stumps": [list(map(int, к.split(","))) for к, д in self.отсечени.items()
                                               if self.ден - д < self.дърв_данни.get("бор_расте_дни", 10)],
                "made": self.готови_мебели, "barrels": len(getattr(self, "бъчви", []))}

    def дърводелница_запис(self):
        return {"дърва": self.дърва, "отсечени": self.отсечени, "мебели": self.готови_мебели}

    def дърводелница_зареди(self, д):
        self.дърва = д.get("дърва", self.дърва)
        self.отсечени = д.get("отсечени", {})
        self.готови_мебели = д.get("мебели", {})
