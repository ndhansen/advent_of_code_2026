from collections import defaultdict
from typing import Any

from aoc import Coord
from aoc.puzzle import PuzzleInput


def parse_puzzle(lines: list[str]) -> list[Coord]:
    positions: list[Coord] = []
    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            if char == "#":
                positions.append(Coord(row=row, col=col))
    return positions


def count_squares(trees: list[Coord]) -> int:
    # To make it more efficient I could find the next edge by looking only in
    # the same row or column
    unique_trees: set[Coord] = set(trees)
    by_rows: dict[int, list[Coord]] = defaultdict(list)
    for coord in trees:
        by_rows[coord.row].append(coord)
    squares: set[frozenset[Coord]] = set()
    for row, row_trees in by_rows.items():
        for tree in row_trees:
            for other_tree in row_trees:
                if tree == other_tree:
                    continue
                dist = abs(other_tree.col - tree.col)
                bl = Coord(row + dist, tree.col)
                br = Coord(row + dist, other_tree.col)
                if bl in unique_trees and br in unique_trees:
                    squares.add(frozenset({tree, other_tree, bl, br}))
    return len(squares)


def part_1(puzzle: PuzzleInput) -> Any:
    edges = parse_puzzle(puzzle.lines)
    squares = count_squares(edges)
    return squares


def count_squares_rotated(trees: list[Coord]) -> int:
    # To make it more efficient I could find the next edge by looking only in
    # the same row or column
    unique_trees: set[Coord] = set(trees)
    squares: set[frozenset[Coord]] = set()
    for tree in trees:
        for other_tree in trees:
            if tree == other_tree:
                continue
            vec = other_tree - tree
            vec_clock = Coord(row=vec.col, col=-vec.row)
            third = tree + vec_clock
            fourth = other_tree + vec_clock
            if third in unique_trees and fourth in unique_trees:
                squares.add(frozenset({tree, other_tree, third, fourth}))
    return len(squares)


def part_2(puzzle: PuzzleInput) -> Any:
    edges = parse_puzzle(puzzle.lines)
    squares = count_squares_rotated(edges)
    return squares


# 1525, my solution isn't elegant tho
