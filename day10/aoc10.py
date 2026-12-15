import heapq


POINT = tuple[int, int]
STATE = tuple[int, ...]
HEAP_ITEM = tuple[int, int, STATE]

directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]


class Maze:
    def __init__(self, text: str):
        self.robots = []
        self.shelters = []
        self.paths = []

        self.transitions: list[tuple[int, ...]] = []
        self.path_ids: dict[POINT, int] = {}

        # The direction of the goal
        self.next_step: list[int] = []
        # How many steps you need to take in each direction to reach the goal
        self.required_steps: list[tuple[int, int, int, int]] = []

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
        """This function calculates self.next_step and self.required_steps.
        This assumes that the maze is loop-free (i.e. a tree)."""
        next_step: list[int] = [-1 for _ in self.paths]
        required_steps = [[0, 0, 0, 0] for _ in self.paths]

        for shelter in self.shelters:
            point = self.path_ids[shelter]
            states: set[tuple[int, tuple[int, ...]]] = {(point, (0, 0, 0, 0))}
            burned = {point}
            while states:
                point, steps = states.pop()
                for direction in range(4):
                    new = self.transitions[point][direction]
                    inv_dir = (direction+2)%4
                    if new in burned:
                        continue
                    next_step[new] = inv_dir
                    required_steps[new] = list(steps)
                    required_steps[new][inv_dir] += 1
                    burned.add(new)
                    states.add((new, tuple(required_steps[new])))

        self.next_step = next_step
        self.required_steps = [tuple(steps) for steps in required_steps]

    def print_solution_map(self) -> None:
        lines = []
        for y in range(self.height):
            line = ''
            for x in range(self.width):
                if (x, y) in self.paths:
                    line = f'{line}{self.next_step[self.path_ids[(x, y)]]}'
                else:
                    line = line + '#'
            lines.append(line)
        print('\n'.join(lines))

    def heuristic(self, state: STATE) -> int:
        # Readability fears me.
        return sum(max(st) for st in zip(*(self.required_steps[point] for point in state)))

    def a_star(self) -> int:

        start_state = tuple(self.robot_ids)
        g_cost: dict[STATE, int] = {start_state: 0}
        fringe: list[HEAP_ITEM] = [(g_cost[start_state] + self.heuristic(start_state), -g_cost[start_state], start_state)]

        new_items = []

        while True:
            if new_items:
                _, neg_g, state = heapq.heappushpop(fringe, new_items[0])
            else:
                _, neg_g, state = heapq.heappop(fringe)
            if g_cost[state] < -neg_g:
                # the popped state is stale
                continue

            new_items = []
            for direction in range(4):
                new_state = tuple(self.transitions[robot][direction] for robot in state)

                if all(point in self.shelter_ids for point in new_state):
                    return g_cost[state]+1

                if new_state in g_cost and g_cost[state]+1 >= g_cost[new_state]:
                    continue

                g_cost[new_state] = g_cost[state] + 1
                heap_item = (g_cost[new_state] + self.heuristic(new_state), -g_cost[new_state], new_state)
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

    print(f"All problems passed in {delay:.04f}s.")


if __name__ == "__main__":
    timed_main()
