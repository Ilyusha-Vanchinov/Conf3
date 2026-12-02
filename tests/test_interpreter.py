"""Тесты интерпретатора (этап 3)."""

import json
from pathlib import Path

import pytest

from src.assembler import assemble, parse_file
from src.interpreter import VirtualMachine, dump_memory
from src.isa import Instruction, Opcode

EXAMPLES = (
    Path(__file__).resolve().parent.parent / "examples"
)


def test_copy_array() -> None:
    """Копирование массива 100..105 -> 200..205."""
    program = assemble(parse_file(EXAMPLES / "copy_array.asm"))
    vm = VirtualMachine()
    vm.load_program(program)
    vm.run()
    expected = [10, 20, 30, 40, 50, 60]
    src = [vm.memory[a] for a in range(100, 106)]
    dst = [vm.memory[a] for a in range(200, 206)]
    assert src == expected
    assert dst == expected


def test_dump_range() -> None:
    """Дамп содержит только указанный диапазон."""
    vm = VirtualMachine()
    vm.memory[100] = 42
    vm.memory[101] = 43
    vm.memory[102] = 44
    dump = dump_memory(vm, 100, 103)
    assert dump["start"] == 100
    assert dump["end"] == 103
    assert dump["memory"] == {"100": 42, "101": 43, "102": 44}


def test_dump_invalid_range() -> None:
    """Некорректный диапазон вызывает ошибку."""
    vm = VirtualMachine()
    with pytest.raises(ValueError):
        dump_memory(vm, 10, 5)


def test_load_program_misaligned() -> None:
    """Размер программы должен быть кратен 4."""
    vm = VirtualMachine()
    with pytest.raises(ValueError):
        vm.load_program(b"\x00\x01\x02")


def test_load_program_too_large() -> None:
    """Программа не помещается в память."""
    vm = VirtualMachine(memory_size=4)
    with pytest.raises(ValueError):
        vm.load_program(b"\x00" * 32)


def test_load_const_and_store() -> None:
    """load_const + store_mem пишут в память."""
    program = assemble(
        parse_file(EXAMPLES / "copy_array.asm")
    )
    vm = VirtualMachine()
    vm.load_program(program)
    vm.run()
    assert vm.memory[200] == 10


def test_json_serialization(tmp_path: Path) -> None:
    """Дамп сериализуется в JSON и обратно без потерь."""
    vm = VirtualMachine()
    vm.memory[10] = 7
    dump = dump_memory(vm, 10, 11)
    out = tmp_path / "dump.json"
    out.write_text(
        json.dumps(dump, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    loaded = json.loads(out.read_text(encoding="utf-8"))
    assert loaded["memory"] == {"10": 7}
    assert loaded["start"] == 10
    assert loaded["end"] == 11

def test_sub_mem_basic() -> None:
    """sub_mem: результаты сохраняются в память."""
    program = assemble(parse_file(EXAMPLES / "sub_test.asm"))
    vm = VirtualMachine()
    vm.load_program(program)
    vm.run()
    assert vm.memory[600] == 70
    assert vm.memory[601] == 220
    assert vm.memory[602] == 0
    assert vm.memory[603] == 970
    assert vm.stack == []


def test_sub_mem_direct() -> None:
    """sub_mem: a - memory[B]."""
    vm = VirtualMachine()
    vm.memory[500] = 30
    vm.stack.append(100)
    vm.execute(Instruction(Opcode.SUB_MEM, 500))
    assert vm.stack == [70]


def test_sub_mem_zero() -> None:
    """sub_mem: 0 при равных операндах."""
    vm = VirtualMachine()
    vm.memory[500] = 42
    vm.stack.append(42)
    vm.execute(Instruction(Opcode.SUB_MEM, 500))
    assert vm.stack == [0]


def test_sub_mem_negative() -> None:
    """sub_mem: отрицательный результат допустим."""
    vm = VirtualMachine()
    vm.memory[500] = 30
    vm.stack.append(5)
    vm.execute(Instruction(Opcode.SUB_MEM, 500))
    assert vm.stack == [-25]


def test_sub_mem_preserves_other_memory() -> None:
    """sub_mem не пишет в память, только на стек."""
    vm = VirtualMachine()
    vm.memory[500] = 30
    vm.memory[999] = 123
    vm.stack.append(100)
    vm.execute(Instruction(Opcode.SUB_MEM, 500))
    assert vm.memory[500] == 30
    assert vm.memory[999] == 123
    assert vm.stack == [70]

TASK_CASES = [
    (
        "task_vector.asm",
        [500, 400, 300, 200, 100, 50],
        [337, 237, 137, 37, -63, -113],
    ),
    (
        "task_example1.asm",
        [1000, 900, 800, 700, 600, 500],
        [837, 737, 637, 537, 437, 337],
    ),
    (
        "task_example2.asm",
        [1, 0, 1, 0, 1, 0],
        [-162, -163, -162, -163, -162, -163],
    ),
    (
        "task_example3.asm",
        [10, 20, 30, 40, 50, 60],
        [-15, -5, 5, 15, 25, 35],
    ),
]


@pytest.mark.parametrize(
    ("filename", "source", "expected"),
    TASK_CASES,
)
def test_task_examples(
    filename: str, source: list[int], expected: list[int]
) -> None:
    """Тестовая задача: поэлементное вычитание на трёх примерах."""
    program = assemble(parse_file(EXAMPLES / filename))
    vm = VirtualMachine()
    vm.load_program(program)
    vm.run()
    assert [vm.memory[a] for a in range(100, 106)] == source
    assert [vm.memory[a] for a in range(300, 306)] == expected


def test_task_vector_length() -> None:
    """Основной пример: вектор длины 6 и вычитаемое 163."""
    program = assemble(parse_file(EXAMPLES / "task_vector.asm"))
    vm = VirtualMachine()
    vm.load_program(program)
    vm.run()
    assert vm.memory[200] == 163
    assert len([vm.memory[a] for a in range(300, 306)]) == 6