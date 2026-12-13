import abc
import enum
import operator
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
        val = num - self.value
        if self.modifier:
            if self.modifier(val):
                if self.modifier(num):
                    return [val]
                return [num, val]
            if self.modifier(num):
                return []
            return [num]
        return [val]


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
        val = self.value - num
        if self.modifier:
            if self.modifier(val):
                if self.modifier(num):
                    return [val]
                return [num, val]
            if self.modifier(num):
                return []
            return [num]
        return [val]


class Operator(enum.Enum):
    GT: Callable[[int, int], bool] = operator.gt
    LT: Callable[[int, int], bool] = operator.lt


class ModifierPlus:
    def __init__(self, static: int) -> None:
        self.static: int = static

    def resolve(self, num: tuple[int, int]) -> tuple[int, int]:
        """
        The original instruction is either:
        - out = in + 123
        Which rearranged for "in" become:
        - in = out - 123
        """
        return (num[0] - self.static, num[1] - self.static)


class ModifierMinus:
    def __init__(self, static: int) -> None:
        self.static: int = static

    def resolve(self, num: tuple[int, int]) -> tuple[int, int]:
        """
        The original instruction is:
        - out = 123 - in
        Which rearranged for "in" become:
        - in = 123 - out
        """
        return (self.static - num[0], self.static - num[1])


class ConditionalPlus:
    def __init__(self, static: int, comparator: Operator, comparison: int) -> None:
        self.static: int = static
        self.comparator: Operator = comparator
        self.comparison: int = comparison

    def resolve(self, num: tuple[int, int]) -> list[tuple[int, int]]:
        """
        The original instruction is either:
        - out = in + 123 if in > 456
        Where the lefthand side can be rearranged for "in" to become:
        - in = out - 123

        Let's say our target is (-10, 30):
        out = in + 6 if in > 6
        - -10 -> -10, ... 6 -> 6 because we're below the GT
        - 13 -> 7, ... 30 -> 24
        giving us: (-10, 6) and (7, 24) for (-10, 24)
        and for (20, 22):
        - 20 -> 14, ..., 22, 16 for (14, 16)

        Rules:
        1. (MIN_RANGE, min(COMPARATOR, MAX_RANGE))
        2. (max(COMPARATOR + 1, MIN_RANGE - static), MAX_RANGE - static)
        """


class ConditionalMinus:
    def __init__(self, static: int, comparator: Operator, comparison: int) -> None:
        self.static: int = static
        self.comparator: Operator = comparator
        self.comparison: int = comparison

    def resolve(self, num: tuple[int, int]) -> list[tuple[int, int]]:
        """
        The original instruction is:
        - out = 123 - in if in > 456

        Let's say our target is 6:
        out = 6 - in if in > 6
        6 = 6 - in if in > 6  | 6 works because 6 isn't > 6
        6 = 6 - in if in > 6  | 12 works because 12 - 6 is 6
        target: 100
        100 = 6 - in if in > 6  | 106 works because 106 > 6
        So:
        - if "out" doesn't trigger the condition, it works.
        - if `static - out` triggers the condition, then `static - out` is valid.
        - if `static - out` doesn't trigger the condition, and `out` does trigger
          the condition, then there is no solution. Ex:
            Let's say our target is 10:
            out = 11 - in if in > 9
            1 doesn't work because it's <= 9
            10 doesnt' work because it's > 9 and 11 - 10 != 10

        Now extending this to sequences of numbers, let's say our target is -10 to 30:
        - -10 -> 21, -9 -> 20, ..., 1 -> 10, stops working.
        - OR -10 -> -10, ... -> 8 -> 8
        So the generic stopping point is right above 9, the comparison. And (-10, 30) would be transformed in to (10, 21)
        And for the part outside the matching range we have from the lower bound up to 9, so (-10, 9)
        Combine these for (-10, 21)
        So I think: (11 - 10) up until the start of the incoming range, combined with the component outside the range

        Same extension for:
        out = 6 - in if in > 6
        - -10 -> 16, -9 -> 15, ..., -1 -> 7, 0 -> 0, 1 -> 1, ..., 6 -> 6
        - OR -10 -> -10, ..., 6 -> 6
        Now we have two splits: One where `in` > 6 for (7, 16), one where `in` == `out` and `in < 6` for (0, 6), combined (0, 16)
        And we have a second variation, for (-10, 6), combined with the above (-10, 16)
        So I think I have to combine the component outside the matching comparator with (from (6-7) to the start of the range.
        Rules for GT:
        1. (MIN_RANGE, min(COMPARATOR, MAX_RANGE)) if MIN_RANGE <= COMPARATOR
        2. (max(static - MAX_RANGE, COMPARATOR + 1), max(COMPARATOR + 1, static - MIN_RANGE)) if MAX_RANGE > COMPARATOR
        out = 6 - in if in > -600 for (-10, 30)
        - 30 -> -24, ... -10 -> 16,

        Now with less than:
        out = 11 - in if in < 9
        - not possible up until: 3 -> 8, 4 -> 7, ..., 8 -> 3, SPLIT, 9 -> 9, ...30 -> 30
        Now we have (3, 30), and technically a crossover happened in between but didn't affect the numbers, meaning (3, 30)
        But it didn't work up until 11 - (9 - 1)

        Let's try (-40, 30):
        out = 6 - in if in < 6
        So, 6 onwards not matching means (6, 30)
        - OR: 30 -> -24, ..., 1 -> 5
        Rules for LT:
        1. (max(COMPARATOR, MIN_RANGE), MAX_RANGE) if MAX_RANGE >= COMPARATOR
        2. WRONG: (max(static - MAX_RANGE, static - MIN_RANGE), min(COMPARATOR - 1, MAX_RANGE + static))
        """
        valid: list[tuple[int, int]] = []
        if self.comparator == Operator.GT:
            if num[0] <= self.comparison:
                valid.append((num[0], min(self.comparison, num[1])))
            upper_end = min(self.static - num[0], num[1])
            if upper_end >= self.comparison + 1:
                valid.append((self.comparison + 1, upper_end))
        else:
            if self.comparison <= num[1]:
                valid.append((max(self.comparison, num[0]), num[1]))
            lower_end = max(self.static - num[1], num[0])
            if lower_end <= self.comparison - 1:
                valid.append((lower_end, self.comparison - 1))
        return valid

        # num_in = self.static - num.start
        # if not self.comparator.value(num_in, self.comparison) and self.comparator.value(
        #     num.start, self.comparison
        # ):
        #     return []
        # valid: list[CompressedNum] = []
        # if self.comparator.value(num_in, self.comparison):
        #     valid.append(CompressedNum(start=num_in, numbers=1))
        # if not self.comparator.value(num.start, self.comparison):
        #     valid.append(num)
        # return valid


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
        # real_loc_ids: set[int] = set()
        # for location_id in new_loc_ids:
        #     if instruction.resolve(location_id) in location_ids:
        #         real_loc_ids.add(location_id)
        #     else:
        #         print(f"{i}: Found wrong number: {location_id}")
        location_ids = new_loc_ids
        if puzzle.test:
            print(sorted(location_ids))
        else:
            print(i, len(location_ids))
        i += 1
    return len(location_ids)
