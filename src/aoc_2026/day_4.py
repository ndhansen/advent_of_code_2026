import itertools
from typing import Any

from aoc.puzzle import PuzzleInput


def overlap(barcode: str) -> int:
    for instructions in range(1, len(barcode)):
        padded = barcode + "?" * (instructions - (len(barcode) % instructions))
        batches = list(itertools.batched(padded, instructions))
        by_position = list(map(list, zip(*batches)))
        by_pos_unique = [set(b) for b in by_position]
        if all(len(pos - {"?"}) <= 1 for pos in by_pos_unique):
            return instructions
    return len(barcode)


def part_1(puzzle: PuzzleInput) -> Any:
    total = 0
    for barcode in puzzle.lines:
        print_len = overlap(barcode)
        total += print_len
    return total


def part_2(puzzle: PuzzleInput) -> Any:
    barcode = "".join(puzzle.lines)
    print_len = overlap(barcode)
    return print_len


# Came 1292nd. Surprised I scored so low, my solution covered both parts from the start.
# Wasted some time debugging my solution though.
