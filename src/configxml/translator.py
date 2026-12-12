"""Преобразование текста конфигурации в XML."""

from .evaluator import evaluate
from .parser import parse
from .xml_output import to_xml


def translate(source):
    """Разобрать текст конфигурации и вернуть готовый XML-документ."""
    return to_xml(evaluate(parse(source)))
