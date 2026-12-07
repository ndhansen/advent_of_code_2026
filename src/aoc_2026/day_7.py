import abc
from typing import Any, NamedTuple, final, override

import z3
from aoc import Coord
from aoc.puzzle import PuzzleInput


class RawBetween(NamedTuple):
    output: str
    first: str
    second: str


class RawDistance(NamedTuple):
    output: str
    distance: Coord
    target: str


class RawLocation(NamedTuple):
    output: str
    location: Coord


type RawInstruction = RawBetween | RawDistance | RawLocation


def parse_instruction(instruction: str) -> RawInstruction:
    if " is at " in instruction:
        output, coord_raw = instruction.split(" is at ", maxsplit=1)
        coord_x, coord_y = coord_raw.split(",", maxsplit=1)
        return RawLocation(
            output=output, location=Coord(row=int(coord_y), col=int(coord_x))
        )
    elif " is between " in instruction:
        output, rest = instruction.split(" is between ", maxsplit=1)
        first, second = rest.split(" and ", maxsplit=1)
        return RawBetween(output=output, first=first, second=second)
    elif " from " in instruction:
        output, rest = instruction.split(" is ", maxsplit=1)
        coord_raw, target = rest.split(" from ", maxsplit=1)
        coord_x, coord_y = coord_raw.split(",", maxsplit=1)
        return RawDistance(
            output=output,
            distance=Coord(row=int(coord_y), col=int(coord_x)),
            target=target,
        )
    raise ValueError


class Node(abc.ABC):
    def __init__(self, name: str) -> None:
        self.name: str = name
        self.cache: Coord | None = None

    def resolve(self) -> Coord:
        if self.cache is not None:
            return self.cache
        return self._resolve()

    @abc.abstractmethod
    def _resolve(self) -> Coord: ...

    @abc.abstractmethod
    def get_children(self) -> list["Node"]: ...

    @abc.abstractmethod
    def partial_resolve(self) -> "Node": ...


@final
class Leaf(Node):
    def __init__(self, name: str, location: Coord) -> None:
        super().__init__(name)
        self.location = location

    @override
    def _resolve(self) -> Coord:
        return self.location

    @override
    def get_children(self) -> list[Node]:
        return []

    @override
    def partial_resolve(self) -> Node:
        return self


@final
class DistanceNode(Node):
    def __init__(self, name: str, distance: Coord, target: Node) -> None:
        super().__init__(name)
        self.distance = distance
        self.target = target

    @override
    def _resolve(self) -> Coord:
        return self.target.resolve() + self.distance

    @override
    def get_children(self) -> list[Node]:
        return [self.target]

    @override
    def partial_resolve(self) -> Node:
        target_resolved = self.target.partial_resolve()
        if isinstance(target_resolved, Leaf):
            self.target = target_resolved
            return Leaf(name=self.name, location=self.resolve())
        return self


@final
class BetweenNode(Node):
    def __init__(self, name: str, first: Node, second: Node) -> None:
        super().__init__(name)
        self.first = first
        self.second = second

    @override
    def _resolve(self) -> Coord:
        first_location = self.first.resolve()
        between = self.second.resolve() - first_location
        halfway = between // 2
        return first_location + halfway

    @override
    def get_children(self) -> list[Node]:
        return [self.first, self.second]

    @override
    def partial_resolve(self) -> Node:
        first_resolved = self.first.partial_resolve()
        if isinstance(first_resolved, Leaf):
            self.first = first_resolved
        second_resolved = self.second.partial_resolve()
        if isinstance(second_resolved, Leaf):
            self.first = second_resolved

        if isinstance(self.first, Leaf) and isinstance(self.second, Leaf):
            return Leaf(name=self.name, location=self.resolve())
        return self


def recursive_parse(start: str, instructions: dict[str, RawInstruction]) -> Node:
    target = instructions[start]
    if isinstance(target, RawLocation):
        return Leaf(target.output, target.location)
    if isinstance(target, RawDistance):
        return DistanceNode(
            target.output,
            target.distance,
            recursive_parse(target.target, instructions=instructions),
        )
    return BetweenNode(
        target.output,
        recursive_parse(target.first, instructions=instructions),
        recursive_parse(target.second, instructions=instructions),
    )


def parse_puzzle(start: str, instructions: list[str]) -> Node:
    raw_instructions: dict[str, RawInstruction] = {}
    for line in instructions:
        instruction = parse_instruction(line)
        raw_instructions[instruction.output] = instruction

    start_node = recursive_parse(start, raw_instructions)
    return start_node


def part_1(puzzle: PuzzleInput) -> Any:
    shovel_node = parse_puzzle(start="SHOVEL", instructions=puzzle.lines)
    coord = shovel_node.resolve()
    return f"{coord.col},{coord.row}"


def build_equation_from_raw(instructions: list[RawInstruction]):
    equations = []
    for instruction in instructions:
        x = z3.Real(instruction.output + "_x")
        y = z3.Real(instruction.output + "_y")
        if isinstance(instruction, RawLocation):
            equations.append(x == instruction.location.col)
            equations.append(y == instruction.location.row)
        elif isinstance(instruction, RawDistance):
            target_x = z3.Real(instruction.target + "_x")
            target_y = z3.Real(instruction.target + "_y")
            equations.append(x == instruction.distance.col + target_x)
            equations.append(y == instruction.distance.row + target_y)
        else:
            first_x = z3.Real(instruction.first + "_x")
            first_y = z3.Real(instruction.first + "_y")
            second_x = z3.Real(instruction.second + "_x")
            second_y = z3.Real(instruction.second + "_y")
            equations.append(x == first_x + ((second_x - first_x) / z3.RealVal("2.0")))
            equations.append(y == first_y + ((second_y - first_y) / z3.RealVal("2.0")))
    return equations


def solution_from_instructions(lines: list[str]) -> str:
    raw_instructions: list[RawInstruction] = []
    for line in lines:
        instruction = parse_instruction(line)
        raw_instructions.append(instruction)
    equations = build_equation_from_raw(instructions=raw_instructions)
    solver = z3.Solver()
    solver.add(*equations)
    assert solver.check() == z3.sat
    model = solver.model()
    x_val = model.eval(z3.Real("X_x"))
    y_val = model.eval(z3.Real("X_y"))
    return f"{x_val},{y_val}"


def part_2(puzzle: PuzzleInput) -> Any:
    X = solution_from_instructions(puzzle.lines)
    return X


# 6846
