import math
from typing import Any, NamedTuple

from aoc.puzzle import PuzzleInput


class PasswordParams(NamedTuple):
    seed: str
    start: int
    length: int


def parse_puzzle(lines: list[str]) -> PasswordParams:
    seed = lines[0].split(": ")[1]
    start = int(lines[1].split(": ")[1])
    length = int(lines[2].split(": ")[1])
    return PasswordParams(seed=seed, length=length, start=start)


def part_1(puzzle: PuzzleInput) -> Any:
    params = parse_puzzle(puzzle.lines)
    current = params.seed
    step = 1
    while len(current) < params.length + params.start:
        next_part = current[step - 1 : (step + step) - 1]
        next_text = "".join(reversed(next_part))
        current += next_text
        if puzzle.test:
            print(
                f"{current}, {step - 1}:{(step + step) - 1}: {next_text}, total-seedlen: {len(current) - len(params.seed)}"
            )
        step += 1

    return current[params.start - 1 : (params.start + params.length) - 1]


def get_by_position(seed: str, position: int) -> str:
    # Given a position, which character in the original word does it reference?
    # First, which step produced that character?
    # Second, which character was at that step?
    # Repeat until we know the answer???
    #
    # position len(seed) to len(seed) was produced by 0 (step 1)
    # position len(seed)+1 to len(seed)+2 was produced by 1 (step 2)
    # position len(seed)+3 to len(seed)+5 was produced by 2 (step 3)
    # position len(seed)+6 to len(seed)+9 was produced by 3 (step 4)
    # position len(seed)+9 to len(seed)+13 was produced by 4 (step 5)
    #
    # To calculate the length of the password at a given iteration:
    # len(seed) + ((it+2) / 2) * (it+1) == total_len
    #
    # To calculate the iteration at some length:
    # ((it+2) * (it+1))  == (total_len - len(seed)) * 2
    # it**2 + 3it + 2  == (total_len - len(seed)) * 2
    # it**2 + 3it  == ((total_len - len(seed)) * 2) - 2
    # it**2 + 3it - (((total_len - len(seed)) * 2) - 2) == 0
    # Quadratic formula:
    # (-3 + math.sqrt(9 - 4 * (-(((total_len - len(seed)) * 2) - 2)))) / 2
    new_position = position
    while new_position >= len(seed):
        rel_position = (
            -3 + math.sqrt(9 - 4 * (-(((new_position - len(seed)) * 2) - 2)))
        ) / 2
        iteration = math.floor(rel_position + 1)  # 0-indexed
        # Calculate the element of the iteration:
        inter_position = round(
            ((rel_position + 1) - iteration) * int(iteration + 1)
        )  # 0-indexed
        new_inter_position = int(iteration) - int(inter_position)
        new_position = int(iteration) + new_inter_position
    # if the iteration + inter_position is smaller than the seed length, we found the original number
    return seed[new_position]


def part_2(puzzle: PuzzleInput) -> Any:
    original_params = parse_puzzle(puzzle.lines)
    params = PasswordParams(
        seed=original_params.seed,
        start=100000000000000 + original_params.start,
        length=original_params.length,
    )
    current = ""
    for i in range(
        (params.start - 1),
        (params.start - 1) + params.length,
    ):
        current += get_by_position(params.seed, i)
    # Given a position, which character in the original word does it reference?
    # First, which step produced that character?
    # Second, which character was at that step?
    # Repeat until we know the answer???
    return current


# 2431, had to stop partway though to go to a class and solved it on the tube lmao
