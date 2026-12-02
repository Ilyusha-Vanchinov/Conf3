"""Тесты ассемблера (этапы 1—2)."""

from pathlib import Path

import pytest

from src.assembler import assemble, parse_file, parse_line
from src.isa import Instruction, Opcode


SPEC_PATH = (
    Path(__file__).resolve().parent.parent
    / "examples"
    / "spec_tests.asm"
)

# Константы для тестов вместо магических чисел
LOAD_CONST_VAL = 463
LOAD_MEM_VAL = 1002
STORE_MEM_VAL = 122
SUB_MEM_VAL = 993

LOAD_CONST_BYTES = b"\xE9\x73\x00\x00"
LOAD_MEM_BYTES = b"\x99\xFA\x00\x00"
STORE_MEM_BYTES = b"\xB1\x1E\x00\x00"
SUB_MEM_BYTES = b"\x5E\xF8\x00\x00"

OUT_OF_RANGE_VAL = 8192  # Значение, выходящее за 13 бит
HEX_OPERAND_VAL = 1002


def test_parse_spec_program() -> None:
    """Разбор тестовой программы из спецификации."""
    program = parse_file(SPEC_PATH)
    assert program == [
        Instruction(Opcode.LOAD_CONST, LOAD_CONST_VAL),
        Instruction(Opcode.LOAD_MEM, LOAD_MEM_VAL),
        Instruction(Opcode.STORE_MEM, STORE_MEM_VAL),
        Instruction(Opcode.SUB_MEM, SUB_MEM_VAL),
    ]


def test_a_b_fields() -> None:
    """Свойства a_field и b_field."""
    instr = Instruction(Opcode.LOAD_CONST, LOAD_CONST_VAL)

    # Используем Opcode.LOAD_CONST вместо 41
    assert instr.a_field == Opcode.LOAD_CONST
    assert instr.b_field == LOAD_CONST_VAL


def test_operand_out_of_range() -> None:
    """Контроль диапазона операнда при парсинге."""
    with pytest.raises(ValueError):
        parse_line(f"load_const {OUT_OF_RANGE_VAL}", 1)


def test_comment_and_blank() -> None:
    """Комментарии и пустые строки игнорируются."""
    assert parse_line("; comment", 1) is None
    assert parse_line("   ", 2) is None


def test_unknown_mnemonic() -> None:
    """Неизвестная мнемоника вызывает ошибку."""
    with pytest.raises(ValueError):
        parse_line("nop 0", 1)


def test_hex_operand() -> None:
    """Поддержка шестнадцатеричной записи операнда."""
    instr = parse_line("load_mem 0x3EA", 1)
    assert instr == Instruction(Opcode.LOAD_MEM, HEX_OPERAND_VAL)


@pytest.mark.parametrize(
    ("opcode", "operand", "expected"),
    [
        (Opcode.LOAD_CONST, LOAD_CONST_VAL, LOAD_CONST_BYTES),
        (Opcode.LOAD_MEM, LOAD_MEM_VAL, LOAD_MEM_BYTES),
        (Opcode.STORE_MEM, STORE_MEM_VAL, STORE_MEM_BYTES),
        (Opcode.SUB_MEM, SUB_MEM_VAL, SUB_MEM_BYTES),
    ],
)
def test_encode(
    opcode: Opcode, operand: int, expected: bytes
) -> None:
    """Кодирование совпадает с тестами из спецификации."""
    assert Instruction(opcode, operand).encode() == expected


def test_decode_roundtrip() -> None:
    """decode(encode(x)) == x."""
    for opcode, operand in [
        (Opcode.LOAD_CONST, LOAD_CONST_VAL),
        (Opcode.LOAD_MEM, LOAD_MEM_VAL),
        (Opcode.STORE_MEM, STORE_MEM_VAL),
        (Opcode.SUB_MEM, SUB_MEM_VAL),
    ]:
        instr = Instruction(opcode, operand)
        assert Instruction.decode(instr.encode()) == instr


def test_assemble_spec_program() -> None:
    """Сборка spec_tests.asm воспроизводит все тестовые байты."""
    program = parse_file(SPEC_PATH)
    expected = (
        LOAD_CONST_BYTES
        + LOAD_MEM_BYTES
        + STORE_MEM_BYTES
        + SUB_MEM_BYTES
    )
    assert assemble(program) == expected