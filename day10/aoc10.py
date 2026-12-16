import heapq
import functools
import itertools


POINT = tuple[int, int]
STATE = tuple[int, ...]
HEAP_ITEM = tuple[int, int, STATE]

directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]


def swap(a: tuple[int, ...], mapping: list[int]) -> tuple[int, ...]:
    return tuple(mapping[i] for i in a)


def make_normalisation_map(a: tuple[int, ...], b: tuple[int, ...]) -> list[int]:
    found = set()
    mapping = []
    for x in a+b:
        if x not in found:
            mapping.append(x)
            found.add(x)
    for x in {1, 2, 3, 4}.difference(found):
        mapping.append(x)
    return mapping


@functools.cache
def longest_subsequence(a: tuple[int, ...],
                        b: tuple[int, ...],
                        ) -> tuple[int, ...]:
    if not a or not b:
        return ()

    out = ()
    lo = 0
    first = a[0]
    a = a[1:]
    if first in b:
        out = (first,) + longest_subsequence(a, b[b.index(first)+1:])
        lo = len(out)
    if min(len(a), len(b)) > lo:
        out2 = longest_subsequence(a, b)
        if len(out2) > lo:
            return out2
    return out


def shortest_supersequence(a: tuple[int, ...], b: tuple[int, ...]) -> int:
    la = len(a)
    lb = len(b)
    if lb < la or (la == lb and b < a):
        a, b = b, a

    return la + lb - len(longest_subsequence(a, b))


class Maze:
    def __init__(self, text: str):
        self.robots = []
        self.shelters = []
        self.paths = []

        self.transitions: list[tuple[int, ...]] = []
        self.path_ids: dict[POINT, int] = {}

        # How many/what steps you need to take in each direction
        # to reach the goal. Indexed by path id.
        self.required_steps: list[tuple[int, int, int, int]] = []
        self.steps: list[tuple[int, ...]] = []

        lines = text.split('\n')
        self.height = len(lines)
        self.width = len(lines[0])
        running_id = 0
        for y, line in enumerate(lines):
            for x, tile in enumerate(line):
                if tile == '#':
                    continue

                self.paths.append((x, y))
                self.path_ids[(x, y)] = running_id
                running_id += 1
                if tile == 'S':
                    self.shelters.append((x, y))
                elif tile == '@':
                    self.robots.append((x, y))

        self.robot_ids = {self.path_ids[point] for point in self.robots}
        self.shelter_ids = {self.path_ids[point] for point in self.shelters}

    def find_shelter(self, start: POINT, previous: int | None = None) -> int | None:
        # This breaks if there are ever loops in the maze.
        if start in self.shelters:
            return 0

        walks = []

        for i, direction in enumerate(directions):
            if (i+2)%4 == previous:
                continue
            point = (start[0] + direction[0], start[1] + direction[1])
            if point not in self.paths:
                continue
            walk = self.find_shelter(point, i)
            if walk is not None:
                walks.append(walk)

        if not walks:
            return None
        return min(walks)+1

    def make_transitions(self) -> None:
        for point in self.paths:
            neighbours = []
            for direction in directions:
                p = (point[0] + direction[0], point[1] + direction[1])
                if p in self.paths:
                    neighbours.append(self.path_ids[p])
                else:
                    neighbours.append(self.path_ids[point])
            self.transitions.append(tuple(neighbours))

    def make_solution_map(self) -> None:
        """This function calculates self.required_steps.
        This assumes that the maze is loop-free (i.e. a tree)."""
        required_steps = [[0, 0, 0, 0] for _ in self.paths]
        steps: list[tuple[int, ...]] = [() for _ in self.paths]

        for shelter in self.shelters:
            point = self.path_ids[shelter]
            states: set[tuple[int, tuple[int, ...]]] = {(point, (0, 0, 0, 0))}
            burned = {point}
            while states:
                point, point_steps = states.pop()
                for direction in range(4):
                    new = self.transitions[point][direction]
                    inv_dir = (direction+2)%4
                    if new in burned:
                        continue
                    steps[new] = (inv_dir,) + steps[point]
                    required_steps[new] = list(point_steps)
                    required_steps[new][inv_dir] += 1
                    burned.add(new)
                    states.add((new, tuple(required_steps[new])))

        self.required_steps = [tuple(steps) for steps in required_steps]
        self.steps = steps

    def print_solution_map(self) -> None:
        lines = []
        for y in range(self.height):
            line = ''
            for x in range(self.width):
                if (x, y) in self.paths:
                    point = self.path_ids[x, y]
                    dist = sum(self.required_steps[point])
                    line += f'{dist: 3d}'[-3:]
                else:
                    line = line + '###'
            lines.append(line)
        print('\n'.join(lines))

    def heuristic(self, state: STATE) -> int:
        # Readability fears me.
        return sum(max(st) for st in zip(*(self.required_steps[point] for point in state)))

    def heuristic_2(self, state: STATE) -> int:
        return max(shortest_supersequence(self.steps[p], self.steps[q]) for p, q in itertools.combinations(state, 2))

    def a_star(self) -> int:
        transitions = self.transitions
        shelter_ids = self.shelter_ids
        heuristic = self.heuristic_2
        # if len(self.robots) <= 3:
            # heuristic = self.heuristic_2

        start_state = tuple(self.robot_ids)
        g_cost: dict[STATE, int] = {start_state: 0}
        fringe: list[HEAP_ITEM] = [(g_cost[start_state] + self.heuristic(start_state), -g_cost[start_state], start_state)]

        new_items = []

        while True:
            if new_items:
                _, neg_g, state = heapq.heappushpop(fringe, new_items[0])
                new_items = []
            else:
                _, neg_g, state = heapq.heappop(fringe)
            if g_cost[state] < -neg_g:
                # the popped state is stale
                continue

            new_items = []
            for direction in range(4):
                new_state = tuple(transitions[robot][direction] for robot in state)

                if all(point in shelter_ids for point in new_state):
                    return g_cost[state]+1

                if new_state in g_cost and g_cost[state]+1 >= g_cost[new_state]:
                    continue

                g_cost[new_state] = g_cost[state] + 1
                heap_item = (g_cost[new_state] + heuristic(new_state), -g_cost[new_state], new_state)
                new_items.append(heap_item)

            for new_item in new_items[1:]:
                heapq.heappush(fringe, new_item)

        return 0


def solve(text: str, part_a: bool) -> int:
    boards: list[Maze] = [Maze(r) for r in text.split('\n\n')]
    total = 1

    if part_a:
        for board in boards:
            board_total = 0
            for robot in board.robots:
                board_total += board.find_shelter(robot)
            total *= board_total
        return total

    for board in boards:
        board.make_transitions()
        board.make_solution_map()
        total *= board.a_star()
    return total


def run(title: str, filename: str, part_a: bool, expected: int | None) -> None:
    with open(filename, 'r') as f:
        text = f.read().strip()

    got = solve(text, part_a)
    if expected is not None:
        assert got == expected, f'{title}; Got: {got}, Expected: {expected}'
        return
    print(f'{title}: {got}')


def main():
    test_solutions = 48384, 21*16*34
    solutions = 31990333440, 30*24*35*66*424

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
