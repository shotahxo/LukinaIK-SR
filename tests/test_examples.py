"""Проверки конфигураций из трёх предметных областей."""

import unittest
from pathlib import Path
from xml.etree import ElementTree

from configxml.translator import translate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ExampleTests(unittest.TestCase):
    """Проверить вычисленное значение в каждом примере."""

    def test_examples(self):
        """Каждый файл формирует XML со значениями своей предметной области."""
        cases = (
            ("web_server.cfg", "limits", "timeout_seconds", "number", "20.5"),
            ("greenhouse.cfg", "climate", "watering_below", "number", "57.5"),
            ("library.cfg", "catalog", "shelf", "string", "B"),
        )
        for name, group, entry, kind, expected in cases:
            with self.subTest(name=name):
                source = (EXAMPLES / name).read_text(encoding="utf-8")
                root = ElementTree.fromstring(translate(source))
                path = f"dict/entry[@name='{group}']/dict"
                self.assertEqual(
                    root.findtext(f"{path}/entry[@name='{entry}']/{kind}"),
                    expected,
                )


if __name__ == "__main__":
    unittest.main()
