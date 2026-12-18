"""ПАТТЕРН CHAIN OF RESPONSIBILITY (поведенческий).

Происшествие передаётся по цепочке: Оператор -> Служба 112 -> Акимат.
Каждое звено решает само: обработать инцидент или передать дальше.
Отправителю не нужно знать, кто именно его обработает.
"""


class Handler:
    name = "Обработчик"
    max_level = 0

    def __init__(self):
        self._next = None

    def set_next(self, handler):
        self._next = handler
        return handler          # позволяет строить цепочку в одну строку

    def handle(self, text: str, level: int, route: list) -> list:
        if level <= self.max_level:
            route.append(f"{self.name}: принял")
            return route
        route.append(f"{self.name}: передал дальше")
        if self._next is None:
            route.append("Никто не смог обработать")
            return route
        return self._next.handle(text, level, route)


class OperatorHandler(Handler):
    name = "Оператор"
    max_level = 1          # мелкие проблемы: сломанный фонарь, мусор


class EmergencyHandler(Handler):
    name = "Служба 112"
    max_level = 2          # ДТП, пожар


class AkimatHandler(Handler):
    name = "Акимат"
    max_level = 3          # ЧС городского масштаба


def build_chain() -> Handler:
    first = OperatorHandler()
    first.set_next(EmergencyHandler()).set_next(AkimatHandler())
    return first
