import abc
import enum
from collections.abc import Callable
from functools import partial
from typing import Any, final, override

from aoc import CompactList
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
    GT = "GT"
    LT = "LT"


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


# target = static - in
# Minus is really just: target = static + (-in)


class ConsolidatedInstruction:
    def __init__(
        self,
        static: int,
        comparator: Operator,
        comparison: float,
        negative_in: bool = False,
    ) -> None:
        self.static: int = static
        self.comparator: Operator = comparator
        self.comparison: float = comparison
        self.negative_in: bool = negative_in

    def resolve(self, num: tuple[int, int]) -> list[tuple[int, int]]:
        """
        The original instruction is either:
        - out = in + 123 if in > 456
        Where the lefthand side can be rearranged for "in" to become:
        - in = out - 123

        Let's say our target is (-10, 30):
        out = in + 2 if in > 6
        - -10 -> -10, ... 6 -> 6 because we're below the GT
        - 7 -> 5, ..., 30 -> 28 because we need to sub 2 to get our target
        giving us: (-10, 6) and (5, 28) for (-10, 28)

        Rules for GT:
        1. (MIN_RANGE, min(COMPARATOR, MAX_RANGE)) IF MIN_RANGE <= COMPARATOR
        2. (max(COMPARATOR + 1, MIN_RANGE) - static, MAX_RANGE - static) IF MAX_RANGE > COMPARATOR

        Let's say our target is (-10, 30):
        out = in + 2 if in < 6
        - -10 -> -12, ..., 7 -> 5 for (-12, 5)
        - 6 -> 6, ..., 30 -> 30 for (6, 30)
        for [(-12, 30)]

        Let's say our target is (-10, 30):
        out = 6 + in if in < 6
        - 6 -> 6, ..., 30 -> 30
        - -10 -> -16, ..., 11 -> 5

        Rules for LT:
        1. (max(COMPARATOR, MIN_RANGE), MAX_RANGE) if MAX_RANGE >= COMPARATOR
        2. (MIN_RANGE - static, B) IF MIN_RANGE < COMPARATOR
        2. B: min(COMPARATOR - 1, MAX_RANGE - static)

        For negatives:
        Let's say our target is (-10, 30):
        out = 2 - in if in < 6
        out = 2 + (-in) if in < 6

        if in is negative and we want to reverse that:
        - -in = out - 123
        - in = -1 * (out - 123)
        - in = -out + 123
        - in = 123 - out
        """
        valid: list[tuple[int, int]] = []
        if self.comparator == Operator.GT:
            if num[0] <= self.comparison:
                valid.append((num[0], min(int(self.comparison), num[1])))
            if self.negative_in:
                # upper = self.static - max(int(self.comparison) + 1, num[0])
                upper = self.static - num[0]
                lower = self.static - num[1]
                lower = max(self.comparison + 1, lower)
                if upper > self.comparison:
                    valid.append((int(lower), upper))
            else:
                upper = num[1] - self.static
                # lower = max(int(self.comparison) + 1, num[0]) - self.static
                lower = num[0] - self.static
                lower = max(self.comparison + 1, lower)
                if upper > self.comparison:
                    valid.append((int(lower), upper))
        else:
            if num[1] >= self.comparison:
                valid.append((max(int(self.comparison), num[0]), num[1]))
            if self.negative_in:
                lower = self.static - min(self.comparison, num[1])
                upper = self.static - num[0]
                if lower < self.comparison:
                    valid.append((int(lower), upper))
            else:
                lower = num[0] - self.static
                upper = min(self.comparison - 1, num[1] - self.static)
                if lower < self.comparison:
                    valid.append((lower, int(upper)))
        return valid


def parse_puzzle_2(lines: list[str]) -> list[ConsolidatedInstruction]:
    instructions: list[ConsolidatedInstruction] = []
    for line in lines:
        remaining = line.split(" = ", maxsplit=1)[1]
        sign = Operator.GT
        conditional = float("-inf")
        if "if" in remaining:
            if ">" in remaining:
                conditional = int(remaining.split(" > ", maxsplit=1)[1])
                sign = Operator.GT
            if "<" in remaining:
                conditional = int(remaining.split(" < ", maxsplit=1)[1])
                sign = Operator.LT
        static = 0
        negative_in = False
        if "+" in remaining:
            num = remaining.split(" + ", maxsplit=1)[1]
            if "if" in num:
                num = num.split(" ", maxsplit=1)[0]
            static = int(num)
        else:
            num = remaining.split(" - ", maxsplit=1)[0]
            static = int(num)
            negative_in = True
        instructions.append(
            ConsolidatedInstruction(
                static=static,
                comparator=sign,
                comparison=conditional,
                negative_in=negative_in,
            )
        )
    return instructions


def part_1(puzzle: PuzzleInput) -> Any:
    instructions = parse_puzzle(puzzle.lines)
    acc = 2026
    for instruction in instructions:
        acc = instruction.resolve(acc)
    return acc


def test_condition(
    condition: ConsolidatedInstruction,
    target: tuple[int, int],
    nums_in: list[tuple[int, int]],
) -> None:
    out = condition.resolve(target)
    cl = CompactList()
    for start, end in out:
        cl.append(start, end)
    assert cl.numbers == nums_in


def part_2(puzzle: PuzzleInput) -> Any:
    # out = 6 - in if in > 6
    cond = ConsolidatedInstruction(
        static=6, comparator=Operator.GT, comparison=6, negative_in=True
    )
    test_condition(cond, target=(-10, 30), nums_in=[(-10, 16)])

    # out = 6 - in if in < 6
    cond = ConsolidatedInstruction(
        static=6, comparator=Operator.LT, comparison=6, negative_in=True
    )
    import pudb

    pudb.set_trace()
    test_condition(cond, target=(-10, 30), nums_in=[(-24, 30)])

    # out = 6 - in if in > 600
    cond = ConsolidatedInstruction(
        static=6, comparator=Operator.GT, comparison=600, negative_in=True
    )
    test_condition(cond, target=(-10, 30), nums_in=[(-10, 30)])

    # out = 6 - in if in < 600
    cond = ConsolidatedInstruction(
        static=6, comparator=Operator.LT, comparison=600, negative_in=True
    )
    test_condition(cond, target=(-10, 30), nums_in=[(-24, 16)])

    # out = 6 - in if in > -600
    cond = ConsolidatedInstruction(
        static=6, comparator=Operator.GT, comparison=-600, negative_in=True
    )
    test_condition(cond, target=(-10, 30), nums_in=[(-24, 16)])

    # out = 6 - in if in < -600
    cond = ConsolidatedInstruction(
        static=6, comparator=Operator.LT, comparison=-600, negative_in=True
    )
    test_condition(cond, target=(-10, 30), nums_in=[(-10, 30)])

    # out = 2 - in if in < 6
    cond = ConsolidatedInstruction(
        static=2, comparator=Operator.LT, comparison=6, negative_in=True
    )
    test_condition(cond, target=(5, 30), nums_in=[(-3, -3), (6, 30)])

    # out = 2 - in if in > 6
    cond = ConsolidatedInstruction(
        static=2, comparator=Operator.GT, comparison=6, negative_in=True
    )
    test_condition(cond, target=(5, 7), nums_in=[(5, 6)])

    # out = 2 - in if in > -6
    cond = ConsolidatedInstruction(
        static=2, comparator=Operator.GT, comparison=-6, negative_in=True
    )
    test_condition(cond, target=(5, 7), nums_in=[(-5, -3)])

    # out = 4769 - in if in < 2385
    cond = ConsolidatedInstruction(
        static=4769, comparator=Operator.LT, comparison=6, negative_in=True
    )
    test_condition(cond, target=(2385, 2385), nums_in=[(2384, 2385)])

    print("Minus tests passed")

    # out = 6 + in if in > 6
    cond = ConsolidatedInstruction(static=6, comparator=Operator.GT, comparison=6)
    test_condition(cond, target=(-10, 30), nums_in=[(-10, 24)])

    # out = 6 + in if in < 6
    cond = ConsolidatedInstruction(static=6, comparator=Operator.LT, comparison=6)
    test_condition(cond, target=(-10, 30), nums_in=[(-16, 30)])

    # out = 6 + in if in > 600
    cond = ConsolidatedInstruction(static=6, comparator=Operator.GT, comparison=600)
    test_condition(cond, target=(-10, 30), nums_in=[(-10, 30)])

    # out = 6 + in if in < 600
    cond = ConsolidatedInstruction(static=6, comparator=Operator.LT, comparison=600)
    test_condition(cond, target=(-10, 30), nums_in=[(-16, 24)])

    # out = 6 + in if in > -600
    cond = ConsolidatedInstruction(static=6, comparator=Operator.GT, comparison=-600)
    test_condition(cond, target=(-10, 30), nums_in=[(-16, 24)])

    # out = 6 + in if in < -600
    cond = ConsolidatedInstruction(static=6, comparator=Operator.LT, comparison=-600)
    test_condition(cond, target=(-10, 30), nums_in=[(-10, 30)])

    # out = 2 + in if in < 6
    cond = ConsolidatedInstruction(static=2, comparator=Operator.LT, comparison=6)
    test_condition(cond, target=(7, 7), nums_in=[(5, 5), (7, 7)])

    # out = 2 + in if in > 6
    cond = ConsolidatedInstruction(static=2, comparator=Operator.GT, comparison=6)
    test_condition(cond, target=(7, 7), nums_in=[])

    # out = 2 + in if in > 6
    cond = ConsolidatedInstruction(static=2, comparator=Operator.GT, comparison=6)
    test_condition(cond, target=(5, 9), nums_in=[(5, 7)])

    print("Plus tests passed")

    old_instructions = parse_puzzle(puzzle.lines)
    instructions = parse_puzzle_2(puzzle.lines)
    targets = CompactList()
    targets.append(2026, 2026)

    i = 0
    location_ids = {2026}
    per_step: dict[int, set[int]] = {}
    for instruction in reversed(old_instructions):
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
        per_step[i] = location_ids.copy()
        if puzzle.test:
            print(sorted(location_ids))
        else:
            print(i, len(location_ids))
        i += 1

    i = 0
    import pudb

    pudb.set_trace()
    for instruction in reversed(instructions):
        new_targets: list[tuple[int, int]] = []
        for location_id in targets.numbers:
            new_targets.extend(instruction.resolve(location_id))
        targets = CompactList()
        for start, end in new_targets:
            targets.append(start, end)
        print(i)
        if puzzle.test:
            print("Old:")
            print(sorted(per_step[i]))
            print("New:")
            print(targets.numbers)
        else:
            print(len(targets))
        i += 1
    return len(targets)
