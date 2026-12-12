"""Интерфейс командной строки транслятора."""

import argparse
import sys
from pathlib import Path

from .errors import ConfigError
from .translator import translate

EXIT_OK = 0
EXIT_CONFIG_ERROR = 1
EXIT_INPUT_ERROR = 2


def build_parser():
    """Описать обязательный путь к исходному файлу."""
    parser = argparse.ArgumentParser(
        prog="configxml",
        description="Перевод учебного конфигурационного языка в XML.",
    )
    parser.add_argument(
        "-i", "--input", required=True, type=Path, metavar="FILE",
        help="исходный файл конфигурации в UTF-8",
    )
    return parser


def run(argv=None, out=None, err=None):
    """Выполнить трансляцию и вернуть код завершения."""
    out = out if out is not None else sys.stdout
    err = err if err is not None else sys.stderr
    path = build_parser().parse_args(argv).input
    try:
        source = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        print(f"Ошибка чтения {path}: ожидается файл UTF-8.", file=err)
        return EXIT_INPUT_ERROR
    except OSError as problem:
        print(f"Ошибка чтения {path}: {problem.strerror}", file=err)
        return EXIT_INPUT_ERROR
    try:
        xml = translate(source)
    except ConfigError as problem:
        print(f"Ошибка в файле {path}: {problem}", file=err)
        return EXIT_CONFIG_ERROR
    except RecursionError:
        print(f"Ошибка в файле {path}: слишком глубокая вложенность.",
              file=err)
        return EXIT_CONFIG_ERROR
    print(xml, file=out)
    return EXIT_OK


def main():
    """Настроить кодировку stdout по декларации XML и выполнить CLI."""
    sys.stdout.reconfigure(encoding="utf-8")
    return run()
