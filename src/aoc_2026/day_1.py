import operator
from collections import Counter
from functools import reduce
from typing import Any

from aoc.puzzle import PuzzleInput


def part_1(puzzle: PuzzleInput) -> Any:
    c = Counter(int(x) for x in puzzle.lines)
    most_common = c.most_common(3)
    most_common_num = [c[0] for c in most_common]
    return reduce(operator.mul, most_common_num, 1)


def part_2(puzzle: PuzzleInput) -> Any:
    c = Counter(int(x) for x in puzzle.lines)
    most_common = c.most_common(len(c))
    most_common_num = [c[0] for c in most_common][-3:]
    return reduce(operator.mul, most_common_num, 1)


# I came 38th (or lower). Man, nobody is doing these any more, are they? :'(
