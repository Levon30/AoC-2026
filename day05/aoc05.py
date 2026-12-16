def press(button: str, number: int) -> int:
    if button[0] == '*' or button[0] == '/':
        num = int(button[1:])
        if button[0] == '*':
            return number * num
        return number // num
    if button == 'bksp':
        return number // 10
    if button == 'oct':
        octal = oct(number)[2:]
        return int(octal)
    if '->' in button:
        a, b = button[0], button[-1]
        repl = str(number).replace(a, b)
        return int(repl)
    app = int(button)
    return 10*number + app

def press_b(button: str, number: int) -> int:
    out = press(button, number)
    if out >= 10000:
        return number
    return out

def parse_buttons(text: str) -> list[str]:
    return [button[1:-1] for button in text.split(' ')]

def solve_a(text: str) -> int:
    buttons = parse_buttons(text)
    numbers = set()
    for a in buttons:
        x = press(a, 0)
        for b in buttons:
            y = press(b, x)
            for c in buttons:
                numbers.add(press(c, y))
    return sum(numbers)

def solve_b(text: str) -> int:
    buttons = parse_buttons(text)
    numbers = {0}
    new_numbers = {0}
    while new_numbers:
        these = new_numbers.copy()
        new_numbers = set()
        for i in these:
            for button in buttons:
                out = press_b(button, i)
                # print(f'{i} [{button}] {out}')
                if out not in numbers:
                    numbers.add(out)
                    new_numbers.add(out)

    return sum(numbers)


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
    test_solutions = 4268, 35332647
    solutions = 24710, 41211994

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
