import unittest

from city.devices import TrafficLight, AirSensor
from city.factory import CREATORS
from city.proxy import User, DeviceProxy, AccessDenied
from city.decorators import Journal, LoggingDecorator
from city.incidents import build_chain
from city.system import CitySystem
from city.api import get_state, handle_post


class FactoryMethodTest(unittest.TestCase):
    def test_creates_right_class_and_id(self):
        d = CREATORS["traffic_light"].new_device("ул. Абая", taken={"TL-01"})
        self.assertIsInstance(d, TrafficLight)
        self.assertEqual(d.device_id, "TL-02")
        self.assertIsInstance(CREATORS["air"].new_device("парк"), AirSensor)

    def test_empty_address_rejected(self):
        with self.assertRaises(ValueError):
            CREATORS["parking"].new_device("  ")


class ProxyTest(unittest.TestCase):
    def setUp(self):
        self.light = TrafficLight("TL-01", "x")

    def test_viewer_can_only_read(self):
        proxy = DeviceProxy(self.light, User("a", "viewer"))
        self.assertIn("красный", proxy.execute("read"))
        with self.assertRaises(AccessDenied):
            proxy.execute("set_color", "green")
        self.assertEqual(self.light.color, "red")  # до устройства команда не дошла

    def test_operator_changes_color_but_cannot_turn_off(self):
        proxy = DeviceProxy(self.light, User("b", "operator"))
        proxy.execute("set_color", "green")
        self.assertEqual(self.light.color, "green")
        with self.assertRaises(AccessDenied):
            proxy.execute("off")

    def test_admin_can_turn_off(self):
        DeviceProxy(self.light, User("c", "admin")).execute("off")
        self.assertFalse(self.light.is_on)


class DecoratorTest(unittest.TestCase):
    def test_logs_success_and_denial(self):
        journal = Journal()
        light = TrafficLight("TL-01", "x")
        logged = LoggingDecorator(DeviceProxy(light, User("a", "viewer")), journal, "a", "TL-01")
        logged.execute("read")
        with self.assertRaises(AccessDenied):
            logged.execute("off")
        self.assertEqual([r["status"] for r in journal.records], ["ОТКАЗ", "OK"])


class ChainTest(unittest.TestCase):
    def test_levels_go_to_right_handler(self):
        chain = build_chain()
        self.assertEqual(chain.handle("фонарь", 1, [])[-1], "Оператор: принял")
        self.assertEqual(chain.handle("ДТП", 2, [])[-1], "Служба 112: принял")
        self.assertEqual(chain.handle("ЧС", 3, []),
                         ["Оператор: передал дальше", "Служба 112: передал дальше", "Акимат: принял"])


class SystemTest(unittest.TestCase):
    def test_full_scenario(self):
        city = CitySystem()
        self.assertEqual(len(city.devices), 6)
        with self.assertRaises(AccessDenied):
            city.add_device("arman", "air", "ул. Сатпаева")
        d = city.add_device("admin", "air", "ул. Сатпаева")
        self.assertEqual(d.device_id, "AIR-03")
        city.control("arman", "TL-01", "set_color", "green")
        self.assertEqual(city.devices["TL-01"].color, "green")
        self.assertEqual(city.report_incident("ДТП", 2)["route"][-1], "Служба 112: принял")


class ApiTest(unittest.TestCase):
    def test_response_codes(self):
        city = CitySystem()
        self.assertEqual(get_state(city, "aliya")[0], 200)
        self.assertEqual(get_state(city, "nobody")[0], 400)
        ok = handle_post(city, "/api/command", {"user": "arman", "device": "TL-01", "command": "set_color", "value": "green"})
        denied = handle_post(city, "/api/command", {"user": "aliya", "device": "TL-01", "command": "off"})
        self.assertEqual(ok[0], 200)
        self.assertEqual(denied[0], 403)
        self.assertTrue(denied[1]["error"].startswith("Доступ запрещён"))
        self.assertEqual(handle_post(city, "/api/incident", {"text": "", "level": 1})[0], 400)
        self.assertEqual(handle_post(city, "/api/unknown", {})[0], 404)


if __name__ == "__main__":
    unittest.main()
