"""Формирование XML-документа из вычисленных значений."""

from decimal import Decimal
from xml.etree import ElementTree


def add_value(parent, value):
    """Записать число, строку или вложенный словарь."""
    if isinstance(value, dict):
        dictionary = ElementTree.SubElement(parent, "dict")
        for name, item in value.items():
            entry = ElementTree.SubElement(dictionary, "entry", name=name)
            add_value(entry, item)
    elif isinstance(value, Decimal):
        ElementTree.SubElement(parent, "number").text = format(value, "f")
    else:
        ElementTree.SubElement(parent, "string").text = value


def to_xml(values):
    """Вернуть XML 1.0 с общим корнем и отступами для чтения."""
    root = ElementTree.Element("config")
    for value in values:
        add_value(root, value)
    ElementTree.indent(root, space="  ")
    xml = ElementTree.tostring(root, encoding="unicode", xml_declaration=True)
    return xml.replace("\r", "&#13;")
