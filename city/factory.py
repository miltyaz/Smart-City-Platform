"""ПАТТЕРН FACTORY METHOD (порождающий).

Создатель (DeviceCreator) содержит общий алгоритм регистрации устройства,
а КАКОЙ объект создать, решает наследник в фабричном методе create_device().
Чтобы добавить новый тип устройства, достаточно нового создателя —
существующий код не меняется (принцип открытости/закрытости).
"""
from abc import ABC, abstractmethod
from .devices import Device, TrafficLight, AirSensor, ParkingSensor


class DeviceCreator(ABC):
    prefix = "DEV"

    @abstractmethod
    def create_device(self, device_id: str, location: str) -> Device:
        """Фабричный метод."""

    def new_device(self, location: str, taken=()) -> Device:
        """Общий алгоритм: выдать свободный номер, создать устройство, проверить его."""
        if not location.strip():
            raise ValueError("Укажите адрес устройства")
        n = 1
        while f"{self.prefix}-{n:02d}" in taken:
            n += 1
        device = self.create_device(f"{self.prefix}-{n:02d}", location.strip())
        device.execute("read")  # самопроверка после установки
        return device


class TrafficLightCreator(DeviceCreator):
    prefix = "TL"

    def create_device(self, device_id, location):
        return TrafficLight(device_id, location)


class AirSensorCreator(DeviceCreator):
    prefix = "AIR"

    def create_device(self, device_id, location):
        return AirSensor(device_id, location)


class ParkingSensorCreator(DeviceCreator):
    prefix = "PK"

    def create_device(self, device_id, location):
        return ParkingSensor(device_id, location)


CREATORS = {
    "traffic_light": TrafficLightCreator(),
    "air": AirSensorCreator(),
    "parking": ParkingSensorCreator(),
}
