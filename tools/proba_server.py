# Проба на сървъра: пуска сървър и N „ученици“ (ботове), които ходят наоколо. Мери колко бързо върви светът,
# колко данни праща сървърът и дали някой ботът изпада. Claude, 01.12.2026.
#   python tools/proba_server.py 10 30     -> 10 играчи за 30 секунди
#   python tools/proba_server.py 10 30 192.168.1.20   -> ботове към чужд сървър (пусни от друг компютър)
import os
import random
import socket
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import net  # noqa: E402


class Бот:
    def __init__(self, номер, адрес, порт):
        self.номер, self.байтове, self.съобщения, self.пауза_макс, self.изпадна = номер, 0, 0, 0.0, False
        self.с = socket.create_connection((адрес, порт), timeout=15)
        self.с.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        net.изпрати(self.с, {"t": "hello", "name": "бот%d" % номер})
        self.работи = True
        self.персона = None
        threading.Thread(target=self._чети, daemon=True).start()
        threading.Thread(target=self._ходи, daemon=True).start()

    def _чети(self):
        буфер, последно = b"", time.perf_counter()
        try:
            while self.работи:
                данни = self.с.recv(262144)
                if not данни:
                    self.изпадна = True
                    return
                сега = time.perf_counter()
                self.пауза_макс = max(self.пауза_макс, сега - последно) if self.персона else 0.0
                последно = сега
                self.байтове += len(данни)
                буфер += данни
                while b"\n" in буфер:
                    ред, буфер = буфер.split(b"\n", 1)
                    self.съобщения += 1
                    if self.персона is None and ред.startswith(b'{"t": "welcome"'):
                        import json
                        д = json.loads(ред.decode("utf-8"))
                        свободни = [п["id"] for п in д["persons"]]
                        random.Random(self.номер).shuffle(свободни)
                        self.кандидати = свободни
                        self._вземи()
                    elif self.персона == "?" and ред.startswith(b'{"t": "picked"'):
                        self.персона = "ок"
                    elif self.персона == "?" and ред.startswith(b'{"t": "error"'):
                        self._вземи()
        except OSError:
            self.изпадна = self.работи

    def _вземи(self):
        if self.кандидати:
            self.персона = "?"
            net.изпрати(self.с, {"t": "pick", "person": self.кандидати.pop()})

    def _ходи(self):
        г = random.Random(self.номер)
        try:
            while self.работи:
                net.изпрати(self.с, {"t": "input", "dx": г.choice((-1, 0, 1)), "dy": г.choice((-1, 0, 1))})
                time.sleep(0.05)
        except OSError:
            self.изпадна = self.работи

    def спри(self):
        self.работи = False
        try:
            self.с.close()
        except OSError:
            pass


def главна():
    брой = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    секунди = float(sys.argv[2]) if len(sys.argv) > 2 else 30
    адрес = sys.argv[3] if len(sys.argv) > 3 else None
    сървър = None
    if адрес is None:
        import server
        import world
        сървър = server.Сървър(хост="127.0.0.1", порт=0, запис=None).старт()
        порт, адрес = сървър.порт, "127.0.0.1"
        тикове = []
        стар = world.Свят.обнови

        def мерено(self, време):                 # колко време отнема една стъпка на света
            т = time.perf_counter()
            стар(self, време)
            тикове.append(time.perf_counter() - т)
        world.Свят.обнови = мерено
    else:
        порт, тикове = net.ПОРТ, []
    ботове = []
    for и in range(брой):
        ботове.append(Бот(и, адрес, порт))
        time.sleep(0.1)
    начало = time.perf_counter()
    time.sleep(секунди)
    продължи = time.perf_counter() - начало
    for б in ботове:
        б.спри()
    играят = sum(1 for б in ботове if б.персона == "ок")
    изпаднали = sum(1 for б in ботове if б.изпадна)
    мб = sum(б.байтове for б in ботове) / 1e6
    print("Играчи: %d (с персона %d, изпаднали %d) за %.0f с" % (брой, играят, изпаднали, продължи))
    print("Данни към един играч: %.0f KB/s; общо от сървъра: %.1f Mbit/s"
          % (мб * 1000 / брой / продължи, мб * 8 / продължи))
    print("Най-дълго чакане на данни при играч: %.2f с" % max(б.пауза_макс for б in ботове))
    if тикове:
        тикове = тикове[len(тикове) // 5:]        # без първите секунди
        тикове.sort()
        print("Стъпка на света: средно %.1f ms, най-бавните 1%%: %.1f ms (за 20 стъпки/с трябва под 50 ms)"
              % (1000 * sum(тикове) / len(тикове), 1000 * тикове[int(len(тикове) * 0.99)]))
        print("Стъпки в секунда: %.1f (целта е 20)" % (len(тикове) / (продължи * 0.8)))
    if сървър:
        сървър.спри()


if __name__ == "__main__":
    главна()
