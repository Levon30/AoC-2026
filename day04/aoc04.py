def print_with_length(text: str, length: int) -> bool:
    letters: list[None | str] = [None for _ in range(length)]
    index = -1
    for letter in text:
        index += 1
        if index == length:
            index = 0

        if letter == '?':
            continue

        if letters[index] is None:
            letters[index] = letter
            continue

        if letters[index] != letter:
            return False

    return True

def solve_line(text: str) -> int:
    i = 0
    while True:
        i += 1
        if i == len(text):
            return len(text)
        if print_with_length(text, i):
            return i

def solve(text: str, part_a: bool) -> int:
    if not part_a:
        text = text.replace('\n', '')
    return sum(solve_line(line) for line in text.split('\n'))

def run(title: str, filename: str, part_a: bool, expected: int | None) -> None:
    with open(filename, 'r') as f:
        text = f.read().strip()

    got = solve(text, part_a)
    if expected is not None:
        assert got == expected, f'{title}; Got: {got}, Expected: {expected}'
        return
    print(f'{title}: {got}')


def main():
    test_solutions = 16, 16
    solutions = 8001, 1597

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
