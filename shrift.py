"""Шрифтът на играта. Идва с играта (assets/fonts, DejaVu Sans Condensed, свободен лиценз),
за да има навсякъде знаците ♥ ♡ ★ ☆ ✓ ✗ ✿ - на Windows Arial ги няма и излизат квадратчета."""
import os
import pygame

ПАПКА = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "fonts")
_КЕШ = {}


def шрифт(размер, bold=False):
    ключ = (размер, bool(bold))
    if ключ not in _КЕШ:
        път = os.path.join(ПАПКА, "DejaVuSansCondensed-Bold.ttf" if bold else "DejaVuSansCondensed.ttf")
        try:
            _КЕШ[ключ] = pygame.font.Font(път, размер)
        except (OSError, FileNotFoundError):
            _КЕШ[ключ] = pygame.font.SysFont("arial", размер, bold=bold)   # ако папката липсва
    return _КЕШ[ключ]
