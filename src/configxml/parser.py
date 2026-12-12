"""Синтаксический разбор конфигурации с помощью грамматики Lark."""

from pathlib import Path

from lark import Lark
from lark.exceptions import UnexpectedCharacters, UnexpectedInput

from .errors import ConfigError

GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark(GRAMMAR.read_text(encoding="utf-8"), parser="lalr",
              maybe_placeholders=False, propagate_positions=True)


def parse(source):
    """Разобрать текст конфигурации и вернуть дерево Lark."""
    try:
        return PARSER.parse(source)
    except UnexpectedInput as error:
        raise syntax_error(source, error) from error


def syntax_error(source, error):
    """Сформировать сообщение о неожиданном символе, токене или EOF."""
    if isinstance(error, UnexpectedCharacters):
        message = f"неожиданный символ {error.char!r}"
    elif error.token.type == "$END":
        line = source.count("\n") + 1
        column = len(source.rpartition("\n")[2]) + 1
        return ConfigError("неожиданный конец файла", line, column)
    else:
        message = f"неожиданный элемент {str(error.token)!r}"
    return ConfigError(message, error.line, error.column)
