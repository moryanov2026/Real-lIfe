# Тестовият режим (Claude, 05.12.2026): бърза проба на механиките. Част от света (world.Свят) като миксин.
# Работи само в "Играй сам" и само ако на този компютър е включен (data/test_rezhim.json: {"вкл": true}).
# Тогава играта се пази в отделен запис (data/saves/igra_test.json) - истинската игра не се пипа.
# Командите идват от клиента (klient_test.py, F12): пренасяне, неща в торбата, пари, часът, енергията.
ИМЕНА_МЕСТА = {"krachma": "Кръчмата", "selo": "Селото", "magazin": "Магазинът", "han": "Ханът", "gora": "Гората",
               "mina": "Мината", "tsarkva": "Църквата", "novo": "Новият край", "grobishte": "Гробището"}


class ТестМиксин:
    def тест_места(self):
        карти = self.карти_за_клиента() if hasattr(self, "карти_за_клиента") else {}
        места = []
        for к in ["krachma"] + sorted(карти):
            if к in [м[0] for м in места]:
                continue
            име = ИМЕНА_МЕСТА.get(к) or (карти.get(к) or {}).get("заглавие") or к
            места.append([к, име])
        return места

    def тест_предмети(self):
        п = {}
        for к, в in self.меню.get("предмети", {}).items():
            п[к] = в.get("име", к)
        for к, в in self.склад_данни.get("продукти", {}).items():
            п.setdefault(к, в.get("име", к))
        if hasattr(self, "маг_данни"):
            for к in self.маг_данни.get("стоки", {}):
                п.setdefault(к, self.маг_име(к))
        изд = getattr(self, "грън_данни", {}).get("изделия", {})
        for к in ["glina", "glina_mesena", "troyanska_kana_neizpisana"] + list(изд) + [к + "_surovo" for к in изд]:
            п.setdefault(к, self.име_на(к))
        for к in ("chashka", "chashka_mrasna"):
            п.setdefault(к, self.име_на(к) if self.име_на(к) != к else {"chashka": "Чашка", "chashka_mrasna": "Мръсна чашка"}[к])
        for к in getattr(self, "стък_данни", {}).get("изделия", {}):
            п.setdefault(к, self.име_на(к))
        for к in getattr(self, "билки_данни", {}).get("отвари", {}):
            п.setdefault(к, self.име_на(к))
        return п

    def тест_команда(self, клиент, с):
        """Връща (успех, текст, данни за клиента или None)."""
        п = next((п for п in self.персони.values() if п.контролер == клиент), None)
        оп = с.get("op")
        if оп == "katalog":
            return True, "", {"места": self.тест_места(), "предмети": sorted(self.тест_предмети().items(), key=lambda к: к[1])}
        if п is None:
            return False, "Първо избери персона", None
        if оп == "mesto":
            карта = str(с.get("map", ""))
            if карта not in dict(self.тест_места()):
                return False, "Няма такова място", None
            п.вкъщи = False
            if п.седи is not None:
                self.стани(п)
            п.лежи = False
            self._прехвърли(п, карта)
            return True, "Пренесе се: %s" % dict(self.тест_места()).get(карта, карта), None
        if оп == "dai":
            к, брой = str(с.get("item", "")), max(1, min(20, int(с.get("n", 5))))
            if к not in self.тест_предмети():
                return False, "Няма такова нещо", None
            остана = self.дай_в_торбата(п, к, брой)
            if остана == брой:
                return False, "Торбата е пълна (I - изхвърли нещо)", None
            return True, "В торбата: %d x %s" % (брой - остана, self.тест_предмети()[к]), None
        if оп == "pari":
            п.пари += int(с.get("n", 100))
            return True, "Имаш %d лв" % п.пари, None
        if оп == "energiya":
            п.енергия = 100.0
            for н in ("глад", "жажда"):
                if н in п.нужди:
                    п.нужди[н] = 0.0
            return True, "Енергията е пълна, не си гладен и жаден", None
        if оп == "vreme":
            import world
            ден = self.ден
            if с.get("utre"):                                    # до утре сутринта (нощта минава сама)
                for _ in range(48 * 60):
                    self.обнови(world.СЕКУНДИ_ЗА_МИНУТА)
                    if self.ден != ден and self.минути >= 7 * 60:
                        break
            else:
                минути = max(1, min(14 * 60, int(с.get("min", 60))))
                for _ in range(минути):
                    self.обнови(world.СЕКУНДИ_ЗА_МИНУТА)
            return True, "Часът е %02d:%02d, ден %d" % (self.минути // 60, self.минути % 60, self.ден), None
        return False, "", None
