import enum
from collections import defaultdict
from typing import Any

from aoc import Coord, Direction
from aoc.puzzle import PuzzleInput


class Trace(enum.Enum):
    OBSTRUCTION = "#"
    DAMAGED = "."
    NORTH_SOUTH = "|"
    WEST_EAST = "-"
    NORTH_EAST = "L"
    EAST_SOUTH = "F"
    SOUTH_WEST = "7"
    WEST_NORTH = "J"


def parse_puzzle(
    lines: list[str],
) -> tuple[dict[Trace, list[Coord]], dict[Coord, Trace]]:
    by_trace: dict[Trace, list[Coord]] = defaultdict(list)
    by_coord: dict[Coord, Trace] = {}
    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            location = Coord(row=row, col=col)
            match char:
                case "#":
                    point = Trace.OBSTRUCTION
                case ".":
                    point = Trace.DAMAGED
                case "|":
                    point = Trace.NORTH_SOUTH
                case "-":
                    point = Trace.WEST_EAST
                case "L":
                    point = Trace.NORTH_EAST
                case "F":
                    point = Trace.EAST_SOUTH
                case "7":
                    point = Trace.SOUTH_WEST
                case "J":
                    point = Trace.WEST_NORTH
                case _:
                    raise ValueError

            by_coord[location] = point
            by_trace[point].append(location)

    return by_trace, by_coord


def possible_connections(
    loc: Coord, traces: dict[Coord, Trace]
) -> list[tuple[Direction, Trace]]:
    possible: list[tuple[Direction, Trace]] = []
    top = loc + Direction.NORTH
    if top in traces:
        above = traces[top]
        match above:
            case (
                Trace.DAMAGED | Trace.NORTH_SOUTH | Trace.SOUTH_WEST | Trace.EAST_SOUTH
            ):
                possible.append((Direction.NORTH, above))
            case _:
                pass
    bot = loc + Direction.SOUTH
    if bot in traces:
        bellow = traces[bot]
        match bellow:
            case (
                Trace.DAMAGED | Trace.NORTH_SOUTH | Trace.WEST_NORTH | Trace.NORTH_EAST
            ):
                possible.append((Direction.SOUTH, bellow))
            case _:
                pass
    left = loc + Direction.WEST
    if left in traces:
        to_left = traces[left]
        match to_left:
            case Trace.DAMAGED | Trace.WEST_EAST | Trace.NORTH_EAST | Trace.EAST_SOUTH:
                possible.append((Direction.WEST, to_left))
            case _:
                pass
    right = loc + Direction.EAST
    if right in traces:
        to_right = traces[right]
        match to_right:
            case Trace.DAMAGED | Trace.WEST_EAST | Trace.WEST_NORTH | Trace.SOUTH_WEST:
                possible.append((Direction.EAST, to_right))
            case _:
                pass
    return possible


def trace_from_possible(possible: list[tuple[Direction, Trace]]) -> Trace | None:
    targets_without_damaged = {d for d, t in possible if t != Trace.DAMAGED}
    if len(targets_without_damaged) == 2:
        if {Direction.NORTH, Direction.SOUTH} == targets_without_damaged:
            return Trace.NORTH_SOUTH
        if {Direction.WEST, Direction.EAST} == targets_without_damaged:
            return Trace.WEST_EAST
        if {Direction.NORTH, Direction.EAST} == targets_without_damaged:
            return Trace.NORTH_EAST
        if {Direction.EAST, Direction.SOUTH} == targets_without_damaged:
            return Trace.EAST_SOUTH
        if {Direction.SOUTH, Direction.WEST} == targets_without_damaged:
            return Trace.SOUTH_WEST
        if {Direction.WEST, Direction.NORTH} == targets_without_damaged:
            return Trace.WEST_NORTH

    targets_with_damaged = {d for d, _ in possible}
    if len(targets_with_damaged) != 2:
        return None
    if {Direction.NORTH, Direction.SOUTH} == targets_with_damaged:
        return Trace.NORTH_SOUTH
    if {Direction.WEST, Direction.EAST} == targets_with_damaged:
        return Trace.WEST_EAST
    if {Direction.NORTH, Direction.EAST} == targets_with_damaged:
        return Trace.NORTH_EAST
    if {Direction.EAST, Direction.SOUTH} == targets_with_damaged:
        return Trace.EAST_SOUTH
    if {Direction.SOUTH, Direction.WEST} == targets_with_damaged:
        return Trace.SOUTH_WEST
    if {Direction.WEST, Direction.NORTH} == targets_with_damaged:
        return Trace.WEST_NORTH
    raise ValueError


def calc_score(loc: Coord, trace: Trace) -> int:
    match trace:
        case Trace.NORTH_SOUTH:
            base_cost = 2
        case Trace.WEST_EAST:
            base_cost = 3
        case Trace.EAST_SOUTH:
            base_cost = 5
        case Trace.SOUTH_WEST:
            base_cost = 7
        case Trace.NORTH_EAST:
            base_cost = 11
        case Trace.WEST_NORTH:
            base_cost = 13
        case _:
            base_cost = 0
    position_factor = 1 + loc.row + (1_000 * loc.col)
    return base_cost * position_factor


def pretty_print(size: int, by_coord: dict[Coord, Trace]) -> None:
    for row in range(size):
        for col in range(size):
            print(by_coord[Coord(row=row, col=col)].value, end="")
        print()


def part_1(puzzle: PuzzleInput) -> Any:
    by_trace, by_coord = parse_puzzle(lines=puzzle.lines)
    old_length = len(by_trace[Trace.DAMAGED]) + 1
    while len(by_trace[Trace.DAMAGED]) < old_length:
        old_length = len(by_trace[Trace.DAMAGED])
        to_remove: list[Coord] = []
        for candidate in by_trace[Trace.DAMAGED]:
            connections = possible_connections(candidate, by_coord)
            if new_trace := trace_from_possible(connections):
                by_trace[new_trace].append(candidate)
                by_coord[candidate] = new_trace
                to_remove.append(candidate)
        for removal in to_remove:
            by_trace[Trace.DAMAGED].remove(removal)

    if puzzle.test:
        pretty_print(len(puzzle.lines), by_coord)

    score = 0
    for loc, trace in by_coord.items():
        score += calc_score(loc, trace)
    return score


def part_2(puzzle: PuzzleInput) -> Any:
    return 0
