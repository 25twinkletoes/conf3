"""Транслятор учебного конфигурационного языка (вариант 19) в TOML."""

from .parser import ConfigSyntaxError, parse_config
from .serializer import to_toml

__all__ = ["ConfigSyntaxError", "parse_config", "to_toml"]
