import sympy as sp


def make_equations(line: list[str]) -> tuple[sp.Eq, sp.Eq]:

    if line[2] == 'at':
        # a = (x, y)
        a = sp.Symbol(line[0])
        x, y = line[3].split(',')
        return sp.Eq(a, int(x)), sp.Eq(a, int(y))

    if line[2] == 'between':
        # 2a - x - y = 0
        a, x, y = sp.Symbol(line[0]), sp.Symbol(line[3]), sp.Symbol(line[5])
        return sp.Eq(2*a - x - y, 0), sp.Eq(2*a - x - y, 0)

    dx, dy = line[2].split(',')
    dx = int(dx)
    dy = int(dy)
    a = sp.Symbol(line[0])
    b = sp.Symbol(line[4])
    return sp.Eq(a - dx, b), sp.Eq(a - dy, b)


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


def solve_b(text: str) -> tuple[int, int]:
    x_eqs = []
    y_eqs = []
    for line in text.split('\n'):
        x_eq, y_eq = make_equations(line.split(' '))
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
