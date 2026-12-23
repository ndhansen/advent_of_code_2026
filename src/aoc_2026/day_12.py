import enum
import itertools
from collections import defaultdict, deque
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
type RawExits = dict[str, dict[Direction, dict[Direction, int]]]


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


def parse_room_name(raw: str) -> str:
    _, name = raw.strip().split(" ", maxsplit=1)
    name = name.strip(":")
    name = name.strip('"')
    return name


def parse_puzzle(lines: str) -> tuple[dict[str, RoomMap], dict[str, RoomRecurse]]:
    maps: dict[str, RoomMap] = {}
    recurse_maps: dict[str, RoomRecurse] = {}
    rooms = lines.split("\n\n\n")
    for room in rooms:
        name_raw, recurse_raw, map_raw = room.split("\n\n", maxsplit=2)
        name = parse_room_name(name_raw)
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


def compute_all_exits(room_maps: dict[str, RoomMap], size: int) -> RawExits:
    all_exits: RawExits = {}
    for room, room_map in room_maps.items():
        all_exits[room] = {}
        for direction in Direction:
            all_exits[room][direction] = {}

        exits = compute_exits(room_map, size)
        for start, end, steps in exits:
            all_exits[room][start][end] = steps
    return all_exits


type LayerIndex = int
type RoomName = str
type Steps = int
type Layer = dict[LayerIndex, dict[RoomName, list[tuple[Coord, Coord, Steps]]]]


def compute_base_layer(
    rooms: dict[RoomName, RoomRecurse],
    base_exits: RawExits,
    size: int,
) -> dict[RoomName, list[tuple[Coord, Coord, Steps]]]:
    baselayer: dict[RoomName, list[tuple[Coord, Coord, Steps]]] = defaultdict(list)

    edges: list[tuple[Coord, Direction]] = []
    for row in range(size):
        edges.append((Coord(row=row, col=0), Direction.WEST))
        edges.append((Coord(row=row, col=size - 1), Direction.EAST))
    for col in range(1, size - 1):
        edges.append((Coord(row=0, col=col), Direction.NORTH))
        edges.append((Coord(row=size - 1, col=col), Direction.SOUTH))

    for room_name, recurse_map in rooms.items():
        for edge, direction in edges:
            seen: set[tuple[Coord, Direction]] = set()
            neighbors: deque[tuple[Coord, Direction, Steps]] = deque(
                [(edge, direction, 0)]
            )
            targets = set(edges) - {edge}
            while neighbors:
                current_coord, current_direction, current_cost = neighbors.popleft()
                seen.add((current_coord, current_direction))
                current_room = recurse_map[current_coord]
                for exit_direction, cost in base_exits[current_room][
                    current_direction
                ].items():
                    if (current_coord, exit_direction) in seen:
                        continue
                    if (current_coord, exit_direction) in targets:
                        baselayer[room_name].append(
                            (edge, current_coord, current_cost + cost)
                        )
                        baselayer[room_name].append(
                            (current_coord, edge, current_cost + cost)
                        )
                        seen.add((current_coord, exit_direction))
                        continue
                    seen.add((current_coord, exit_direction))
                    neighbors.append(
                        (
                            current_coord + exit_direction,
                            exit_direction.opposite(),
                            current_cost + cost,
                        )
                    )
    return baselayer


def compute_recursive_exits(
    target: str,
    room_maps: dict[str, RoomMap],
    recursive_map: dict[str, RoomRecurse],
    size: int,
) -> list[tuple[Coord, Coord, Steps]]: ...


def part_1(puzzle: PuzzleInput) -> Any:
    room_maps, recursive_maps = parse_puzzle(puzzle.raw)
    size = 5 if puzzle.test else 19
    exits = compute_all_exits(room_maps=room_maps, size=size)
    base_layer = compute_base_layer(rooms=recursive_maps, base_exits=exits, size=size)
    # TODO: A path from left to right should exist with cost 40
    return 0


def part_2(puzzle: PuzzleInput) -> Any:
    return "Merry Christmas"
