import math
from typing import Optional

import numpy as np

CONNECTIONS_TYPE = dict[int, set[int]]
SQUARE_TYPE = list[list[Optional[int]]]


def parse_input(text: str) -> CONNECTIONS_TYPE:
    ids = set(text.replace(',', '-').replace('\n', '-').split('-'))

    connections = {int(i): set() for i in ids}
    for line in text.split('\n'):
        a, other = line.split('-')
        a = int(a)
        bs = other.split(',')
        for b in bs:
            b = int(b)
            connections[a].add(b)
            connections[b].add(a)

    return connections


def remove_connections(connections: CONNECTIONS_TYPE, removal: set[int]) -> None:
    for i in removal:
        del connections[i]
    for i, conn in connections.items():
        connections[i].difference_update(removal)


def solve_a(text: str) -> int:
    connections = parse_input(text)
    while len(connections) > 1:
        removal = {i for i, conn in connections.items() if len(conn) < 4}
        remove_connections(connections, removal)

    return next(iter(connections))


def pprint_square(square: SQUARE_TYPE) -> None:
    width = 5

    for row in square:
        print(''.join(
            f'{"?" if value is None else value:>{width}}'
            for value in row
        ))

def pprint_square_2(square: SQUARE_TYPE) -> None:
    for row in square:
        print(''.join(
            f'{" " if value is None else "."}'
            for value in row
        ))


def _reconstruct_square(
        square: SQUARE_TYPE,
        layer: int,
        connections: CONNECTIONS_TYPE,
        top_left: int,
        right: int) -> None:
    frame = {i for i, conn in connections.items() if len(conn) < 4}
    assert top_left in frame and right in frame

    # top_left is connected to 2 more nodes, which are both connected
    # to the top_left node one layer down. We find this new top_left node.
    a, b = connections[top_left]
    inters = connections[a].intersection(connections[b])
    inters.remove(top_left)
    new_top_left = inters.pop()

    square[layer][layer] = top_left
    square[layer][layer+1] = right
    x, y = layer+1, layer
    dire = 0
    dirs = [
        (1, 0),
        (0, 1),
        (-1, 0),
        (0, -1)
    ]
    this_node = right
    used = {top_left, right}
    while dire < 4:
        dx, dy = dirs[dire]
        while True:
            x += dx
            y += dy
            conn = connections[this_node].intersection(frame).difference(used)
            if len(conn) == 0:
                break
            this_node = conn.pop()
            square[y][x] = this_node
            used.add(this_node)
            if len(connections[this_node]) == 2:
                break
        dire += 1


    if len(frame) == 8:
        # We manually finish the square and return early.
        removal = {i for i, conn in connections.items() if len(conn) < 4}
        remove_connections(connections, removal)
        square[layer+1][layer+1] = new_top_left
        return

    # There is still more work to do. We find the node right of new_top_left.
    # The node at (layer+2, layer) is connected to exactly one node not on the frame.
    # This node will become new_right.
    new_right = connections[square[layer][layer+2]].difference(frame).pop()
    removal = {i for i, conn in connections.items() if len(conn) < 4}
    remove_connections(connections, removal)
    _reconstruct_square(square, layer+1, connections, new_top_left, new_right)

def reconstruct_square(connections: CONNECTIONS_TYPE) -> SQUARE_TYPE:
    corners = {i for i, conn in connections.items() if len(conn) == 2}
    top_left = next(iter(corners))
    right = tuple(connections[top_left])[0]

    num = len(connections)
    width = int(math.sqrt(num))
    assert width*width == num

    square = [[None for _ in range(width)] for _ in range(width)]
    _reconstruct_square(square, 0, connections, top_left, right)

    return square


def solve_b(text: str) -> tuple[int, int]:
    connections = parse_input(text)
    square = reconstruct_square(connections)
    # pprint_square(square)
    # pprint_square_2(square)

    if len(square) > 3:
        extra_data = [None, (47, 30), (29, 59), (56, 35)]
        target = 2026
    else:
        extra_data = [None, (11, 20), (10, 22), (12, 20)]
        target = 7

    coordinates = {}
    for y, row in enumerate(square):
        for x, node in enumerate(row):
            if node <= 3 or node == target:
                coordinates[node] = (x, y)

    t = target
    v1 = np.array((coordinates[2][0] - coordinates[1][0], coordinates[2][1] - coordinates[1][1]))
    v2 = np.array((coordinates[3][0] - coordinates[1][0], coordinates[3][1] - coordinates[1][1]))
    vt = np.array((coordinates[t][0] - coordinates[1][0], coordinates[t][1] - coordinates[1][1]))
    w1 = np.array((extra_data[2][0] - extra_data[1][0], extra_data[2][1] - extra_data[1][1]))
    w2 = np.array((extra_data[3][0] - extra_data[1][0], extra_data[3][1] - extra_data[1][1]))
    w0 = np.array(extra_data[1])

    a, b = np.linalg.solve(np.column_stack((v1, v2)), vt)
    result = w0 + a*w1 + b*w2
    return int(result[0]), int(result[1])


def run(title: str, filename: str, part_a: bool, expected: int | tuple[int, int] | None) -> None:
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
    test_solutions = 6, (12, 22)
    solutions = 535, (41, 37)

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
