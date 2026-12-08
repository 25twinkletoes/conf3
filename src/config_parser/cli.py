"""Интерфейс командной строки для транслятора конфигурации."""

import sys
from .parser import ConfigSyntaxError, parse_config
from .serializer import to_toml


def main() -> int:
    """Читает конфигурацию из stdin и выводит TOML в stdout."""
    source_text = sys.stdin.read()
    try:
        parsed_data = parse_config(source_text)
        output_toml = to_toml(parsed_data)
    except ConfigSyntaxError as exc:
        sys.stderr.write(f"Ошибка трансляции: {exc}\n")
        return 1

    sys.stdout.write(output_toml)
    return 0


if __name__ == "__main__":
    sys.exit(main())
