import enum
import itertools
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from typing import Any, override

import aoc
from aoc import Coord
from aoc.puzzle import PuzzleInput


class Tiles(enum.Enum):
    WALL = "#"
    ROBOT = "@"
    PATH = "."
    SHELTER = "S"


@dataclass
class Region:
    tiles: dict[Coord, Tiles]
    start: Coord
    end: Coord


def parse_section(lines: list[str]) -> Region:
    tiles: dict[Coord, Tiles] = {}
    start: Coord | None = None
    end: Coord | None = None
    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            loc = Coord(row=row, col=col)
            match char:
                case "#":
                    tiles[loc] = Tiles.WALL
                case ".":
                    tiles[loc] = Tiles.PATH
                case "@":
                    tiles[loc] = Tiles.PATH
                    start = loc
                case "S":
                    tiles[loc] = Tiles.SHELTER
                    end = loc
                case _:
                    raise ValueError
    if start is None or end is None:
        raise ValueError
    return Region(tiles=tiles, start=start, end=end)


def parse_puzzle_segment(lines: list[str]) -> list[Region]:
    walls: list[int] = []
    flipped_lines = list(zip(*lines))
    for col, line in enumerate(flipped_lines):
        if set(line) == {"#"}:
            walls.append(col)

    regions: list[Region] = []
    for left, right in itertools.pairwise(walls):
        section: list[str] = []
        for line in lines:
            section.append(line[left : right + 1])
        regions.append(parse_section(section))

    return regions


def parse_puzzle(raw_text: str) -> list[list[Region]]:
    different_puzzle_lines = raw_text.split("\n\n")
    regions: list[list[Region]] = []
    for raw_puzzle_lines in different_puzzle_lines:
        lines = raw_puzzle_lines.splitlines()
        regions.append(parse_puzzle_segment(lines))
    return regions


class MazeHeuristic(aoc.a_star.Heuristic[Coord]):
    @override
    def __call__(self, current: Coord, target: Coord) -> float:
        row_diff = abs((current - target).row)
        col_diff = abs((current - target).col)
        return float(row_diff + col_diff)


class MazeNeighbors(aoc.a_star.Neighbors[Coord]):
    def __init__(self, maze: Region) -> None:
        self.maze: Region = maze

    @override
    def __call__(self, current: Coord, paths: Mapping[Coord, Coord]) -> Iterator[Coord]:
        for potential_neighbor in [
            Coord(-1, 0),
            Coord(1, 0),
            Coord(0, -1),
            Coord(0, 1),
        ]:
            neighbor = current + potential_neighbor
            if self.maze.tiles[neighbor] in {Tiles.PATH, Tiles.SHELTER}:
                yield neighbor


class MazeCost(aoc.a_star.Cost[Coord]):
    @override
    def __call__(
        self, paths: Mapping[Coord, Coord], current: Coord, last: Coord
    ) -> float:
        return 1


def steps_to_goal(region: Region) -> int:
    _, actual_cost = aoc.a_star.a_star(
        region.start,
        region.end,
        MazeHeuristic(),
        MazeCost(),
        MazeNeighbors(region),
    )
    return int(actual_cost)


def part_1(puzzle: PuzzleInput) -> Any:
    mazes = parse_puzzle(puzzle.raw)
    total = 1
    for maze_section in mazes:
        score = 0
        for maze_segment in maze_section:
            score += steps_to_goal(maze_segment)
        total *= score
    return total


class MultiMazeHeuristic(aoc.a_star.Heuristic[tuple[Coord, ...]]):
    def __init__(self, regions: list[Region]) -> None:
        self.regions: list[Region] = regions

    @override
    def __call__(self, current: tuple[Coord, ...], target: tuple[Coord, ...]) -> float:
        largest = 0.0
        for start, end in zip(current, target):
            row_diff = abs((start - end).row)
            col_diff = abs((start - end).col)
            largest = max(largest, int(row_diff + col_diff))
        return largest

        # for region, start in zip(self.regions, current):
        #     _, actual_cost = aoc.a_star.a_star(
        #         start,
        #         region.end,
        #         MazeHeuristic(),
        #         MazeCost(),
        #         MazeNeighbors(region),
        #     )
        #     largest = max(largest, actual_cost)
        # return largest


class MultiMazeNeighbors(aoc.a_star.Neighbors[tuple[Coord, ...]]):
    def __init__(self, regions: list[Region]) -> None:
        self.regions: list[Region] = regions

    @override
    def __call__(
        self,
        current: tuple[Coord, ...],
        paths: Mapping[tuple[Coord, ...], tuple[Coord, ...]],
    ) -> Iterator[tuple[Coord, ...]]:
        for potential_neighbor in [
            Coord(-1, 0),
            Coord(1, 0),
            Coord(0, -1),
            Coord(0, 1),
        ]:
            neighbors: list[Coord] = []
            for region, current_loc in zip(self.regions, current):
                neighbor = current_loc + potential_neighbor
                if region.tiles[neighbor] in {Tiles.PATH, Tiles.SHELTER}:
                    neighbors.append(neighbor)
                else:
                    neighbors.append(current_loc)
            yield tuple(neighbors)


class MultiMazeCost(aoc.a_star.Cost[tuple[Coord, ...]]):
    @override
    def __call__(
        self,
        paths: Mapping[tuple[Coord, ...], tuple[Coord, ...]],
        current: tuple[Coord, ...],
        last: tuple[Coord, ...],
    ) -> float:
        return 1


def multi_steps(regions: list[Region]) -> int:
    starts = tuple(r.start for r in regions)
    goals = tuple(r.end for r in regions)
    _, actual_cost = aoc.a_star.a_star(
        starts,
        goals,
        MultiMazeHeuristic(regions=regions),
        MultiMazeCost(),
        MultiMazeNeighbors(regions=regions),
    )
    return int(actual_cost)


def part_2(puzzle: PuzzleInput) -> Any:
    mazes = parse_puzzle(puzzle.raw)
    print("Warning: this is slow. You'll have to wait a bit. It works, I promise.")
    total = 1
    for maze_section in mazes:
        total *= multi_steps(regions=maze_section)
    return total


# 813 yeah baby! We would be so back if I had solve Day 9 part 2 by now...
