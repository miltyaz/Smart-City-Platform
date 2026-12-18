"""Устройства города: светофор, датчик воздуха, датчик парковки.

Все устройства имеют общий метод execute(command, value) — через него
работают Proxy и Decorator (они подменяют устройство, сохраняя интерфейс).
"""
import random


class Device:
    """Базовое IoT-устройство."""
    type_name = "Устройство"

    def __init__(self, device_id: str, location: str):
        self.device_id = device_id
        self.location = location
        self.is_on = True

    def read(self) -> str:
        """Текущее показание датчика (переопределяется в наследниках)."""
        return "-"

    def execute(self, command: str, value=None) -> str:
        """Выполнить команду: read / on / off / set_color."""
        if command == "on":
            self.is_on = True
            return f"{self.device_id} включено"
        if command == "off":
            self.is_on = False
            return f"{self.device_id} выключено"
        if command == "read":
            if not self.is_on:
                raise ValueError(f"{self.device_id} выключено, данных нет")
            return f"{self.device_id}: {self.read()}"
        raise ValueError(f"Команда '{command}' не поддерживается устройством {self.device_id}")

    def info(self) -> dict:
        return {"id": self.device_id, "type": self.type_name, "location": self.location,
                "on": self.is_on, "value": self.read() if self.is_on else "выключено"}


class TrafficLight(Device):
    type_name = "Светофор"
    COLORS = ("red", "yellow", "green")

    def __init__(self, device_id, location):
        super().__init__(device_id, location)
        self.color = "red"

    def read(self):
        return {"red": "красный", "yellow": "жёлтый", "green": "зелёный"}[self.color]

    def execute(self, command, value=None):
        if command == "set_color":
            if not self.is_on:
                raise ValueError(f"{self.device_id} выключен")
            if value not in self.COLORS:
                raise ValueError(f"Неизвестный цвет: {value}")
            self.color = value
            return f"{self.device_id}: включён {self.read()} свет"
        return super().execute(command, value)


class AirSensor(Device):
    type_name = "Датчик воздуха"

    def read(self):
        return f"PM2.5 = {random.randint(8, 60)} мкг/м³"


class ParkingSensor(Device):
    type_name = "Датчик парковки"

    def read(self):
        return "занято" if random.random() < 0.6 else "свободно"
