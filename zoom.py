# Двойният размер на света (29.11.2026). Светът (картата, хората, табелките над сградите) се рисува
# през Платно: всички координати в играта са „на 64“ (както досега), а на екрана излизат x ЗУМ.
#   - старите картинки (64 на плочка) се уголемяват x2 - изглеждат както преди;
#   - подробните картинки (assets/hd/..., 128 на плочка) са Остър: рисуват се 1:1 и остават остри;
#   - надписите над хората (Остър шрифт) също не се разтягат.
# Менютата, книгата, тетрадката и подсказките се рисуват направо на екрана, без Платно.
import collections

import pygame

HD = 2                         # колко пъти по-големи са подробните картинки (assets/hd: 128 на плочка)


class Остър(pygame.Surface):
    """Подробна картинка: истинските ѝ пиксели са HD пъти повече, но за играта е с размера „на 64“."""
    def get_width(self):
        return pygame.Surface.get_width(self) // HD

    def get_height(self):
        return pygame.Surface.get_height(self) // HD

    def get_size(self):
        return (self.get_width(), self.get_height())

    def get_rect(self, **к):
        r = pygame.Rect(0, 0, self.get_width(), self.get_height())
        for ключ, стойност in к.items():
            setattr(r, ключ, стойност)
        return r

    def subsurface(self, rect):
        r = pygame.Rect(rect)
        парче = pygame.Surface.subsurface(self, (r.x * HD, r.y * HD, r.w * HD, r.h * HD))
        return остър(парче)


def остър(картинка):
    """Обикновена картинка (HD пъти по-голяма) -> Остър."""
    if isinstance(картинка, Остър):
        return картинка
    с = Остър(картинка.get_size(), pygame.SRCALPHA)
    с.blit(картинка, (0, 0))
    return с


def обърни(картинка):
    """Огледало, което пази Остър."""
    о = pygame.transform.flip(картинка, True, False)
    return остър(о) if isinstance(картинка, Остър) else о


class ОстърШрифт:
    """Шрифт за надписите в света: буквите са с истинския си размер, не се разтягат."""
    def __init__(self, шрифт, з):
        self.шрифт, self.з = шрифт, з

    def render(self, *а, **к):
        т = self.шрифт.render(*а, **к)
        if self.з == 1:
            return т
        с = _Текст(т.get_size(), pygame.SRCALPHA)
        с.blit(т, (0, 0))
        с.з = self.з
        return с

    def size(self, текст):
        w, h = self.шрифт.size(текст)
        return (w // self.з, h // self.з)

    def get_height(self):
        return self.шрифт.get_height() // self.з

    def get_linesize(self):
        return self.шрифт.get_linesize() // self.з


class _Текст(pygame.Surface):
    з = 2

    def get_width(self):
        return pygame.Surface.get_width(self) // self.з

    def get_height(self):
        return pygame.Surface.get_height(self) // self.з

    def get_size(self):
        return (self.get_width(), self.get_height())

    def get_rect(self, **к):
        r = pygame.Rect(0, 0, self.get_width(), self.get_height())
        for ключ, стойност in к.items():
            setattr(r, ключ, стойност)
        return r


_КЕШ = collections.OrderedDict()       # уголемените картинки: id -> (картинка, уголемена)


def _уголеми(картинка, пъти):
    """Картинката x пъти (пъти може да е и 0.5 - Остър на малък екран)."""
    ключ = (id(картинка), пъти)
    з = _КЕШ.get(ключ)
    if з is not None and з[0] is картинка and з[2] == pygame.Surface.get_size(картинка):
        _КЕШ.move_to_end(ключ)
        return з[1]
    w, h = pygame.Surface.get_size(картинка)
    голяма = pygame.transform.scale(картинка, (max(1, int(w * пъти)), max(1, int(h * пъти))))
    _КЕШ[ключ] = (картинка, голяма, (w, h))
    while len(_КЕШ) > 3000:
        _КЕШ.popitem(last=False)
    return голяма


def _xy(pos):
    if isinstance(pos, pygame.Rect):
        return pos.x, pos.y
    return pos[0], pos[1]


class Платно:
    """Екранът на света: координатите са „на 64“, на екрана излизат x з."""
    def __init__(self, екран, з):
        self.екран, self.з = екран, з

    def get_size(self):
        w, h = self.екран.get_size()
        return (w // self.з, h // self.з)

    def get_width(self):
        return self.get_size()[0]

    def get_height(self):
        return self.get_size()[1]

    def get_rect(self, **к):
        r = pygame.Rect(0, 0, *self.get_size())
        for ключ, стойност in к.items():
            setattr(r, ключ, стойност)
        return r

    def точка(self, x, y):
        return (int(round(x * self.з)), int(round(y * self.з)))

    def fill(self, цвят, rect=None, special_flags=0):
        if rect is None:
            return self.екран.fill(цвят, None, special_flags)
        r = pygame.Rect(rect)
        return self.екран.fill(цвят, (r.x * self.з, r.y * self.з, r.w * self.з, r.h * self.з), special_flags)

    def blit(self, картинка, pos, area=None, special_flags=0):
        x, y = _xy(pos)
        if isinstance(картинка, _Текст):
            пъти, мащаб_area = 1, картинка.з
        elif isinstance(картинка, Остър):
            пъти, мащаб_area = self.з / HD, self.з
        else:
            пъти, мащаб_area = self.з, self.з
        if пъти != 1:
            картинка = _уголеми(картинка, пъти)
        if area is not None:
            a = pygame.Rect(area)
            area = (int(a.x * мащаб_area), int(a.y * мащаб_area), int(a.w * мащаб_area), int(a.h * мащаб_area))
        return self.екран.blit(картинка, (int(round(x * self.з)), int(round(y * self.з))), area, special_flags)


# ---------- pygame.draw върху Платно ----------
def _r(з, rect):
    r = pygame.Rect(rect)
    return pygame.Rect(r.x * з, r.y * з, r.w * з, r.h * з)


def _т(з, т):
    return (т[0] * з, т[1] * з)


def _обвий():
    d = pygame.draw
    if getattr(d, "_зуум", False):
        return
    оригинал = {име: getattr(d, име) for име in ("rect", "ellipse", "circle", "line", "lines", "aaline", "aalines", "polygon", "arc")}

    def rect(s, c, r, width=0, *а, **к):
        if isinstance(s, Платно):
            к = {ключ: (в * s.з if ключ.startswith("border") else в) for ключ, в in к.items()}
            return оригинал["rect"](s.екран, c, _r(s.з, r), width * s.з if width else 0, *а, **к)
        return оригинал["rect"](s, c, r, width, *а, **к)

    def ellipse(s, c, r, width=0):
        if isinstance(s, Платно):
            return оригинал["ellipse"](s.екран, c, _r(s.з, r), width * s.з if width else 0)
        return оригинал["ellipse"](s, c, r, width)

    def circle(s, c, center, radius, width=0, *а, **к):
        if isinstance(s, Платно):
            return оригинал["circle"](s.екран, c, _т(s.з, center), radius * s.з, width * s.з if width else 0, *а, **к)
        return оригинал["circle"](s, c, center, radius, width, *а, **к)

    def line(s, c, a, b, width=1):
        if isinstance(s, Платно):
            return оригинал["line"](s.екран, c, _т(s.з, a), _т(s.з, b), max(1, width * s.з))
        return оригинал["line"](s, c, a, b, width)

    def lines(s, c, closed, точки, width=1):
        if isinstance(s, Платно):
            return оригинал["lines"](s.екран, c, closed, [_т(s.з, т) for т in точки], max(1, width * s.з))
        return оригинал["lines"](s, c, closed, точки, width)

    def aaline(s, c, a, b, *а):
        if isinstance(s, Платно):
            return оригинал["line"](s.екран, c, _т(s.з, a), _т(s.з, b), s.з)
        return оригинал["aaline"](s, c, a, b, *а)

    def aalines(s, c, closed, точки, *а):
        if isinstance(s, Платно):
            return оригинал["lines"](s.екран, c, closed, [_т(s.з, т) for т in точки], s.з)
        return оригинал["aalines"](s, c, closed, точки, *а)

    def polygon(s, c, точки, width=0):
        if isinstance(s, Платно):
            return оригинал["polygon"](s.екран, c, [_т(s.з, т) for т in точки], width * s.з if width else 0)
        return оригинал["polygon"](s, c, точки, width)

    def arc(s, c, r, a0, a1, width=1):
        if isinstance(s, Платно):
            return оригинал["arc"](s.екран, c, _r(s.з, r), a0, a1, max(1, width * s.з))
        return оригинал["arc"](s, c, r, a0, a1, width)

    for име, ф in (("rect", rect), ("ellipse", ellipse), ("circle", circle), ("line", line), ("lines", lines),
                   ("aaline", aaline), ("aalines", aalines), ("polygon", polygon), ("arc", arc)):
        setattr(d, име, ф)
    d._зуум = True


_обвий()
