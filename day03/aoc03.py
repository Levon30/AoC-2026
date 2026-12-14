def make_trees(text: str):
    rows = text.split('\n')
    trees = [[char == '#' for char in row] for row in rows]
    return rows, trees, len(rows), len(trees[0])


def solve_a(text: str) -> int:
    if '\n\n' in text:
        tests = text.split('\n\n')
        return sum(solve_a(test) for test in tests)

    rows, trees, height, width = make_trees(text)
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

    rows, trees, height, width = make_trees(text)
    assert height == width

    squares = 0

    # The corners are:
    # 1) x          y
    # 2) x+dx       y+dy
    # 3) x-dy       y+dx
    # 4) x+dx-dy    y+dx+dy
    for y, row in enumerate(rows):
        for x, column in enumerate(row):
            if column != '#':
                continue

            # First do a rough estimate of what squares will be in bounds.
            # Specifically this checks the corners adjacent to (x, y)
            max_dx = min(width-x, height-y)
            max_dy = min(height-y, x+1)

            for dx in range(1, max_dx):
                for dy in range(max_dy):
                    # Now we check for the opposing corner piece
                    if x+dx-dy >= width or y+dx+dy >= height:
                        continue
                    if trees[y+dy][x+dx] and trees[y+dx][x-dy] and trees[y+dx+dy][x+dx-dy]:
                        squares += 1

    return squares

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

    print(f"All problems passed in {delay:.04f}s.")


if __name__ == "__main__":
    timed_main()
