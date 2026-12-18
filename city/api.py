"""Обработка запросов сайта.

Один и тот же код используют:
- локальный сервер app.py;
- онлайн-версия на GitHub Pages (Python работает прямо в браузере через Pyodide).
"""
from .proxy import AccessDenied


def get_state(system, user_name):
    """Состояние города для страницы: (код ответа, данные)."""
    try:
        return 200, system.state(user_name)
    except ValueError as e:
        return 400, {"error": str(e)}


def handle_post(system, path, data):
    """Команда со страницы: (код ответа, данные)."""
    try:
        if path == "/api/command":
            msg = system.control(data["user"], data["device"], data["command"], data.get("value"))
            return 200, {"message": msg}
        if path == "/api/device":
            device = system.add_device(data["user"], data["kind"], data.get("location", ""))
            return 200, {"message": f"Установлено {device.device_id}"}
        if path == "/api/incident":
            incident = system.report_incident(data.get("text", ""), int(data.get("level", 1)))
            return 200, {"message": incident["route"][-1]}
        return 404, {"error": "not found"}
    except AccessDenied as e:
        return 403, {"error": "Доступ запрещён: " + str(e)}
    except (ValueError, KeyError) as e:
        return 400, {"error": str(e).strip("'")}
