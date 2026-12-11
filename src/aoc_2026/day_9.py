import enum
import itertools
from collections import defaultdict
from typing import Any

import z3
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


def fill_in_puzzle(
    by_trace: dict[Trace, list[Coord]], by_coord: dict[Coord, Trace]
) -> tuple[dict[Trace, list[Coord]], dict[Coord, Trace]]:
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
    return by_trace, by_coord


def part_1(puzzle: PuzzleInput) -> Any:
    by_trace, by_coord = parse_puzzle(lines=puzzle.lines)
    _, by_coord = fill_in_puzzle(by_trace, by_coord)

    if puzzle.test:
        pretty_print(len(puzzle.lines), by_coord)

    score = 0
    for loc, trace in by_coord.items():
        score += calc_score(loc, trace)
    return score


def opposite_direction(direction: Direction) -> Direction:
    match direction:
        case Direction.NORTH:
            return Direction.SOUTH
        case Direction.SOUTH:
            return Direction.NORTH
        case Direction.EAST:
            return Direction.WEST
        case Direction.WEST:
            return Direction.EAST


def z3_prefix(location: Coord) -> str:
    return f"row_{location.row}_col_{location.col}__"


def get_surrounding(
    location: Coord,
    surrounding: set[Direction],
    north: bool,
    east: bool,
    south: bool,
    west: bool,
) -> list:
    expressions = []
    if Direction.NORTH in surrounding:
        other_north = z3.Bool(
            z3_prefix(location + Direction.NORTH) + Direction.SOUTH.value
        )
        if not north:
            other_north = z3.Not(other_north)
        expressions.append(other_north)
    if Direction.SOUTH in surrounding:
        other_south = z3.Bool(
            z3_prefix(location + Direction.SOUTH) + Direction.NORTH.value
        )
        if not south:
            other_south = z3.Not(other_south)
        expressions.append(other_south)
    if Direction.WEST in surrounding:
        other_west = z3.Bool(
            z3_prefix(location + Direction.WEST) + Direction.EAST.value
        )
        if not west:
            other_west = z3.Not(other_west)
        expressions.append(other_west)
    if Direction.EAST in surrounding:
        other_east = z3.Bool(
            z3_prefix(location + Direction.EAST) + Direction.WEST.value
        )
        if not east:
            other_east = z3.Not(other_east)
        expressions.append(other_east)
    return expressions


def equation_for_known(location: Coord, traces: dict[Coord, Trace]):
    surrounding: set[Direction] = set()
    for direction in Direction:
        other_loc = location + direction
        if other_loc not in traces or traces[other_loc] == Trace.OBSTRUCTION:
            continue
        surrounding.add(direction)

    north = z3.Bool(z3_prefix(location) + Direction.NORTH.value)
    east = z3.Bool(z3_prefix(location) + Direction.EAST.value)
    south = z3.Bool(z3_prefix(location) + Direction.SOUTH.value)
    west = z3.Bool(z3_prefix(location) + Direction.WEST.value)

    expressions = []
    match traces[location]:
        case Trace.NORTH_SOUTH:
            expressions.extend(
                [
                    north,
                    z3.Not(east),
                    south,
                    z3.Not(west),
                ]
            )
            expressions.extend(
                get_surrounding(location, surrounding, True, False, True, False)
            )
        case Trace.WEST_EAST:
            expressions.extend(
                [
                    z3.Not(north),
                    east,
                    z3.Not(south),
                    west,
                ]
            )
            expressions.extend(
                get_surrounding(location, surrounding, False, True, False, True)
            )
        case Trace.NORTH_EAST:
            expressions.extend(
                [
                    north,
                    east,
                    z3.Not(south),
                    z3.Not(west),
                ]
            )
            expressions.extend(
                get_surrounding(location, surrounding, True, True, False, False)
            )
        case Trace.EAST_SOUTH:
            expressions.extend(
                [
                    z3.Not(north),
                    east,
                    south,
                    z3.Not(west),
                ]
            )
            expressions.extend(
                get_surrounding(location, surrounding, False, True, True, False)
            )
        case Trace.SOUTH_WEST:
            expressions.extend(
                [
                    z3.Not(north),
                    z3.Not(east),
                    south,
                    west,
                ]
            )
            expressions.extend(
                get_surrounding(location, surrounding, False, False, True, True)
            )
        case Trace.WEST_NORTH:
            expressions.extend(
                [
                    north,
                    z3.Not(east),
                    z3.Not(south),
                    west,
                ]
            )
            expressions.extend(
                get_surrounding(location, surrounding, True, False, False, True)
            )
        case _:
            raise ValueError
    return z3.And(*expressions)


def equation_for_damaged(location: Coord, traces: dict[Coord, Trace]):
    surrounding: set[Direction] = set()
    for direction in Direction:
        neighbor = location + direction
        if neighbor not in traces or traces[neighbor] == Trace.OBSTRUCTION:
            continue
        match direction:
            case Direction.NORTH:
                if traces[neighbor] in {
                    Trace.DAMAGED,
                    Trace.SOUTH_WEST,
                    Trace.EAST_SOUTH,
                    Trace.NORTH_SOUTH,
                }:
                    surrounding.add(direction)
            case Direction.SOUTH:
                if traces[neighbor] in {
                    Trace.DAMAGED,
                    Trace.NORTH_SOUTH,
                    Trace.NORTH_EAST,
                    Trace.WEST_NORTH,
                }:
                    surrounding.add(direction)
            case Direction.WEST:
                if traces[neighbor] in {
                    Trace.DAMAGED,
                    Trace.EAST_SOUTH,
                    Trace.NORTH_EAST,
                    Trace.WEST_EAST,
                }:
                    surrounding.add(direction)
            case Direction.EAST:
                if traces[neighbor] in {
                    Trace.DAMAGED,
                    Trace.SOUTH_WEST,
                    Trace.WEST_EAST,
                    Trace.WEST_NORTH,
                }:
                    surrounding.add(direction)
    if len(surrounding) < 2:
        raise ValueError

    equations = []
    all_directions = set(Direction)
    for combination in itertools.combinations(surrounding, r=2):
        bools = []
        for direction in combination:
            other_location = location + direction
            bools.append(z3.Bool(z3_prefix(location) + direction.value))
            bools.append(
                z3.Bool(z3_prefix(other_location) + opposite_direction(direction).value)
            )

        for direction in all_directions - set(combination):
            bools.append(z3.Not(z3.Bool(z3_prefix(location) + direction.value)))

            # TODO: Do I need to add the falses of surrounding nodes?
            other_location = location + direction
            if (
                other_location not in traces
                or traces[other_location] == Trace.OBSTRUCTION
            ):
                continue
            bools.append(
                z3.Not(
                    z3.Bool(
                        z3_prefix(other_location) + opposite_direction(direction).value
                    )
                )
            )  # Might as well

        equations.append(z3.And(*bools))

    return z3.Or(equations)


def hammiltonian_cycle(by_coord: dict[Coord, Trace], size: int):
    equations = []
    for row, col in itertools.product(range(size), repeat=2):
        location = Coord(row=row, col=col)
        if location not in by_coord or by_coord[location] == Trace.OBSTRUCTION:
            continue

        prefix = f"n_{location.row}_{location.col}__"

        if row != 0 or col != 0:
            equations.append(z3.Not(z3.Bool(prefix + "0")))
        else:
            equations.append(z3.Bool(prefix + "0"))

        for i in range(size - 1):
            ors = [z3.Not(z3.Bool(prefix + str(i + 1))), z3.Bool(prefix + str(i))]
            for direction in Direction:
                neighbor = location + direction
                if neighbor in by_coord and by_coord[neighbor] != Trace.OBSTRUCTION:
                    other_node = z3.Bool(f"n_{neighbor.row}_{neighbor.col}__{i}")
                    edge = z3.Bool(z3_prefix(location) + direction.value)
                    edge_counterpart = z3.Bool(
                        z3_prefix(neighbor) + opposite_direction(direction).value
                    )
                    ors.append(z3.And(edge, edge_counterpart, other_node))
            equations.append(z3.Or(*ors))

        equations.append(z3.Bool(prefix + str(size - 1)) == True)

    return equations


def shape_from_directions(north: bool, east: bool, south: bool, west: bool) -> Trace:
    match (north, east, south, west):
        case (True, True, False, False):
            return Trace.NORTH_EAST
        case (True, False, True, False):
            return Trace.NORTH_SOUTH
        case (True, False, False, True):
            return Trace.WEST_NORTH
        case (False, True, True, False):
            return Trace.EAST_SOUTH
        case (False, True, False, True):
            return Trace.WEST_EAST
        case (False, False, True, True):
            return Trace.SOUTH_WEST
        case _:
            raise ValueError


def fill_remaining(
    model: z3.ModelRef, damaged: list[Coord], by_coord: dict[Coord, Trace]
) -> dict[Coord, Trace]:
    new_by_coord = by_coord.copy()
    for location in damaged:
        north = model.eval(z3.Bool(z3_prefix(location) + Direction.NORTH.value))
        east = model.eval(z3.Bool(z3_prefix(location) + Direction.EAST.value))
        south = model.eval(z3.Bool(z3_prefix(location) + Direction.SOUTH.value))
        west = model.eval(z3.Bool(z3_prefix(location) + Direction.WEST.value))
        new_trace = shape_from_directions(
            bool(north), bool(east), bool(south), bool(west)
        )
        new_by_coord[location] = new_trace
    return new_by_coord


def get_neighbors(location: Coord, by_coord: dict[Coord, Trace]) -> tuple[Coord, Coord]:
    n = location + Direction.NORTH
    s = location + Direction.SOUTH
    e = location + Direction.EAST
    w = location + Direction.WEST
    match by_coord[location]:
        case Trace.NORTH_SOUTH:
            return (n, s)
        case Trace.WEST_EAST:
            return (w, e)
        case Trace.NORTH_EAST:
            return (n, e)
        case Trace.EAST_SOUTH:
            return (e, s)
        case Trace.SOUTH_WEST:
            return (s, w)
        case Trace.WEST_NORTH:
            return (w, n)
        case _:
            raise ValueError


def find_cycling(
    by_coord: dict[Coord, Trace], size: int, start: Coord
) -> set[Coord] | None:
    """Returns a set of cycling coords, if they exist"""
    seen = {start}
    to_explore = list(get_neighbors(start, by_coord))
    while to_explore:
        current = to_explore.pop()
        seen.add(current)
        for neighbor in get_neighbors(current, by_coord):
            if neighbor not in seen:
                to_explore.append(neighbor)
    if len(seen) == size:
        return None
    return seen


def find_all_cycling(
    by_coord: dict[Coord, Trace], size: int
) -> list[set[Coord]] | None:
    cycles: list[set[Coord]] = []
    for coord, trace in by_coord.items():
        if trace == Trace.OBSTRUCTION:
            continue
        exists = False
        for cycle in cycles:
            if coord in cycle:
                exists = True
                break
        if exists:
            continue
        if cycle := find_cycling(by_coord, size=size, start=coord):
            cycles.append(cycle)
        else:
            return None

    return cycles


def add_escape_clauses(cycle: set[Coord], by_coord: dict[Coord, Trace]):
    equations = []
    for location in cycle:
        for direction in Direction:
            neighbor = location + direction
            if (
                neighbor in cycle
                or neighbor not in by_coord
                or by_coord[neighbor] == Trace.OBSTRUCTION
            ):
                continue
            current_edge = z3.Bool(z3_prefix(location) + direction.value)
            other_edge = z3.Bool(
                z3_prefix(neighbor) + opposite_direction(direction).value
            )
            equations.append(z3.And(current_edge, other_edge))
    return z3.Or(*equations)


def part_2(puzzle: PuzzleInput) -> Any:
    by_trace, by_coord = parse_puzzle(lines=puzzle.lines)
    by_trace, by_coord = fill_in_puzzle(by_trace, by_coord)
    instructions = []
    for location, trace in by_coord.items():
        match trace:
            case Trace.DAMAGED:
                instructions.append(equation_for_damaged(location, traces=by_coord))
            case Trace.OBSTRUCTION:
                continue
            case _:
                instructions.append(equation_for_known(location, traces=by_coord))

    size = sum(len(s) for s in by_trace.values())
    size -= len(by_trace[Trace.OBSTRUCTION])
    # size = (size // 2) + 1
    # instructions.extend(hammiltonian_cycle(by_coord=by_coord, size=size))

    while True:
        solver = z3.Solver()
        solver.add(instructions)

        assert solver.check() == z3.sat
        model = solver.model()

        latest_by_coord = fill_remaining(
            model=model, damaged=by_trace[Trace.DAMAGED], by_coord=by_coord
        )
        if cycles := find_all_cycling(latest_by_coord, size):
            for cycle in cycles:
                new_equations = add_escape_clauses(
                    cycle=cycle, by_coord=latest_by_coord
                )
            instructions.append(new_equations)
        else:
            by_coord = latest_by_coord
            break

    if puzzle.test:
        pretty_print(len(puzzle.lines), by_coord)

    score = 0
    for loc, trace in by_coord.items():
        score += calc_score(loc, trace)
    return score
