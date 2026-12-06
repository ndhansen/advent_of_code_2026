import itertools
import math
from collections import defaultdict
from typing import Any

from aoc import Coord, bfs
from aoc.puzzle import PuzzleInput


def parse_input(puzzle: PuzzleInput) -> dict[int, set[int]]:
    wiring: dict[int, set[int]] = defaultdict(set)
    for line in puzzle.lines:
        source, remaining = line.split("-")
        for destination in remaining.split(","):
            wiring[int(source)].add(int(destination))
            wiring[int(destination)].add(int(source))
    return wiring


def part_1(puzzle: PuzzleInput) -> Any:
    wiring = parse_input(puzzle)
    size = int(math.sqrt(len(wiring)))
    # Find two opposite edges
    corners = []
    for wire, connected in wiring.items():
        if len(connected) == 2:
            corners.append(wire)
    distances: dict[tuple[int, int], list[int]] = {}
    longest_distance = 0
    for source, dest in itertools.combinations(corners, 2):
        paths, dist = bfs.breadth_first_search(start=source, goal=dest, paths=wiring)
        longest_distance = max(longest_distance, dist)
        distances[(source, dest)] = paths

    edge_pairs = []
    for (first, second), path in distances.items():
        if len(path) - 1 != longest_distance:
            edge_pairs.append((first, second))

    # Get two unique edges
    first_pair = edge_pairs[0]
    second_pair = None
    for edge in edge_pairs:
        if first_pair[0] not in edge and first_pair[1] not in edge:
            second_pair = edge
            break
    if second_pair is None:
        raise ValueError

    midpoint_1 = distances[first_pair][size // 2]
    midpoint_2 = distances[second_pair][size // 2]

    path, _ = bfs.breadth_first_search(start=midpoint_1, goal=midpoint_2, paths=wiring)
    return path[size // 2]


def part_2(puzzle: PuzzleInput) -> Any:
    wiring = parse_input(puzzle)
    corners: list[int] = []
    for wire, connected in wiring.items():
        if len(connected) == 2:
            corners.append(wire)
    distances: dict[tuple[int, int], list[int]] = {}
    longest_distance = 0
    for source, dest in itertools.combinations(corners, 2):
        paths, dist = bfs.breadth_first_search(start=source, goal=dest, paths=wiring)
        longest_distance = max(longest_distance, dist)
        distances[(source, dest)] = paths

    edge_connections: dict[int, set[int]] = defaultdict(set)
    for (first, second), path in distances.items():
        if len(path) - 1 != longest_distance:
            edge_connections[first].add(second)
            edge_connections[second].add(first)

    max_dist = math.inf
    top_left_corner = corners[0]
    for corner in corners:
        _, dist = bfs.breadth_first_search(start=corner, goal=2, paths=wiring)
        if dist < max_dist:
            max_dist = dist
            top_left_corner = corner

    max_dist = math.inf
    top_right_corner = None
    for corner in edge_connections[top_left_corner]:
        _, dist = bfs.breadth_first_search(start=corner, goal=3, paths=wiring)
        if dist < max_dist:
            max_dist = dist
            top_right_corner = corner
    if top_right_corner is None:
        raise ValueError

    bottom_left_corner = next(
        iter(edge_connections[top_left_corner] - {top_right_corner})
    )
    bottom_right_corner = next(
        iter(edge_connections[top_right_corner] - {top_left_corner})
    )

    print(f"tl: {top_left_corner}")
    print(f"tr: {top_right_corner}")
    print(f"bl: {bottom_left_corner}")
    print(f"br: {bottom_right_corner}")

    bl_to_tl, _ = bfs.breadth_first_search(
        start=bottom_left_corner, goal=top_left_corner, paths=wiring
    )
    br_to_tr, _ = bfs.breadth_first_search(
        start=bottom_right_corner, goal=top_right_corner, paths=wiring
    )

    relative_coords: dict[int, Coord] = {}
    matrix: list[list[int]] = []
    for y, (left, right) in enumerate(zip(bl_to_tl, br_to_tr)):
        path, _ = bfs.breadth_first_search(start=left, goal=right, paths=wiring)
        matrix.append(path)
        for x, point in enumerate(path):
            relative_coords[point] = Coord(row=y, col=x)

    coord_diff = Coord(row=59, col=29) - relative_coords[2]
    solution = relative_coords[2026] + coord_diff

    return f"{solution.col},{solution.row}"


# 1409, did ok.
