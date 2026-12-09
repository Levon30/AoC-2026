import numpy as np
import sympy as sp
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
    def similar(self, other) -> None | tuple[str, str]:
        pass

    @abc.abstractmethod
    def make_linear_equation(self, coordinates: dict[str, tuple[int, int]], variables: list[str]
                             ) -> tuple[list[int], list[int], int, int]:
        pass

    @abc.abstractmethod
    def make_sp_equation(self) -> tuple[sp.Eq, sp.Eq]:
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

    def similar(self, other) -> None | tuple[str, str]:
        return None

    def make_linear_equation(self, coordinates: dict[str, tuple[int, int]], variables: list[str]
                             ) -> tuple[list[int], list[int], int, int]:
        raise NotImplementedError

    def make_sp_equation(self) -> tuple[sp.Eq, sp.Eq]:
        a = sp.Symbol(self.waypoint)
        return sp.Eq(a, self.x), sp.Eq(a, self.y)

    def __str__(self):
        return f'{self.waypoint} at {self.x}, {self.y}'


class FromInstruction(Instruction):
    def __init__(self, a: str, b: str, dx: int, dy: int):
        # We normalise instructions so that 1) dx or 2) dy is positive.
        # This simplifies similar().
        if dx < 0 or (dx == 0 and dy < 0):
            a, b = b, a
            dx, dy = -dx, -dy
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

    def similar(self, other) -> None | tuple[str, str]:
        if not isinstance(other, FromInstruction):
            return None

        # X is x,y from Y
        # X is x,y from Z
        # ==> Y = Z
        if self.a == other.a and self.dx == other.dx and self.dy == other.dy:
            return self.b, other.b
        # X is x,y from Z
        # Y is x,y from Z
        # ==> X = Y
        if self.b == other.b and self.dx == other.dx and self.dy == other.dy:
            return self.a, other.a

    def make_linear_equation(self, coordinates: dict[str, tuple[int, int]], variables: list[str]
                             ) -> tuple[list[int], list[int], int, int]:
        # B - A = (dx, dy)

        row_x = [0 for _ in variables]
        row_y = [0 for _ in variables]

        v_x = self.dx
        v_y = self.dy

        if self.a in coordinates:
            v_x += coordinates[self.a][0]
            v_y += coordinates[self.a][1]
        else:
            index = variables.index(self.a)
            row_x[index] = -1
            row_y[index] = -1

        if self.b in coordinates:
            v_x -= coordinates[self.b][0]
            v_y -= coordinates[self.b][1]
        else:
            index = variables.index(self.b)
            row_x[index] = 1
            row_y[index] = 1

        return row_x, row_y, v_x, v_y

    def make_sp_equation(self) -> tuple[sp.Eq, sp.Eq]:
        # A + (dx, dy) = B
        a = sp.Symbol(self.a)
        b = sp.Symbol(self.b)
        return sp.Eq(a - self.dx, b), sp.Eq(a - self.dy, b)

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

    def similar(self, other) -> None | tuple[str, str]:
        if not isinstance(other, BetweenInstruction):
            return None
        a = [self.a, self.x, self.y]
        b = [other.a, other.x, other.y]
        if len([None for i in range(3) if a[i] == b[i]]) != 2:
            return None
        for i in range(3):
            if a[i] != b[i]:
                return a[i], b[i]
        assert False

    def make_linear_equation(self, coordinates: dict[str, tuple[int, int]], variables: list[str]
                             ) -> tuple[list[int], list[int], int, int]:
        # 2A - X - Y = 0

        row_x = [0 for _ in variables]
        row_y = [0 for _ in variables]

        v_x = 0
        v_y = 0

        if self.a in coordinates:
            v_x -= 2*coordinates[self.a][0]
            v_y -= 2*coordinates[self.a][1]
        else:
            index = variables.index(self.a)
            row_x[index] = 2
            row_y[index] = 2

        for var in {self.x, self.y}:
            if var in coordinates:
                v_x += coordinates[var][0]
                v_y += coordinates[var][1]
            else:
                index = variables.index(var)
                row_x[index] = -1
                row_y[index] = -1

        return row_x, row_y, v_x, v_y

    def make_sp_equation(self) -> tuple[sp.Eq, sp.Eq]:
        # 2A - X - Y = 0
        a = sp.Symbol(self.a)
        x = sp.Symbol(self.x)
        y = sp.Symbol(self.y)
        return sp.Eq(2*a - x - y, 0), sp.Eq(2*a - x - y, 0)

    def __str__(self):
        return f'{self.a} between {self.x} and {self.y}'

def _read_instruction(words, *args) -> tuple[int, int]:
    if words[1] == 'at':
        x, y = words[2].split(',')
        # print(f'{waypoint} at {x}, {y}')
        return int(x), int(y)
    if words[1] == 'between':
        a, b = words[2], words[4]
        # print(f'{waypoint} between {a}, {b}')
        x0, y0 = read_instruction(a, *args)
        x1, y1 = read_instruction(b, *args)
        return int((x0+x1)/2), int((y0+y1)/2)
    dx, dy = words[1].split(',')
    dx = int(dx)
    dy = int(dy)
    # print(f'{waypoint} from {words[3]}')
    x0, y0 = read_instruction(words[3], *args)
    return x0+dx, y0+dy

def read_instruction(waypoint, instructions, coordinates) -> tuple[int, int]:
    if waypoint in coordinates:
        return coordinates[waypoint]
    ret = coordinates[waypoint] = _read_instruction(instructions[waypoint], instructions, coordinates)
    return ret


def solve_a(text: str) -> tuple[int, int]:
    instructions = {}
    coordinates = {}
    for line in text.split('\n'):
        waypoint, *words = line.split(' ')
        instructions[waypoint] = words
    return read_instruction('SHOVEL', instructions, coordinates)


def get_coordinates(waypoint: str,
                    coordinates: dict[str, tuple[int, int]],
                    instructions: list[Instruction],
                    stack: set[int]) -> bool:
    print(' '*len(stack), waypoint)
    if waypoint in coordinates:
        return True

    check_later = []

    for i, instruction in enumerate(instructions):
        if i in stack:
            continue
        others = instruction.waypoints()
        if waypoint not in others:
            continue
        others.remove(waypoint)

        if all(other in coordinates for other in others):
            instruction.read(coordinates)
            return True

        check_later.append((i, instruction, others))

    for i, instruction, others in check_later:
        this_stack = stack.copy()
        this_stack.add(i)

        for other in others:
            if not get_coordinates(other, coordinates, instructions, this_stack):
                continue
        instruction.read(coordinates)
        return True

    return False

def find_similarities(instructions: list[Instruction]):
    froms: list[Instruction] = []
    betweens: list[Instruction] = []
    for instruction in instructions:
        if isinstance(instruction, FromInstruction):
            froms.append(instruction)
            continue
        if isinstance(instruction, BetweenInstruction):
            betweens.append(instruction)

    lists = [froms, betweens]
    for inst_list in lists:
        for i, instruction in enumerate(inst_list):
            for other in inst_list[i+1:]:
                similar = instruction.similar(other)
                if similar is None:
                    continue
                a, b = similar
                instructions.append(FromInstruction(a, b, 0, 0))

def read_all(instructions: list[Instruction], coordinates: dict[str, tuple[int, int]]):
    while True:
        success = False
        i = 0
        while i < len(instructions):
            instruction = instructions[i]
            if instruction.read(coordinates):
                success = True
                instructions.remove(instruction)
                continue
            i += 1
        if not success:
            break

def cleanup(instructions, coordinates):
    for instruction in instructions[::]:
        if all(wp in coordinates for wp in instruction.waypoints()):
            instructions.remove(instruction)


def solve_b_old(text: str) -> tuple[int, int]:
    instructions = []
    coordinates: dict[str, tuple[int, int]] = {}
    for line in text.split('\n'):
        instructions.append(Instruction.from_line(line.split(' ')))

    find_similarities(instructions)
    read_all(instructions, coordinates)
    cleanup(instructions, coordinates)

    variables = set()
    for instruction in instructions:
        variables.update(instruction.waypoints())
    variables.difference_update(set(coordinates))
    variables = list(variables)

    x_rows = []
    y_rows = []
    v_x = []
    v_y = []
    for instruction in instructions:
        x_row, y_row, x, y = instruction.make_linear_equation(coordinates, variables)
        x_rows.append(x_row)
        y_rows.append(y_row)
        v_x.append(x)
        v_y.append(y)

    print(np.linalg.cond(np.stack(x_rows)))
    print(np.linalg.cond(np.stack(y_rows)))

    sol_x = np.linalg.lstsq(np.stack(x_rows), v_x)[0]
    sol_y = np.linalg.lstsq(np.stack(y_rows), v_y)[0]

    index = variables.index('X')
    print(sol_x[index])
    print(sol_y[index])

    for i, var in enumerate(variables):
        print(var, sol_x[i], sol_y[i])
        coordinates[var] = (sol_x[i], sol_y[i])

    # print('\n'.join([str(inst) for inst in instructions]))

def solve_b(text: str) -> tuple[int, int]:
    instructions = []
    for line in text.split('\n'):
        instructions.append(Instruction.from_line(line.split(' ')))

    x_eqs = []
    y_eqs = []
    for instruction in instructions:
        x_eq, y_eq = instruction.make_sp_equation()
        x_eqs.append(x_eq)
        y_eqs.append(y_eq)

    symbols = sorted(
        set().union(*(eq.free_symbols for eq in x_eqs)),
        key=str
    )

    x = sp.linsolve(x_eqs, symbols)
    y = sp.linsolve(y_eqs, symbols)

    symbol = sp.Symbol('X')
    if symbol in symbols:
        index = symbols.index(symbol)
    else:
        index = symbols.index(sp.Symbol('SHOVEL'))

    x_sol = next(iter(x))
    y_sol = next(iter(y))
    return x_sol[index], y_sol[index]

def run(title: str, filename: str, part_a: bool, expected: tuple[int, int] | None) -> None:
    with open(filename, 'r') as f:
        text = f.read().strip()

    if part_a:
        got = solve_a(text)
    else:
        got = solve_b(text)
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
