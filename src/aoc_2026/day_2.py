import itertools
from typing import Any

from aoc.puzzle import PuzzleInput

POSITIONS = {
    "r": 0,
    "o": 1,
    "y": 2,
    "g": 3,
    "b": 4,
    "v": 5,
}


def part_1(puzzle: PuzzleInput) -> Any:
    total = 0
    markers = list(puzzle.lines[0])
    markers.insert(0, "r")
    for current, destination in itertools.pairwise(markers):
        dist = (POSITIONS[destination] - POSITIONS[current]) % len(POSITIONS)
        if dist == 0:
            dist = len(POSITIONS)
        total += dist
    return total


VALUES = ["r", "v", "b", "g", "y", "o"]


def part_2(puzzle: PuzzleInput) -> Any:
    total = 0
    markers = list(puzzle.lines[0])
    markers.sort(key=lambda x: VALUES.index(x))

    markers.insert(0, "r")
    for current, destination in itertools.pairwise(markers):
        dist = (POSITIONS[destination] - POSITIONS[current]) % len(POSITIONS)
        if dist == 0:
            dist = len(POSITIONS)
        total += dist
    return total


# Came 871. I was too tired and misread the instructions for part 1
