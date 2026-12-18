"""ПАТТЕРН PROXY (структурный) — защитный заместитель.

Пользователь работает не с устройством напрямую, а с заместителем,
у которого тот же метод execute(). Заместитель сначала проверяет права
по роли (RBAC) и только потом передаёт команду настоящему устройству.
"""

PERMISSIONS = {
    "viewer":   {"read"},
    "operator": {"read", "set_color"},
    "admin":    {"read", "set_color", "on", "off"},
}

ROLE_NAMES = {"viewer": "Наблюдатель", "operator": "Оператор", "admin": "Администратор"}


class AccessDenied(Exception):
    pass


class User:
    def __init__(self, name: str, role: str):
        if role not in PERMISSIONS:
            raise ValueError(f"Неизвестная роль: {role}")
        self.name = name
        self.role = role

    def can(self, command: str) -> bool:
        return command in PERMISSIONS[self.role]


class DeviceProxy:
    def __init__(self, device, user: User):
        self._device = device
        self._user = user

    def execute(self, command, value=None):
        if not self._user.can(command):
            raise AccessDenied(
                f"{ROLE_NAMES[self._user.role]} '{self._user.name}' не может выполнять '{command}'")
        return self._device.execute(command, value)
