from collections import defaultdict

def solve(text: str, part_a: bool) -> int:
    ids = defaultdict(int)

    for line in text.split('\n'):
        ids[line] = ids[line] + 1
    items = list(ids.items())
    items.sort(key=lambda item: item[1], reverse=part_a)
    a,b,c = [int(item[0]) for item in items[:3]]
    return a*b*c


def run(title: str, filename: str, part_a: bool, expected: int | None) -> None:
    with open(filename, 'r') as f:
        text = f.read().strip()

    got = solve(text, part_a)
    if expected is not None:
        assert got == expected, f'{title}; Got: {got}, Expected: {expected}'
        return
    print(f'{title}: {got}')


def main():
    test_solutions = 186276, 193050
    solutions = 289762200, 67156852

    run('Test A', 'test_input.txt', True, test_solutions[0])
    run('Test B', 'test_input.txt', False, test_solutions[1])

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
