"""Вычисление значений на этапе трансляции."""

import re
from decimal import Decimal, localcontext

from lark import v_args, visitors
from lark.exceptions import VisitError

from .errors import ConfigError

MIN_CODE_POINT = 0
MAX_CODE_POINT = 0x10FFFF
XML_INVALID = re.compile(
    r"[^\x09\x0A\x0D\x20-\uD7FF\uE000-\uFFFD\U00010000-\U0010FFFF]"
)


def check_xml_text(value, token):
    """Проверить, что символы можно представить в XML 1.0."""
    invalid = XML_INVALID.search(value)
    if invalid:
        code = ord(invalid.group())
        raise ConfigError(f"символ U+{code:04X} недопустим в XML",
                          token.line, token.column)
    return value


def calculate(left, right, operation, position):
    """Выполнить сложение или вычитание без округления."""
    if not isinstance(left, Decimal) or not isinstance(right, Decimal):
        raise ConfigError(f"операция {operation!r} ожидает два числа",
                          position.line, position.column)
    exponent = min(left.as_tuple().exponent, right.as_tuple().exponent)
    highest_digit = max(left.adjusted(), right.adjusted())
    with localcontext() as context:
        context.prec = highest_digit - exponent + 2
        return left + right if operation == "+" else left - right


@v_args(inline=True)
class Evaluator(visitors.Transformer_NonRecursive):
    """Обойти дерево Lark и вычислить значения в порядке записи."""

    def __init__(self):
        """Создать таблицу констант текущего файла."""
        super().__init__()
        self.constants = {}

    def start(self, *statements):
        """Вернуть значения верхнего уровня без объявлений."""
        return [value for value in statements if value is not None]

    def declaration(self, name, value):
        """Запомнить значение константы."""
        if name in self.constants:
            raise ConfigError(f"константа {str(name)!r} уже объявлена",
                              name.line, name.column)
        self.constants[name] = value

    def reference(self, name):
        """Найти ранее объявленную константу."""
        if name not in self.constants:
            raise ConfigError(f"константа {str(name)!r} не объявлена",
                              name.line, name.column)
        return self.constants[name]

    def number(self, token):
        """Прочитать десятичное число или целый операнд."""
        return Decimal(token)

    def text(self, token):
        """Снять кавычки и проверить содержимое строки."""
        return check_xml_text(token[1:-1], token)

    def entry(self, name, value):
        """Вернуть имя и значение поля."""
        return name, value

    def dictionary(self, *entries):
        """Собрать словарь, проверяя уникальность имён полей."""
        result = {}
        for name, value in entries:
            if name in result:
                raise ConfigError(f"поле {str(name)!r} уже задано в словаре",
                                  name.line, name.column)
            result[str(name)] = value
        return result

    @v_args(meta=True, inline=True)
    def add(self, position, left, right):
        """Сложить два операнда."""
        return calculate(left, right, "+", position)

    @v_args(meta=True, inline=True)
    def subtract(self, position, left, right):
        """Вычесть правый операнд из левого."""
        return calculate(left, right, "-", position)

    def character(self, token, value):
        """Преобразовать целочисленный код Unicode в строку."""
        if (not isinstance(value, Decimal)
                or not MIN_CODE_POINT <= value <= MAX_CODE_POINT
                or value != value.to_integral_value()):
            raise ConfigError("chr ожидает целочисленный код Unicode",
                              token.line, token.column)
        return check_xml_text(chr(int(value)), token)


def evaluate(tree):
    """Вычислить значения документа и пробросить ошибки с их позицией."""
    try:
        return Evaluator().transform(tree)
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from error
        raise
