import abc


class Instruction(metaclass=abc.ABCMeta):

    @classmethod
    def from_line(cls, line: list[str]):

        if line[2] == 'at':
            x, y = line[3].split(',')
            return AtInstruction(line[0], int(x), int(y))
        if line[2] == 'between':
            return BetweenInstruction(line[0], line[3], line[5])
        dx, dy = line[2].split(',')
        dx = int(dx)
        dy = int(dy)
        return FromInstruction(line[0], line[4], dx, dy)

    @abc.abstractmethod
    def read(self, coordinates: dict[str, tuple[int, int]]) -> bool:
        pass

    @abc.abstractmethod
    def waypoints(self) -> set[str]:
        pass

    @abc.abstractmethod
    def solve_for(self, waypoint: str):
        pass


class AtInstruction(Instruction):
    def __init__(self, waypoint: str, x: int, y: int):
        self.waypoint = waypoint
        self.x = x
        self.y = y

    def read(self, coordinates: dict[str, tuple[int, int]]) -> bool:
        coordinates[self.waypoint] = self.x, self.y
        return True

    def waypoints(self) -> set[str]:
        return {self.waypoint}

    def solve_for(self, waypoint: str):
        raise NotImplementedError

    def __str__(self):
        return f'{self.waypoint} at {self.x}, {self.y}'


class FromInstruction(Instruction):
    def __init__(self, a: str, b: str, dx: int, dy: int):
        # a = b + (dx,dy)
        self.a = a
        self.b = b
        self.dx = dx
        self.dy = dy

    def read(self, coordinates: dict[str, tuple[int, int]]) -> bool:
        if self.a in coordinates:
            if self.b in coordinates:
                return True
            x, y = coordinates[self.a]
            coordinates[self.b] = x-self.dx, y-self.dy
            return True
        if self.b in coordinates:
            x, y = coordinates[self.b]
            coordinates[self.a] = x + self.dx, y + self.dy
            return True
        return False

    def waypoints(self) -> set[str]:
        return {self.a, self.b}

    def solve_for(self, waypoint: str) -> tuple[str, int, int]:
        if waypoint == self.a:
            return self.b, self.dx, self.dy
        return self.a, -self.dx, -self.dy

    def __str__(self):
        return f'{self.a} is {self.dx}, {self.dy} from {self.b}'


class BetweenInstruction(Instruction):
    def __init__(self, a: str, x: str, y: str):
        self.a = a
        self.x = x
        self.y = y

    def read(self, coordinates: dict[str, tuple[int, int]]) -> bool:
        if self.x in coordinates and self.y in coordinates:
            if self.a in coordinates:
                return True
            x0, y0 = coordinates[self.x]
            x1, y1 = coordinates[self.y]
            coordinates[self.a] = (x0+x1) // 2, (y0+y1)//2
            return True

        if self.a not in coordinates:
            return False
        if self.x in coordinates:
            target = self.y
            other = self.x
        elif self.y in coordinates:
            target = self.x
            other = self.y
        else:
            return False

        # a is between target and other, so
        x0, y0 = coordinates[self.a]
        x1, y1 = coordinates[other]
        dx, dy = x0-x1, y0-y1
        coordinates[target] = x0+dx, y0+dy
        return True

    def waypoints(self) -> set[str]:
        return {self.a, self.x, self.y}

    def solve_for(self, waypoint: str) -> tuple[tuple[float, str], tuple[float, str]]:
        # If this function returns (c, 'x'), (d, 'y'), then
        # waypoint = c*'x' + d*'y'

        # 2A = X + Y
        if waypoint == self.a:
            return (1/2, self.x), (1/2, self.y)
        if waypoint == self.x:
            return (2, self.a), (-1, self.y)
        return (2, self.a), (-1, self.x)

    def __str__(self):
        return f'{self.a} between {self.x} and {self.y}'


def find_instruction(anchor: str,
                     instructions: list[Instruction]) -> Instruction:
    for instruction in instructions:
        if anchor not in instruction.waypoints():
            continue

        instructions.remove(instruction)
        return instruction

    raise ValueError

def substitute(anchor: str,
               instructions: list[Instruction],
               waypoints: list[str],
               combination: list[int],
               coordinates: dict[str, tuple[int, int]],
               offset: list[int]
               ) -> None:

    anchor_index = waypoints.index(anchor)
    c = combination[anchor_index]
    if c == 0:
        return

    instruction = find_instruction(anchor, instructions)

    if isinstance(instruction, AtInstruction):
        coordinates[anchor] = instruction.x, instruction.y
        return

    if isinstance(instruction, FromInstruction):
        other, dx, dy = instruction.solve_for(anchor)
        offset[0] += c*dx
        offset[1] += c*dy
        combination[waypoints.index(other)] += c
        combination[anchor_index] = 0
        substitute(other, instructions, waypoints, combination, coordinates, offset)
        return

    subst = []
    for d, other in instruction.solve_for(anchor):
        combination[waypoints.index(other)] += c*d
        subst.append(other)

    combination[anchor_index] = 0

    for other in subst:
        substitute(other, instructions, waypoints, combination, coordinates, offset)


# GQJ is -50,+312 from QM
# GQJ is +103,+37 from GQ

def solve(text: str, part_a) -> tuple[int, int]:
    instructions = []
    for line in text.split('\n'):
        instructions.append(Instruction.from_line(line.split(' ')))

    target = 'SHOVEL' if part_a else 'X'

    waypoints = []
    for instruction in instructions:
        for waypoint in instruction.waypoints():
            waypoints.append(waypoint)
    # We remove all waypoints that only appear in one instruction (except for target)
    singles = set()
    for waypoint in set(waypoints):
        if waypoint == target:
            continue

        l = waypoints.count(waypoint)
        if l == 1:
            singles.add(waypoint)

    for instruction in instructions[::]:
        if instruction.waypoints().intersection(singles):
            instructions.remove(instruction)

    # Now every waypoint (except for target) appears in exactly 2 instructions.
    waypoints = list(set(waypoints).difference(singles))
    combination = [1 if waypoint == target else 0 for waypoint in waypoints]
    coordinates = {}
    offset = [0, 0]
    substitute(target, instructions, waypoints, combination, coordinates, offset)

    x, y = offset
    for l, waypoint in zip(combination, waypoints):
        if l == 0:
            continue
        wx, wy = coordinates[waypoint]
        x += l*wx
        y += l*wy

    return x, y


def run(title: str, filename: str, part_a: bool, expected: tuple[int, int] | None) -> None:
    with open(filename, 'r') as f:
        text = f.read().strip()

    got = solve(text, part_a)
    if expected is not None:
        assert got == expected, f'{title}; Got: {got}, Expected: {expected}'
        return
    print(f'{title}: {got}')


def main():
    import time

    test_solutions = (10185, 13797), None
    solutions = (14770, 18422), (10783, 16349)

    t_start = time.perf_counter()

    run('Test A', 'test_input.txt', True, test_solutions[0])
    # run('Test B', 'test_input.txt', False, test_solutions[1])

    run('Problem A', 'input.txt', True, solutions[0])
    run('Problem B', 'input.txt', False, solutions[1])

    delay = time.perf_counter() - t_start
    print(f'All problems passed in {delay:.04f}s.')


if __name__ == '__main__':
    main()
