"""Сериализация разобранных данных конфигурации в формат TOML."""

from typing import Any
import tomli_w


def to_toml(data: dict[str, Any]) -> str:
    """Преобразует словарь Python в строку формата TOML."""
    return tomli_w.dumps(data)
