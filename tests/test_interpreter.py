"""Тесты интерпретатора (этапы 3—5)."""

import json
from pathlib import Path

import pytest

from src.assembler import assemble, parse_file
from src.interpreter import VirtualMachine, dump_memory
from src.isa import Instruction, Opcode


EXAMPLES = Path(__file__).resolve().parent.parent / "examples"

# Константы для тестов
SRC_START = 100
SRC_END = 106
DST_START = 200
DST_END = 206

EXPECTED_ARRAY = [10, 20, 30, 40, 50, 60]

DUMP_START = 100
DUMP_END = 103
DUMP_VAL1 = 42
DUMP_VAL2 = 43
DUMP_VAL3 = 44


def test_copy_array() -> None:
    """Копирование массива 100..105 -> 200..205."""
    program = assemble(parse_file(EXAMPLES / "copy_array.asm"))
    vm = VirtualMachine()
    vm.load_program(program)
    vm.run()

    src = [vm.memory[a] for a in range(SRC_START, SRC_END)]
    dst = [vm.memory[a] for a in range(DST_START, DST_END)]

    assert src == EXPECTED_ARRAY
    assert dst == EXPECTED_ARRAY


def test_dump_range() -> None:
    """Дамп содержит только указанный диапазон."""
    vm = VirtualMachine()
    vm.memory[DUMP_START] = DUMP_VAL1
    vm.memory[DUMP_START + 1] = DUMP_VAL2
    vm.memory[DUMP_START + 2] = DUMP_VAL3

    dump = dump_memory(vm, DUMP_START, DUMP_END)

    assert dump["start"] == DUMP_START
    assert dump["end"] == DUMP_END

    expected_memory = {
        str(DUMP_START): DUMP_VAL1,
        str(DUMP_START + 1): DUMP_VAL2,
        str(DUMP_START + 2): DUMP_VAL3,
    }
    assert dump["memory"] == expected_memory


def test_dump_invalid_range() -> None:
    """Некорректный диапазон вызывает ошибку."""
    vm = VirtualMachine()
    invalid_start = 10
    invalid_end = 5
    with pytest.raises(ValueError):
        dump_memory(vm, invalid_start, invalid_end)


def test_load_program_misaligned() -> None:
    """Размер программы должен быть кратен 4."""
    vm = VirtualMachine()
    misaligned_program = b"\x00\x01\x02"
    with pytest.raises(ValueError):
        vm.load_program(misaligned_program)


def test_load_program_too_large() -> None:
    """Программа не помещается в память."""
    small_memory = 4
    large_program = b"\x00" * 32
    vm = VirtualMachine(memory_size=small_memory)
    with pytest.raises(ValueError):
        vm.load_program(large_program)


def test_load_const_and_store() -> None:
    """load_const + store_mem пишут в память."""
    program = assemble(parse_file(EXAMPLES / "copy_array.asm"))
    vm = VirtualMachine()
    vm.load_program(program)
    vm.run()

    # Проверяем первый элемент скопированного массива
    first_elem_addr = 200
    expected_first_elem = 10
    assert vm.memory[first_elem_addr] == expected_first_elem


def test_json_serialization(tmp_path: Path) -> None:
    """Дамп сериализуется в JSON и обратно без потерь."""
    vm = VirtualMachine()
    test_addr = 10
    test_val = 7
    vm.memory[test_addr] = test_val

    dump = dump_memory(vm, test_addr, test_addr + 1)
    out_file = tmp_path / "dump.json"

    out_file.write_text(
        json.dumps(dump, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    loaded = json.loads(out_file.read_text(encoding="utf-8"))

    assert loaded["memory"] == {str(test_addr): test_val}
    assert loaded["start"] == test_addr
    assert loaded["end"] == test_addr + 1


def test_sub_mem_basic() -> None:
    """sub_mem: результаты сохраняются в память."""
    program = assemble(parse_file(EXAMPLES / "sub_test.asm"))
    vm = VirtualMachine()
    vm.load_program(program)
    vm.run()

    addr_600 = 600
    addr_601 = 601
    addr_602 = 602
    addr_603 = 603

    val_70 = 70
    val_220 = 220
    val_0 = 0
    val_970 = 970

    assert vm.memory[addr_600] == val_70
    assert vm.memory[addr_601] == val_220
    assert vm.memory[addr_602] == val_0
    assert vm.memory[addr_603] == val_970
    assert vm.stack == []


def test_sub_mem_direct() -> None:
    """sub_mem: a - memory[B]."""
    vm = VirtualMachine()
    test_addr = 500
    val_b = 30
    val_a = 100

    vm.memory[test_addr] = val_b
    vm.stack.append(val_a)

    vm.execute(Instruction(Opcode.SUB_MEM, test_addr))

    expected_result = 70
    assert vm.stack == [expected_result]


def test_sub_mem_zero() -> None:
    """sub_mem: 0 при равных операндах."""
    vm = VirtualMachine()
    test_addr = 500
    val = 42

    vm.memory[test_addr] = val
    vm.stack.append(val)

    vm.execute(Instruction(Opcode.SUB_MEM, test_addr))

    expected_result = 0
    assert vm.stack == [expected_result]


def test_sub_mem_negative() -> None:
    """sub_mem: отрицательный результат допустим."""
    vm = VirtualMachine()
    test_addr = 500
    val_b = 30
    val_a = 5

    vm.memory[test_addr] = val_b
    vm.stack.append(val_a)

    vm.execute(Instruction(Opcode.SUB_MEM, test_addr))

    expected_result = -25
    assert vm.stack == [expected_result]


def test_sub_mem_preserves_other_memory() -> None:
    """sub_mem не пишет в память, только на стек."""
    vm = VirtualMachine()
    addr_b = 500
    val_b = 30
    other_addr = 999
    other_val = 123
    val_a = 100

    vm.memory[addr_b] = val_b
    vm.memory[other_addr] = other_val
    vm.stack.append(val_a)

    vm.execute(Instruction(Opcode.SUB_MEM, addr_b))

    expected_result = 70
    assert vm.memory[addr_b] == val_b
    assert vm.memory[other_addr] == other_val
    assert vm.stack == [expected_result]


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

    task_src_start = 100
    task_src_end = 106
    task_dst_start = 300
    task_dst_end = 306

    src_actual = [
        vm.memory[a] for a in range(task_src_start, task_src_end)
    ]
    dst_actual = [
        vm.memory[a] for a in range(task_dst_start, task_dst_end)
    ]

    assert src_actual == source
    assert dst_actual == expected


def test_task_vector_length() -> None:
    """Основной пример: вектор длины 6 и вычитаемое 163."""
    program = assemble(parse_file(EXAMPLES / "task_vector.asm"))
    vm = VirtualMachine()
    vm.load_program(program)
    vm.run()

    const_addr = 200
    expected_const = 163

    dst_start = 300
    dst_end = 306

    assert vm.memory[const_addr] == expected_const

    vector_len = len([vm.memory[a] for a in range(dst_start, dst_end)])
    expected_len = 6
    assert vector_len == expected_len