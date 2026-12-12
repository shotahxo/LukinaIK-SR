"""Тесты вычисления констант и формирования XML."""

import unittest
from xml.etree import ElementTree

from configxml.errors import ConfigError
from configxml.translator import translate


class TranslatorTests(unittest.TestCase):
    """Проверить типы, вложенность и ошибки вычисления."""

    def test_values(self):
        """Сохраняются порядок полей, типы, пустые значения и спецсимволы."""
        root = ElementTree.fromstring(translate(
            "$[n: 5., s: 'строка <>& #', d: $[item: 3.25],"
            " empty: $[], nil: '', blank: '  ',]"
        ))
        dictionary = root.find("dict")
        self.assertEqual([entry.get("name") for entry in dictionary],
                         ["n", "s", "d", "empty", "nil", "blank"])
        self.assertEqual(dictionary.findtext("entry[@name='n']/number"), "5")
        self.assertEqual(dictionary.findtext("entry[@name='s']/string"),
                         "строка <>& #")
        self.assertEqual(dictionary.findtext("entry/dict/entry/number"),
                         "3.25")
        self.assertEqual(len(dictionary.find("entry[@name='empty']/dict")), 0)
        self.assertEqual(dictionary.findtext("entry[@name='nil']/string"), "")
        self.assertEqual(dictionary.findtext("entry[@name='blank']/string"),
                         "  ")

    def test_const_expressions(self):
        """Проверить порядок операций, вложенность и вычисленное chr."""
        root = ElementTree.fromstring(translate(
            "start <- 10.5\n"
            "step <- ^{- ^{+ start 2} 4.25}\n"
            "$[delta: ^{- 2 step}, letter: ^{chr ^{+ 60 5}}]\n"
            "^{step}"
        ))
        self.assertEqual(root.findtext("dict/entry/number"), "-6.25")
        self.assertEqual(root.findtext("dict/entry/string"), "A")
        self.assertEqual(root.findtext("number"), "8.25")

    def test_dictionary_and_string_constants(self):
        """Повторное обращение к словарю сохраняет каждую его копию в XML."""
        root = ElementTree.fromstring(translate(
            "label <- 'метка' item <- $[name: ^{label}] ^{item} ^{item}"
        ))
        self.assertEqual([node.text for node in root.findall(
            "dict/entry/string"
        )], ["метка", "метка"])

    def test_exact_arithmetic(self):
        """Большое число и мелкая дробь складываются без округления."""
        whole = "9" * 31
        fraction = "0" * 31 + "1"
        root = ElementTree.fromstring(translate(
            f"^{{+ {whole} 0.{fraction}}} ^{{- 0.3 0.2}}"
        ))
        self.assertEqual([node.text for node in root],
                         [f"{whole}.{fraction}", "0.1"])

    def test_character_round_trip(self):
        """XML сохраняет Unicode и управляющие символы, разрешённые в XML."""
        root = ElementTree.fromstring(translate(
            "^{chr 13} ^{chr 9} ^{chr 10} ^{chr 128578} ^{chr 38.0}"
        ))
        self.assertEqual([node.text for node in root],
                         ["\r", "\t", "\n", "🙂", "&"])

    def test_no_output_values(self):
        """Файл из объявлений и комментариев даёт пустой корневой элемент."""
        root = ElementTree.fromstring(translate("# Заголовок\na <- 1."))
        self.assertEqual(root.tag, "config")
        self.assertEqual(len(root), 0)

    def test_evaluation_errors(self):
        """Ошибки имён, типов и кодов Unicode имеют понятные сообщения."""
        cases = (
            ("a <- ^{b}\nb <- 1.", "константа 'b' не объявлена"),
            ("a <- 1. a <- 2.", "константа 'a' уже объявлена"),
            ("$[a: 1., a: 2.]", "поле 'a' уже задано"),
            ("^{+ 'строка' 1}", "ожидает два числа"),
            ("^{\u002D 1 $[]}", "ожидает два числа"),
            ("^{chr 'a'}", "ожидает целочисленный код"),
            ("^{chr 65.3}", "ожидает целочисленный код"),
            ("^{chr ^{- 0 1}}", "ожидает целочисленный код"),
            ("^{chr 1114112}", "ожидает целочисленный код"),
            ("^{chr 55296}", "символ U\\+D800 недопустим"),
            ("^{chr 0}", "символ U\\+0000 недопустим"),
            ("'\x01'", "символ U\\+0001 недопустим"),
        )
        for source, message in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, message):
                    translate(source)

    def test_position_of_unknown_constant(self):
        """Диагностика указывает на имя отсутствующей константы."""
        with self.assertRaisesRegex(ConfigError, "строка 2, столбец 14"):
            translate("$[\n  value: ^{+ missing 1}\n]")


if __name__ == "__main__":
    unittest.main()
