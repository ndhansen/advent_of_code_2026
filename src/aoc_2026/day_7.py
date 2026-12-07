import abc
from typing import Any, NamedTuple, final, override

import graphviz
from aoc import Coord
from aoc.a_star import defaultdict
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
    def __init__(self) -> None:
        self.cache: Coord | None = None

    def resolve(self) -> Coord:
        if self.cache is not None:
            return self.cache
        return self._resolve()

    @abc.abstractmethod
    def _resolve(self) -> Coord: ...


@final
class Leaf(Node):
    def __init__(self, name: str, location: Coord) -> None:
        super().__init__()
        self.name = name
        self.location = location

    @override
    def _resolve(self) -> Coord:
        return self.location


@final
class DistanceNode(Node):
    def __init__(self, name: str, distance: Coord, target: Node) -> None:
        super().__init__()
        self.name = name
        self.distance = distance
        self.target = target

    @override
    def _resolve(self) -> Coord:
        return self.target.resolve() + self.distance


@final
class BetweenNode(Node):
    def __init__(self, name: str, first: Node, second: Node) -> None:
        super().__init__()
        self.name = name
        self.first = first
        self.second = second

    @override
    def _resolve(self) -> Coord:
        first_location = self.first.resolve()
        between = self.second.resolve() - first_location
        halfway = between // 2
        return first_location + halfway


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


@final
class BeyondNode(Node):
    def __init__(self, name: str, og_target: Node, other: Node) -> None:
        super().__init__()
        self.name = name
        self.og_target = og_target
        self.other = other

    @override
    def _resolve(self) -> Coord:
        og_target_coord = self.og_target.resolve()
        other_coord = self.other.resolve()
        target_vec = og_target_coord - other_coord
        return og_target_coord + target_vec


def recursive_parse_2(
    start: str, instructions: dict[str, list[RawInstruction]]
) -> Node:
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


def node_parse(target: RawInstruction, existing: dict[str, Leaf]) -> Leaf:
    if isinstance(target, RawLocation):
        return Leaf(target.output, target.location)
    if isinstance(target, RawDistance):
        return Leaf(
            name=target.output,
            location=existing[target.target].resolve() + target.distance,
        )

    between = BetweenNode(
        target.output, existing[target.first], existing[target.second]
    )
    return Leaf(target.output, location=between.resolve())


def parse_puzzle_2(start: str, instructions: list[str]) -> Node:
    raw_instructions: dict[str, list[RawInstruction]] = defaultdict(list)
    for line in instructions:
        instruction = parse_instruction(line)
        raw_instructions[instruction.output].append(instruction)

    missing: list[RawInstruction] = []
    known: list[RawInstruction] = []
    for instruction_list in raw_instructions.values():
        for instruction in instruction_list:
            if (
                isinstance(instruction, RawBetween)
                and (
                    instruction.first not in instructions
                    or instruction.second not in instructions
                )
            ) or (
                isinstance(instruction, RawDistance)
                and (instruction.target not in instructions)
            ):
                missing.append(instruction)
            else:
                known.append(instruction)

    known_locations: dict[str, Leaf] = {}
    while len(known) > 0:
        current = known.pop(0)
        if (
            isinstance(current, RawLocation)
            or (isinstance(current, RawDistance) and current.target in known_locations)
            or (
                isinstance(current, RawBetween)
                and current.first in known_locations
                and current.second in known_locations
            )
        ):
            known_locations[current.output] = node_parse(current, known_locations)
        else:
            known.append(current)

    while len(missing) > 0:
        current = missing.pop(0)
        if (
            isinstance(current, RawBetween)
            and current.first in known_locations
            and current.output in known_locations
        ):
            known_locations[current.second] = Leaf(
                current.second,
                BeyondNode(
                    name="",
                    og_target=known_locations[current.output],
                    other=known_locations[current.first],
                ).resolve(),
            )
        elif (
            isinstance(current, RawBetween)
            and current.second in known_locations
            and current.output in known_locations
        ):
            known_locations[current.first] = Leaf(
                current.first,
                BeyondNode(
                    name="",
                    og_target=known_locations[current.output],
                    other=known_locations[current.second],
                ).resolve(),
            )
        elif (
            isinstance(current, RawBetween)
            and current.first in known_locations
            and current.second in known_locations
        ):
            known_locations[current.output] = Leaf(
                current.output,
                BetweenNode(
                    name="",
                    first=known_locations[current.first],
                    second=known_locations[current.second],
                ).resolve(),
            )
        elif isinstance(current, RawDistance) and current.output in known_locations:
            known_locations[current.target] = Leaf(
                name=current.target,
                location=known_locations[current.output].resolve() - current.distance,
            )
        elif isinstance(current, RawDistance) and current.target in known_locations:
            known_locations[current.output] = Leaf(
                name=current.output,
                location=known_locations[current.target].resolve() + current.distance,
            )
        else:
            missing.append(current)

        if len(missing) == 532:
            known_locs_debug = set(known_locations.keys())
            missing_debug: set[str] = set()
            missing_debug_dict: dict[str, list[RawInstruction]] = defaultdict(list)
            for m in missing:
                if isinstance(m, RawBetween):
                    missing_debug.add(m.output)
                    missing_debug_dict[m.output].append(m)
                    missing_debug.add(m.first)
                    missing_debug_dict[m.first].append(m)
                    missing_debug.add(m.second)
                    missing_debug_dict[m.second].append(m)
                elif isinstance(m, RawDistance):
                    missing_debug.add(m.output)
                    missing_debug_dict[m.output].append(m)
                    missing_debug.add(m.target)
                    missing_debug_dict[m.target].append(m)
            import pudb

            pudb.set_trace()

    start_node = recursive_parse_2(start, raw_instructions)
    return start_node


def recursive_parse_3(
    start: str, instructions: dict[str, list[RawInstruction]]
) -> Node:
    available = instructions[start]
    if (
        len(list(i for i in available if i.output == start)) == 0 and len(available) > 1
    ) or len(available) == 0:
        import pudb

        pudb.set_trace()
        raise ValueError

    instruction = available[0]
    for i in available:
        if i.output == start:
            instruction = i
            break

    if isinstance(instruction, RawLocation):
        return Leaf(name=instruction.output, location=instruction.location)
    if isinstance(instruction, RawDistance) and instruction.output == start:
        target = recursive_parse_3(instruction.target, instructions)
        return DistanceNode(
            name=instruction.output,
            distance=instruction.distance,
            target=target,
        )
    if isinstance(instruction, RawDistance) and instruction.target == start:
        target = recursive_parse_3(instruction.output, instructions)
        return DistanceNode(
            name=instruction.target,
            distance=-instruction.distance,
            target=target,
        )
    if isinstance(instruction, RawBetween) and instruction.output == start:
        first = recursive_parse_3(start=instruction.first, instructions=instructions)
        second = recursive_parse_3(start=instruction.second, instructions=instructions)
        return BetweenNode(
            name=instruction.output,
            first=first,
            second=second,
        )
    if isinstance(instruction, RawBetween) and instruction.first == start:
        og_target = recursive_parse_3(
            start=instruction.output, instructions=instructions
        )
        other = recursive_parse_3(start=instruction.second, instructions=instructions)
        return BeyondNode(
            name=instruction.first,
            og_target=og_target,
            other=other,
        )
    if isinstance(instruction, RawBetween) and instruction.second == start:
        og_target = recursive_parse_3(
            start=instruction.output, instructions=instructions
        )
        other = recursive_parse_3(start=instruction.first, instructions=instructions)
        return BeyondNode(
            name=instruction.second,
            og_target=og_target,
            other=other,
        )

    raise ValueError


def parse_puzzle_3(start: str, instructions: list[str]) -> Node:
    raw_instructions: dict[str, list[RawInstruction]] = defaultdict(list)
    occurrences: dict[str, int] = defaultdict(int)
    for line in instructions:
        instruction = parse_instruction(line)
        occurrences[instruction.output] += 1
        raw_instructions[instruction.output].append(instruction)
        if isinstance(instruction, RawBetween):
            raw_instructions[instruction.first].append(instruction)
            raw_instructions[instruction.second].append(instruction)
            occurrences[instruction.first] += 1
            occurrences[instruction.second] += 1
        if isinstance(instruction, RawDistance):
            raw_instructions[instruction.target].append(instruction)
            occurrences[instruction.target] += 1

    # Drop instructions that are unresolveable
    for instruction, count in occurrences.items():
        if count == 1 and instruction != "X":
            print(f"Dropping {instruction}")
            i = raw_instructions[instruction][0]
            if isinstance(i, RawBetween):
                raw_instructions[i.output].remove(i)
                raw_instructions[i.first].remove(i)
                raw_instructions[i.second].remove(i)
            elif isinstance(i, RawDistance):
                raw_instructions[i.output].remove(i)
                raw_instructions[i.target].remove(i)
            else:
                raw_instructions[i.output].remove(i)

    # Replace instructions that are pointless
    to_remove: list[RawBetween] = []
    for name, instruction_list in raw_instructions.items():
        potential: list[RawBetween] = []
        for i in instruction_list:
            if isinstance(i, RawBetween) and name == i.output:
                potential.append(i)
        if len(potential) < 2:
            continue
        occurrences: dict[str, int] = defaultdict(int)
        for i in potential:
            occurrences[i.first] += 1
            occurrences[i.second] += 1
        if max(occurrences.values()) == 1:
            continue

        if sum(occurrences.values()) != 4:
            import pudb

            pudb.set_trace()
            print("Got complicated")
        else:
            remaining: list[str] = []
            too_large = ""
            for o, c in occurrences.items():
                if c == 1:
                    remaining.append(o)
                else:
                    too_large = o
            assert len(remaining) == 2
            new_instruction = RawBetween(
                output=name, first=remaining[0], second=remaining[1]
            )
            raw_instructions[name] = [new_instruction]
            raw_instructions[remaining[0]] = [new_instruction]
            raw_instructions[remaining[1]] = [new_instruction]
            if too_large == "":
                raise ValueError
            to_remove.extend(potential)

    for i in to_remove:
        if i in raw_instructions[i.output]:
            raw_instructions[i.output].remove(i)
        if i in raw_instructions[i.first]:
            raw_instructions[i.first].remove(i)
        if i in raw_instructions[i.second]:
            raw_instructions[i.second].remove(i)

    dot = graphviz.Digraph("nodes")
    for name, instruction_list in raw_instructions.items():
        if len(instruction_list) > 1:
            print(instruction_list)
        for instruction in instruction_list:
            dot.node(instruction.output, instruction.output)
            if isinstance(instruction, RawBetween):
                dot.node(instruction.first, instruction.first)
                dot.node(instruction.second, instruction.second)
                dot.edge(instruction.first, instruction.output)
                dot.edge(instruction.second, instruction.output)
            if isinstance(instruction, RawDistance):
                dot.node(instruction.target, instruction.target)
                dot.edge(instruction.target, instruction.output)
    print(dot.source)

    return recursive_parse_3(start=start, instructions=raw_instructions)


def part_2(puzzle: PuzzleInput) -> Any:
    X = parse_puzzle_3(start="X", instructions=puzzle.lines)
    coord = X.resolve()
    return f"{coord.col},{coord.row}"
