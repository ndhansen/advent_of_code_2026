import abc
from collections.abc import Callable
from functools import partial
from typing import Any, final, override

from aoc.puzzle import PuzzleInput


class Instruction(abc.ABC):
    def __init__(
        self, value: int, modifier: Callable[[int], bool] | None = None
    ) -> None:
        self.value: int = value
        self.modifier: Callable[[int], bool] | None = modifier

    @abc.abstractmethod
    def resolve(self, num: int) -> int: ...

    @abc.abstractmethod
    def resolve_both(self, num: int) -> list[int]: ...


@final
class AddInstruction(Instruction):
    def __init__(
        self, value: int, modifier: Callable[[int], bool] | None = None
    ) -> None:
        super().__init__(value, modifier)

    @override
    def resolve(self, num: int) -> int:
        if self.modifier:
            if self.modifier(num):
                return num + self.value
            else:
                return num
        return num + self.value

    @override
    def resolve_both(self, num: int) -> list[int]:
        if self.modifier:
            val = num - self.value
            if self.modifier(val):
                return [num, val]
            return [num]
        return [num - self.value]


@final
class SubtractInstruction(Instruction):
    def __init__(
        self, value: int, modifier: Callable[[int], bool] | None = None
    ) -> None:
        super().__init__(value, modifier)

    @override
    def resolve(self, num: int) -> int:
        if self.modifier:
            if self.modifier(num):
                return self.value - num
            else:
                return num
        return self.value - num

    @override
    def resolve_both(self, num: int) -> list[int]:
        if self.modifier:
            val = self.value - num
            if self.modifier(val):
                return [num, val]
            return [num]
        return [self.value - num]


def parse_puzzle(lines: list[str]) -> list[Instruction]:
    instructions: list[Instruction] = []
    for line in lines:
        remaining = line.split(" = ", maxsplit=1)[1]
        func = None
        if "if" in remaining:
            if ">" in remaining:
                conditional = int(remaining.split(" > ", maxsplit=1)[1])
                func = partial(lambda x, cond=conditional: x > cond)
            if "<" in remaining:
                conditional = int(remaining.split(" < ", maxsplit=1)[1])
                func = lambda x, cond=conditional: x < cond
        if "+" in remaining:
            num = remaining.split(" + ", maxsplit=1)[1]
            if "if" in num:
                num = num.split(" ", maxsplit=1)[0]
            instructions.append(AddInstruction(int(num), func))
        else:
            num = remaining.split(" - ", maxsplit=1)[0]
            instructions.append(SubtractInstruction(int(num), func))
    return instructions


def part_1(puzzle: PuzzleInput) -> Any:
    instructions = parse_puzzle(puzzle.lines)
    acc = 2026
    for instruction in instructions:
        acc = instruction.resolve(acc)
    return acc


def part_2(puzzle: PuzzleInput) -> Any:
    instructions = parse_puzzle(puzzle.lines)
    location_ids = {2026}
    i = 0
    for instruction in reversed(instructions):
        new_loc_ids: set[int] = set()
        for location_id in location_ids:
            new_loc_ids.update(instruction.resolve_both(location_id))
        real_loc_ids: set[int] = set()
        for location_id in new_loc_ids:
            if instruction.resolve(location_id) in location_ids:
                real_loc_ids.add(location_id)
        location_ids = real_loc_ids
        print(i, len(location_ids))
        i += 1
    return len(location_ids)
