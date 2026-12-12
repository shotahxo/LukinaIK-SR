"""Диагностика с позицией во входном файле."""


class ConfigError(Exception):
    """Ошибка разбора или вычисления конфигурации."""

    def __init__(self, message, line, column):
        """Сохранить положение ошибки в исходном тексте."""
        super().__init__(f"строка {line}, столбец {column}: {message}")
