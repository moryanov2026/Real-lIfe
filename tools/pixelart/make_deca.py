# Децата (Ванчо, Мими, Гошко) се рисуват като другите хора (make_hora.py), после този скрипт
# ги смалява на 3/4 (48x48 в клетка 64x64, стъпили долу в средата). Claude, 28.11.2026.
# Пускане от папката "Real Life":   python tools/pixelart/make_hora.py vancho mimi goshko
#                                   python tools/pixelart/make_deca.py
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

ИГРА = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ДЕЦА = ("vancho", "mimi", "goshko")


def смали(път):
    лист = pygame.image.load(път)
    ш, в = лист.get_size()
    нов = pygame.Surface((ш, в), pygame.SRCALPHA)
    for y in range(0, в, 64):
        for x in range(0, ш, 64):
            кадър = лист.subsurface((x, y, 64, 64))
            малък = pygame.transform.scale(кадър, (48, 48))
            нов.blit(малък, (x + 8, y + 16))
    pygame.image.save(нов, път)


if __name__ == "__main__":
    pygame.init()
    pygame.display.set_mode((1, 1))
    for д in ДЕЦА:
        for край in ("", "_walk", "_dance"):
            п = os.path.join(ИГРА, "assets", "persons", д + край + ".png")
            if os.path.exists(п):
                смали(п)
                print(п)
