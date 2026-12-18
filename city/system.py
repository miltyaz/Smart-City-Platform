"""CitySystem — связывает всё вместе. Здесь видно, как паттерны работают совместно."""
from datetime import datetime
from .factory import CREATORS
from .proxy import User, DeviceProxy, AccessDenied, ROLE_NAMES
from .decorators import Journal, LoggingDecorator
from .incidents import build_chain

LEVELS = {1: "Низкий", 2: "Высокий", 3: "Критический"}


class CitySystem:
    def __init__(self):
        self.devices = {}
        self.journal = Journal()
        self.incidents = []
        self.chain = build_chain()
        self.users = {
            "aliya": User("aliya", "viewer"),
            "arman": User("arman", "operator"),
            "admin": User("admin", "admin"),
        }
        for kind, place in [("traffic_light", "пр. Абая / ул. Желтоксан"),
                            ("traffic_light", "пр. Аль-Фараби / ул. Розыбакиева"),
                            ("air", "Парк Горького"), ("air", "ул. Толе би, 100"),
                            ("parking", "ТРЦ Mega, место 12"), ("parking", "ул. Панфилова, 45")]:
            self._add(kind, place)

    def _add(self, kind, location):
        if kind not in CREATORS:
            raise ValueError(f"Неизвестный тип устройства: {kind}")
        device = CREATORS[kind].new_device(location, self.devices)      # Factory Method
        self.devices[device.device_id] = device
        return device

    def user(self, name) -> User:
        if name not in self.users:
            raise ValueError(f"Нет пользователя {name}")
        return self.users[name]

    def control(self, user_name, device_id, command, value=None) -> str:
        """Команда устройству: Decorator(журнал) -> Proxy(права) -> устройство."""
        user = self.user(user_name)
        if device_id not in self.devices:
            raise ValueError(f"Нет устройства {device_id}")
        device = self.devices[device_id]
        protected = DeviceProxy(device, user)                                    # Proxy
        logged = LoggingDecorator(protected, self.journal, user.name, device_id)  # Decorator
        return logged.execute(command, value)

    def add_device(self, user_name, kind, location):
        user = self.user(user_name)
        if user.role != "admin":
            self.journal.add(user.name, "-", "add_device", "ОТКАЗ", "Добавлять устройства может только администратор")
            raise AccessDenied("Добавлять устройства может только администратор")
        device = self._add(kind, location)
        self.journal.add(user.name, device.device_id, "add_device", "OK", f"Установлено: {device.type_name}, {location}")
        return device

    def report_incident(self, text, level):
        if not text.strip():
            raise ValueError("Опишите происшествие")
        if level not in LEVELS:
            raise ValueError("Уровень должен быть 1, 2 или 3")
        route = self.chain.handle(text, level, [])                                # Chain
        incident = {"time": datetime.now().strftime("%H:%M:%S"), "text": text.strip(),
                    "level": LEVELS[level], "route": route}
        self.incidents.insert(0, incident)
        return incident

    def state(self, user_name):
        user = self.user(user_name)
        return {"user": {"name": user.name, "role": ROLE_NAMES[user.role]},
                "users": [{"name": u.name, "role": ROLE_NAMES[u.role]} for u in self.users.values()],
                "devices": [d.info() for d in self.devices.values()],
                "journal": self.journal.records[:30],
                "incidents": self.incidents[:20]}
