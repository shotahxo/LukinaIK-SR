"""Тесты грамматики учебного конфигурационного языка."""

import unittest

from configxml.errors import ConfigError
from configxml.parser import parse


class ParserTests(unittest.TestCase):
    """Проверить разбор значений, комментариев и выражений."""

    def test_dictionary_and_comments(self):
        """Комментарии разрешены между токенами и сохраняются в строках."""
        tree = parse(
            "# Заголовок\n"
            "$[ key_1: 'строка # (comment )', (comment\nописание\n)\n"
            "Child: $[ count: 10., Empty: $[], ], ]"
        )
        tokens = [str(token) for token in tree.scan_values(
            lambda value: isinstance(value, str)
        )]
        self.assertEqual(tokens, [
            "key_1", "'строка # (comment )'", "Child", "count", "10.", "Empty"
        ])

    def test_declaration_and_prefix_forms(self):
        """Имена, целые операнды, вложенное вычитание и функция chr."""
        tree = parse("chr <- 65. ^{chr ^{+ chr ^{- 2 2.0}}}")
        rules = [node.data for node in tree.iter_subtrees()]
        expected = ("declaration", "character", "add", "subtract", "reference")
        for name in expected:
            with self.subTest(name=name):
                self.assertIn(name, rules)
        self.assertEqual(parse("^{chr }").children[0].data, "reference")

    def test_invalid_syntax(self):
        """Отвергнуть неверные имена, литералы, разделители и арность."""
        cases = (
            "$[_bad: 2.]", "$[a: 2]", "2", "2..5", "-2.0", ".1",
            "'строка", "$[a: 2. b: 3.]", "$[a: 2.,,]", "(comment\nтекст",
            "name <-", "^{+ a}", "^{+ 1 2 3}", "^{chr 65 66}",
            "^{/ 1 2}", "^{+ 1name}", "^{+ 1.2.3}",
        )
        for source in cases:
            with self.subTest(source=source), self.assertRaises(ConfigError):
                parse(source)

    def test_syntax_error_position(self):
        """Сообщение содержит строку и столбец проблемного места."""
        with self.assertRaisesRegex(ConfigError, "строка 2, столбец 6"):
            parse("$[\n  a: @\n]")
        with self.assertRaisesRegex(ConfigError, "строка 3, столбец 1"):
            parse("$[\n  a: 2.\n")


if __name__ == "__main__":
    unittest.main()
