"""Модульные тесты для транслятора учебного конфигурационного языка."""

import os
import subprocess
import sys
import pytest
from config_parser.parser import ConfigSyntaxError, parse_config
from config_parser.serializer import to_toml


def test_numbers_parsing() -> None:
    """Проверяет разбор положительных, отрицательных и беззнаковых чисел."""
    src = """
    {
        unsignedVal - 12.34.
        positiveVal - +0.5.
        negativeVal - -99.001.
    }
    """
    result = parse_config(src)
    assert result == {
        "unsignedVal": 12.34,
        "positiveVal": 0.5,
        "negativeVal": -99.001,
    }


def test_multiline_comments() -> None:
    """Проверяет игнорирование многострочных комментариев."""
    src = """
    |#
    Это многострочный
    комментарий перед блоком
    #|
    {
        |# Комментарий внутри словаря #|
        timeout - 3.5.
    }
    """
    assert parse_config(src) == {"timeout": 3.5}


def test_nested_dictionaries() -> None:
    """Проверяет произвольную вложенность словарей."""
    src = """
    {
        server - {
            host - {
                latency - 1.25.
                jitter - 0.05.
            }.
            retries - 3.0.
        }.
    }
    """
    expected = {
        "server": {
            "host": {"latency": 1.25, "jitter": 0.05},
            "retries": 3.0,
        }
    }
    assert parse_config(src) == expected


def test_constants_declaration_and_eval() -> None:
    """Проверяет объявление и вычисление числовых и словарных констант."""
    src = """
    var baseRate = 1.5
    var netCfg = {
        mtu - 1500.0.
        loss - 0.01.
    }
    {
        rate - !(baseRate).
        network - !(netCfg).
    }
    """
    result = parse_config(src)
    assert result == {
        "rate": 1.5,
        "network": {"mtu": 1500.0, "loss": 0.01},
    }


def test_undefined_constant_error() -> None:
    """Проверяет генерацию ошибки при обращении к необъявленной константе."""
    src = """
    {
        param - !(missingConst).
    }
    """
    with pytest.raises(ConfigSyntaxError, match="Неизвестная константа"):
        parse_config(src)


def test_syntax_error_detection() -> None:
    """Проверяет обнаружение синтаксических ошибок (нет точки, целое число)."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("{ invalidInt - 42. }")

    with pytest.raises(ConfigSyntaxError):
        parse_config("{ missingDot - 4.2 }")


def test_toml_serialization() -> None:
    """Проверяет корректность формирования выходного TOML."""
    data = {"app": {"version": 1.2, "scale": -0.5}}
    toml_str = to_toml(data)
    assert "[app]" in toml_str
    assert "version = 1.2" in toml_str
    assert "scale = -0.5" in toml_str


def test_cli_stdin_stdout() -> None:
    """Проверяет работу CLI через стандартные потоки ввода и вывода."""
    src = "var pi = 3.14\n{ circle - { radius - !(pi). }. }\n"
    proc = subprocess.run(
        [sys.executable, "-m", "config_parser.cli"],
        input=src,
        text=True,
        capture_output=True,
        env={**os.environ, "PYTHONPATH": "src"},
        check=False,
    )
    assert proc.returncode == 0
    assert "[circle]" in proc.stdout
    assert "radius = 3.14" in proc.stdout
