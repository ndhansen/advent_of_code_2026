import abc
from typing import Any, override

from aoc.puzzle import PuzzleInput


class Button(abc.ABC):
    @abc.abstractmethod
    def press(self, value: int) -> int: ...


class OctalButton(Button):
    @override
    def press(self, value: int) -> int:
        return int(oct(value).split("o")[1])


class BackspaceButton(Button):
    @override
    def press(self, value: int) -> int:
        return value // 10


class AppendButton(Button):
    def __init__(self, value: int) -> None:
        self._value: int = value

    @override
    def press(self, value: int) -> int:
        return value * 10 + self._value


class DivButton(Button):
    def __init__(self, value: int) -> None:
        self._value: int = value

    @override
    def press(self, value: int) -> int:
        return value // self._value


class MultButton(Button):
    def __init__(self, value: int) -> None:
        self._value: int = value

    @override
    def press(self, value: int) -> int:
        return value * self._value


class SwapButton(Button):
    def __init__(self, old: int, new: int) -> None:
        self._old: int = old
        self._new: int = new

    @override
    def press(self, value: int) -> int:
        return int(str(value).replace(str(self._old), str(self._new)))


def parse_input(line: str) -> list[Button]:
    buttons: list[Button] = []
    for button in line.split(" "):
        if button == "[bksp]":
            buttons.append(BackspaceButton())
        elif button == "[oct]":
            buttons.append(OctalButton())
        elif button.startswith("[/"):
            buttons.append(DivButton(int(button[2])))
        elif button.startswith("[*"):
            buttons.append(MultButton(value=int(button[2])))
        elif "->" in button:
            buttons.append(SwapButton(int(button[1]), int(button[4])))
        elif len(button) == 3:
            buttons.append(AppendButton(int(button[1])))
        else:
            raise ValueError
    return buttons


def part_1(puzzle: PuzzleInput) -> Any:
    buttons = parse_input(puzzle.lines[0])
    possible_nums: set[int] = {0}
    for _ in range(3):
        for num in possible_nums.copy():
            for button in buttons:
                possible_nums.add(button.press(num))
    return sum(possible_nums)


def part_2(puzzle: PuzzleInput) -> Any:
    buttons = parse_input(puzzle.lines[0])
    possible_nums: set[int] = {0}
    while True:
        previous_len = len(possible_nums)
        for num in possible_nums.copy():
            for button in buttons:
                new_num = button.press(num)
                if new_num < 10000:
                    possible_nums.add(new_num)
        if len(possible_nums) == previous_len:
            break
    return sum(possible_nums)


# 751. Could have been faster if I had hardcoded the buttons, but w/e I'm happy
# with that.
