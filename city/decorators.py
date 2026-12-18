"""ПАТТЕРН DECORATOR (структурный).

Оборачивает объект с методом execute() и добавляет новое поведение —
запись каждой команды в журнал, — не меняя класс устройства.
Журнал фиксирует и успешные команды, и отказы (это важно для безопасности:
видно, кто пытался сделать то, что ему запрещено).
"""
from datetime import datetime


class Journal:
    def __init__(self):
        self.records = []

    def add(self, user, device_id, command, status, message):
        self.records.insert(0, {"time": datetime.now().strftime("%H:%M:%S"), "user": user,
                                "device": device_id, "command": command,
                                "status": status, "message": message})


class LoggingDecorator:
    def __init__(self, wrapped, journal: Journal, user_name: str, device_id: str):
        self._wrapped = wrapped
        self._journal = journal
        self._user = user_name
        self._device_id = device_id

    def execute(self, command, value=None):
        try:
            result = self._wrapped.execute(command, value)
        except Exception as error:
            self._journal.add(self._user, self._device_id, command, "ОТКАЗ", str(error))
            raise
        self._journal.add(self._user, self._device_id, command, "OK", result)
        return result
