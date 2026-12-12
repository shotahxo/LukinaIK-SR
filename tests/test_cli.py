"""Проверки запуска транслятора из командной строки."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from configxml.cli import EXIT_CONFIG_ERROR, EXIT_INPUT_ERROR, EXIT_OK

RUN = Path(__file__).resolve().parents[1] / "run.sh"


class CliTests(unittest.TestCase):
    """Вызвать run.sh и проверить оба потока вывода."""

    def prepare_input(self):
        """Подготовить рабочий каталог с относительным путём к входу."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.source = self.directory / "пример с пробелами.cfg"

    def call_cli(self, *args, encoding="utf-8"):
        """Запустить CLI вне каталога проекта с заданными аргументами."""
        env = dict(os.environ, PYTHON=sys.executable, PYTHONPATH="",
                   PYTHONIOENCODING=encoding)
        return subprocess.run(
            [str(RUN), *args], cwd=self.directory, env=env,
            capture_output=True, check=False,
        )

    def test_relative_input_and_stdout(self):
        """Прочитать UTF-8 BOM и вывести только XML в кодировке UTF-8."""
        self.prepare_input()
        self.source.write_text("'Привет <&>'", encoding="utf-8-sig")
        result = self.call_cli("--input", self.source.name,
                               encoding="ascii")
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        self.assertEqual(result.stderr, b"")
        root = ElementTree.fromstring(result.stdout)
        self.assertEqual(root.findtext("string"), "Привет <&>")

    def test_config_error(self):
        """Синтаксическая и семантическая ошибки оставляют stdout пустым."""
        self.prepare_input()
        for source in ("$[value: @]", "^{unknown}"):
            with self.subTest(source=source):
                self.source.write_text(source, encoding="utf-8")
                result = self.call_cli("-i", self.source.name)
                self.assertEqual(result.returncode, EXIT_CONFIG_ERROR)
                self.assertEqual(result.stdout, b"")
                diagnostic = result.stderr.decode("utf-8")
                self.assertIn("строка 1, столбец", diagnostic)
                self.assertNotIn("Traceback", diagnostic)

    def test_input_errors(self):
        """Обработать отсутствующий файл и неправильную кодировку."""
        self.prepare_input()
        missing = self.call_cli("-i", self.source.name)
        self.source.write_bytes(b"\xff")
        invalid = self.call_cli("-i", self.source.name)
        for result in (missing, invalid):
            self.assertEqual(result.returncode, EXIT_INPUT_ERROR)
            self.assertEqual(result.stdout, b"")
            self.assertIn("Ошибка чтения",
                          result.stderr.decode("utf-8"))

    def test_input_is_required(self):
        """Без ключа -i программа возвращает код ошибки запуска."""
        self.prepare_input()
        result = self.call_cli()
        self.assertEqual(result.returncode, EXIT_INPUT_ERROR)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"--input", result.stderr)


if __name__ == "__main__":
    unittest.main()
