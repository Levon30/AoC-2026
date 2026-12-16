import itertools


def solve_a(text: str) -> int:
    if '\n\n' in text:
        tests = text.split('\n\n')
        return sum(solve_a(test) for test in tests)

    rows = text.split('\n')
    trees = [[char == '#' for char in row] for row in rows]
    height, width = len(rows), len(trees[0])
    assert height == width

    squares = 0

    for y, row in enumerate(rows):
        for x, column in enumerate(row):
            if column != '#':
                continue
            dist = min(width-x, height-y)
            for i in range(1, dist):
                if trees[y][x+i] and trees[y+i][x] and trees[y+i][x+i]:
                    squares += 1

    return squares

def solve_b(text: str) -> int:
    if '\n\n' in text:
        tests = text.split('\n\n')
        return sum(solve_b(test) for test in tests)

    trees: list[tuple[int, int]] = []
    for y, row in enumerate(text.split('\n')):
        for x, char in enumerate(row):
            if char == '#':
                trees.append((x, y))

    tree_set = set(trees)
    total = 0

    for a, b in itertools.combinations(trees, 2):
        dx = b[0] - a[0]
        dy = b[1] - a[1]

        if (dx-dy) % 2:
            continue

        if abs(dx) < abs(dy) or dx == dy:
            continue

        blue = (dx-dy) // 2
        if (b[0] - blue, a[1] - blue) in tree_set and (a[0] + blue, b[1] + blue) in tree_set:
            total += 1

    return total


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
    test_solutions = 47, 217
    solutions = 364, 1594

    run('Test A', 'test_input_a.txt', True, test_solutions[0])
    run('Test B', 'test_input_b.txt', False, test_solutions[1])

    run('Problem A', 'input.txt', True, solutions[0])
    run('Problem B', 'input.txt', False, solutions[1])


def timed_main():
    import time

    t_start = time.perf_counter()
    main()
    delay = time.perf_counter() - t_start

    print(f'All problems passed in {delay:.04f}s.')


if __name__ == '__main__':
    timed_main()
