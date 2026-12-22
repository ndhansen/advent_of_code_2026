import enum
import itertools
from collections.abc import Iterator, Mapping
from typing import Any, override

from aoc import Coord, Direction
from aoc.a_star import Cost, Heuristic, Neighbors, a_star
from aoc.exceptions import UnsolveableError
from aoc.puzzle import PuzzleInput


class Tile(enum.Enum):
    FLOOR = enum.auto()
    WALL = enum.auto()


type RoomMap = dict[Coord, Tile]
type RoomRecurse = dict[Coord, str]


def parse_recursive(lines: list[str]) -> RoomRecurse:
    recursive_map: RoomRecurse = {}
    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            coord = Coord(row=row, col=col)
            recursive_map[coord] = char
    return recursive_map


def parse_room_map(lines: list[str]) -> RoomMap:
    room_map: RoomMap = {}
    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            coord = Coord(row=row, col=col)
            match char:
                case "#":
                    room_map[coord] = Tile.WALL
                case ".":
                    room_map[coord] = Tile.FLOOR
                case _:
                    raise ValueError
    return room_map


def parse_puzzle(lines: str) -> tuple[dict[str, RoomMap], dict[str, RoomRecurse]]:
    maps: dict[str, RoomMap] = {}
    recurse_maps: dict[str, RoomRecurse] = {}
    rooms = lines.split("\n\n\n")
    for room in rooms:
        name_raw, recurse_raw, map_raw = room.split("\n\n", maxsplit=2)
        name = name_raw.strip()
        recurse_map = parse_recursive(recurse_raw.splitlines())
        room_map = parse_room_map(map_raw.splitlines())
        recurse_maps[name] = recurse_map
        maps[name] = room_map
    return maps, recurse_maps


class MazeHeuristic(Heuristic[Coord]):
    @override
    def __call__(self, current: Coord, target: Coord) -> float:
        row_diff = abs((current - target).row)
        col_diff = abs((current - target).col)
        return float(row_diff + col_diff)


class MazeNeighbors(Neighbors[Coord]):
    def __init__(self, maze: RoomMap) -> None:
        self.maze: RoomMap = maze

    @override
    def __call__(self, current: Coord, paths: Mapping[Coord, Coord]) -> Iterator[Coord]:
        for potential_neighbor in [
            Coord(-1, 0),
            Coord(1, 0),
            Coord(0, -1),
            Coord(0, 1),
        ]:
            neighbor = current + potential_neighbor
            if neighbor in self.maze and self.maze[neighbor] == Tile.FLOOR:
                yield neighbor


class MazeCost(Cost[Coord]):
    @override
    def __call__(
        self, paths: Mapping[Coord, Coord], current: Coord, last: Coord
    ) -> float:
        return 1


def compute_exits(
    room_map: RoomMap, size: int
) -> list[tuple[Direction, Direction, int]]:
    entrypoint = ((size + 1) // 2) - 1
    points = [
        (Coord(row=0, col=entrypoint), Direction.NORTH),
        (Coord(row=entrypoint, col=0), Direction.WEST),
        (Coord(row=entrypoint, col=size - 1), Direction.EAST),
        (Coord(row=size - 1, col=entrypoint), Direction.SOUTH),
    ]
    cost_func = MazeCost()
    heuristic = MazeHeuristic()
    neighbor_func = MazeNeighbors(room_map)
    paths: list[tuple[Direction, Direction, int]] = []
    for start, end in itertools.combinations(points, 2):
        start_point, start_direction = start
        end_point, end_direction = end
        try:
            _, cost = a_star(
                start=start_point,
                goal=end_point,
                heuristic=heuristic,
                cost_func=cost_func,
                next_func=neighbor_func,
            )
        except UnsolveableError:
            continue
        paths.append((start_direction, end_direction, int(cost)))
        paths.append((end_direction, start_direction, int(cost)))

    return paths


def compute_all_exits(
    room_maps: dict[str, RoomMap], size: int
) -> dict[str, dict[Direction, dict[Direction, int]]]:
    all_exits: dict[str, dict[Direction, dict[Direction, int]]] = {}
    for room, room_map in room_maps.items():
        exits = compute_exits(room_map, size)
        for start, end, steps in exits:
            if room not in all_exits:
                all_exits[room] = {}
            if start not in all_exits[room]:
                all_exits[room][start] = {}
            all_exits[room][start][end] = steps
    return all_exits


def part_1(puzzle: PuzzleInput) -> Any:
    return 0


def part_2(puzzle: PuzzleInput) -> Any:
    return "Merry Christmas"
