from collections import defaultdict

def solve_a(text: str) -> int:

    if '\n' in text:
        return sum(solve_a(line) for line in text.split('\n'))

    order = ['r', 'o', 'y', 'g', 'b', 'v']
    indices = {color: order.index(color) for color in order}

    distance = 0
    position = 0
    for waypoint in text:
        new_position = indices[waypoint]
        if new_position <= position:
            distance += 6
        distance += new_position - position
        position = new_position
    return distance

def solve_b(text: str) -> int:

    if '\n' in text:
        return sum(solve_b(line) for line in text.split('\n'))

    distance = 0
    remaining = ''
    for waypoint in 'rvbgyo':
        if waypoint in text:
            distance += 6*(text.count(waypoint)-1)
            remaining = remaining + waypoint
    return distance + solve_a(remaining)

def run(title: str, filename: str, part_a: bool, expected: int | None) -> None:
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

    test_solutions = 76, 191
    solutions = 3798, 6313

    t_start = time.perf_counter()

    run('Test A', 'test_input_a.txt', True, test_solutions[0])
    run('Test B', 'test_input_b.txt', False, test_solutions[1])

    run('Problem A', 'input.txt', True, solutions[0])
    run('Problem B', 'input.txt', False, solutions[1])

    delay = time.perf_counter() - t_start
    print(f'All problems passed in {delay:.04f}s.')


if __name__ == '__main__':
    main()
