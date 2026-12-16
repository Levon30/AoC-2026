import math

def pass_password(previous: str, i: int) -> str:
    sub = previous[i-1:2*i-1]
    return previous + sub[::-1]

def find_letter(seed: str, i: int) -> str:
    if i <= len(seed):
        return seed[i-1]
    # length after n steps is
    # len(seed) + n*(n+1)/2
    # l + n(n+1)/2 = i
    # n^2 + n + 2l - 2i = 0
    # n = -1/2 + sqrt(1/4 - (2l-2i))
    #   = -1/2 + sqrt(1/4-2l+2i)
    n = math.ceil(-1/2 + math.sqrt(1/4 - 2*len(seed) + 2*i)) - 1
    # The letter in question was copied in the n+1-st step

    prev_length = len(seed) + (n*(n+1))//2
    # 123456...n(n+1)...(2n-1)(2n)(2n+1)(2n+2)..(prev_length) | (2n+1)(2n)(2n+1) ... (n+1)
    #             ^  ^^^ ^     ^     ^

    return find_letter(seed, 2*n+2 - (i - prev_length))

# abcde                         (5)
# ^
# abcdea                        (6)
#  ^^
# abcdeacb                      (8)
#   ^^^
# abcdeacbedc                   (11)
#    ^^^^
# abcdeacbedccaed               (15)
#     ^^^^^
# abcdeacbedccaedebcae          (20)
#      ^^^^^^
# abcdeacbedccaedebcaecdebca    (26)

def solve(text: str, part_a: bool) -> str:
    password, start, length = [line.split(': ')[1] for line in text.split('\n')]
    start = int(start)
    length = int(length)
    if part_a:
        i = 1
        while len(password) < start + length:
            password = pass_password(password, i)
            i += 1
        return password[start-1:start-1+length]

    start += 100_000_000_000_000
    password = ''.join([find_letter(password, i) for i in range(start, start+length)])
    return password


def run(title: str, filename: str, part_a: bool, expected: str | None) -> None:
    with open(filename, 'r') as f:
        text = f.read().strip()

    got = solve(text, part_a)
    if expected is not None:
        assert got == expected, f'{title}; Got: {got}, Expected: {expected}'
        return
    print(f'{title}: {got}')


def main():
    test_solutions = 'dceacbed', 'edebcaac'
    solutions = 'pwdqrbdgkpbqrgkp', 'pwrgkbpwdqrggdbp'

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
