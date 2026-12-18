"""ДО рефакторинга: один класс делает всё (антипаттерн «божественный объект»).

Проблемы:
- проверка прав и запись в журнал скопированы в каждый метод;
- новый тип устройства = правка if/elif в нескольких местах;
- эскалацию происшествий нельзя поменять без правки этого класса.
"""


class CityManager:
    def __init__(self):
        self.devices = {}
        self.log = []

    def add_device(self, user_role, kind, device_id):
        if user_role != "admin":
            self.log.append(("DENY", device_id))
            return "нет прав"
        if kind == "traffic_light":
            self.devices[device_id] = {"kind": kind, "color": "red", "on": True}
        elif kind == "air":
            self.devices[device_id] = {"kind": kind, "on": True}
        elif kind == "parking":
            self.devices[device_id] = {"kind": kind, "on": True}
        self.log.append(("OK", device_id))
        return "ok"

    def set_color(self, user_role, device_id, color):
        if user_role not in ("operator", "admin"):
            self.log.append(("DENY", device_id))
            return "нет прав"
        self.devices[device_id]["color"] = color
        self.log.append(("OK", device_id))
        return "ok"

    def turn_off(self, user_role, device_id):
        if user_role != "admin":
            self.log.append(("DENY", device_id))
            return "нет прав"
        self.devices[device_id]["on"] = False
        self.log.append(("OK", device_id))
        return "ok"

    def report_incident(self, level):
        if level <= 1:
            return "Оператор"
        elif level == 2:
            return "Служба 112"
        elif level == 3:
            return "Акимат"
        return "никто"
