"""Синтаксический разбор и вычисление констант на этапе трансляции."""

from typing import Any
from lark import Lark, Transformer, UnexpectedInput, v_args
from lark.exceptions import VisitError
from .grammar import GRAMMAR

class ConfigSyntaxError(Exception):
    """Исключение при синтаксической или семантической ошибке."""


@v_args(inline=True)
class ConfigTransformer(Transformer):
    """Преобразователь дерева разбора в структуры данных Python."""

    def __init__(self) -> None:
        """Инициализирует таблицу констант."""
        super().__init__()
        self.constants: dict[str, Any] = {}

    def start(self, *statements: Any) -> dict[str, Any]:
        """Собирает итоговый словарь конфигурации из верхнеуровневых блоков."""
        result: dict[str, Any] = {}
        for item in statements:
            if isinstance(item, dict):
                result.update(item)
        return result

    def const_decl(self, name_tok: Any, val: Any) -> None:
        """Регистрирует объявление константы."""
        self.constants[str(name_tok)] = val
        return None

    def const_eval(self, name_tok: Any) -> Any:
        """Подставляет значение ранее объявленной константы."""
        name = str(name_tok)
        if name not in self.constants:
            raise ConfigSyntaxError(f"Неизвестная константа: '{name}'")
        return self.constants[name]

    def dict_entry(self, name_tok: Any, val: Any) -> tuple[str, Any]:
        """Возвращает пару (ключ, значение) для элемента словаря."""
        return (str(name_tok), val)

    def dict_block(self, *entries: tuple[str, Any]) -> dict[str, Any]:
        """Формирует словарь из набора пар ключ-значение."""
        return dict(entries)

    def number(self, num_tok: Any) -> float:
        """Преобразует строковый литерал числа с плавающей точкой в float."""
        return float(str(num_tok))


def build_parser() -> Lark:
    """Создаёт экземпляр LALR-парсера Lark."""
    return Lark(GRAMMAR, parser="lalr", start="start")


def parse_config(text: str) -> dict[str, Any]:
    """Разбирает входной текст конфигурации и возвращает словарь."""
    parser = build_parser()
    try:
        tree = parser.parse(text)
    except UnexpectedInput as exc:
        raise ConfigSyntaxError(
            f"Синтаксическая ошибка (строка {exc.line}, столбец {exc.column}): "
            f"{exc.get_context(text).strip()}"
        ) from exc

    transformer = ConfigTransformer()
    try:
        return transformer.transform(tree)
    except VisitError as exc:
        if isinstance(exc.orig_exc, ConfigSyntaxError):
            raise exc.orig_exc from exc
        raise

