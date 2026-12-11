import bisect

OVERLAP = list[tuple[int, int]]

def run_instruction(acc: int, line: str) -> int:
    words = line.split(' ')

    if len(words) == 9:
        comp = int(words[-1])
        if words[-2] == '<':
            if not acc < comp:
                return acc
        elif not acc > comp:
            return acc

    if words[3] == '+':
        return acc + int(words[4])
    return int(words[2]) - acc


class SolutionsCount(list[tuple[int | float, int]]):
    def __init__(self):
        super().__init__()
        self.breakpoints = None

    @classmethod
    def unit(cls):
        obj = cls()
        obj.append((-float('infinity'), 1))
        return obj

    @classmethod
    def empty(cls):
        obj = cls()
        obj.append((-float('infinity'), 0))
        return obj

    def at(self, n: int | float) -> int:
        k = bisect.bisect_right(self.breakpoints, n)-1
        return self[k][1]

    def split(self, x: int):
        c1 = SolutionsCount()
        c2 = SolutionsCount.empty()

        current = c1
        for point, i in self:
            if current is c1 and not point < x:
                last = c1[-1][1] if c1 else 0
                c1.append((x, 0))
                if point > x:
                    c2.append((x, last))
                current = c2

            current.append((point, i))

        if current is c1:
            c1.append((x, 0))
            c2.append((x, self[-1][1]))

        return c1, c2

    def move(self, a: int):
        for k, (point, i) in enumerate(self):
            self[k] = (point+a, i)

    def flip(self, a: int = 0):
        if len(self) < 2:
            # Assuming the first breakpoint, if it exists, is at -inf
            return

        values = [i for _, i in self[::-1]]
        breakpoints = [-point+1 for point, _ in self[:0:-1]]
        self[0] = (-float('infinity'), values.pop(0))
        for k, (point, i) in enumerate(zip(breakpoints, values)):
            self[k+1] = (point+a, i)

    def get_breakpoints(self):
        self.breakpoints = [point for point, _ in self]

    def glue(self, other) -> 'SolutionsCount':
        self.get_breakpoints()
        other.get_breakpoints()
        breakpoints = sorted(list(set(self.breakpoints).union(set(other.breakpoints))))
        new = SolutionsCount()
        for point in breakpoints:
            new.append((point, self.at(point) + other.at(point)))
        return new


class Instruction:
    def __init__(self, num: int, add: bool, conditional: bool):
        self.num = num
        self.add = add

        self.conditional = conditional
        self.lt: bool = False
        self.comp: int = 0

    @classmethod
    def from_line(cls, line: str):
        words = line.split(' ')
        conditional = len(words) == 9
        if words[3] == '+':
            obj = cls(int(words[4]), True, conditional)
        else:
            obj = cls(int(words[2]), False, conditional)

        if conditional:
            obj.lt = words[-2] == '<'
            obj.comp = int(words[-1])

        return obj

    def combine(self, other):
        assert not self.conditional
        if self.add:
            if other.add:
                return Instruction(self.num + other.num, True, False)
            return Instruction(other.num - self.num, False, False)
        if other.add:
            return Instruction(self.num + other.num, False, False)
        return Instruction(other.num - self.num, True, False)

    def process_solutions_count(self, c: SolutionsCount, skip_condition: bool = False) -> SolutionsCount:
        if skip_condition or not self.conditional:
            if self.add:
                c.move(self.num)
                return c
            c.flip(self.num)
            return c

        if self.lt:
            c1, c2 = c.split(self.comp)
        else:
            c2, c1 = c.split(self.comp+1)
        self.process_solutions_count(c1, True)
        return c1.glue(c2)

    def __str__(self):
        if self.add:
            out = f'acc + {self.num}'
        else:
            out = f'{self.num} - acc'
        if self.conditional:
            out += ' if acc '
            if self.lt:
                out += f'< {self.comp}'
            else:
                out += f'> {self.comp}'
        return out


def solve(text: str, part_a: bool) -> int:
    if part_a:
        acc = 2026
        for line in text.split('\n'):
            acc = run_instruction(acc, line)
        return acc

    instructions = [Instruction.from_line(line) for line in text.split('\n')]

    # We may combine adjacent unconditional instructions.
    # This doesn't really affect the runtime all that much.
    combine = False
    if combine:
        current = instructions.pop(0)
        new_instructions = []
        while instructions:
            this = instructions.pop(0)
            if not current.conditional and not this.conditional:
                current = current.combine(this)
                continue
            new_instructions.append(current)
            current = this
        new_instructions.append(current)
        instructions = new_instructions

    c = SolutionsCount.unit()
    for instruction in instructions:
        c = instruction.process_solutions_count(c)

    c.get_breakpoints()
    return c.at(2026)


def run(title: str, filename: str, part_a: bool, expected: int | None) -> None:
    with open(filename, 'r') as f:
        text = f.read().strip()

    got = solve(text, part_a)
    if expected is not None:
        assert got == expected, f'{title}; Got: {got}, Expected: {expected}'
        return
    print(f'{title}: {got}')


def main():
    import time

    test_solutions = 3545, 40
    solutions = 13059428, 142216182003510

    t_start = time.perf_counter()

    run('Test A', 'test_input.txt', True, test_solutions[0])
    run('Test B', 'test_input.txt', False, test_solutions[1])

    run('Problem A', 'input.txt', True, solutions[0])
    run('Problem B', 'input.txt', False, solutions[1])

    delay = time.perf_counter() - t_start
    print(f'All problems passed in {delay:.04f}s.')


if __name__ == '__main__':
    main()
