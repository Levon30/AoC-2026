PHONE_NUMBER = tuple[int, ...]

rooms: dict[str, 'Room'] = {}

class Room:
    """This class describes every recursive step of a room.
    Each entry/exit on a room has a phone number that works as follows:
    - The length of the phone number is n+1, where n is the n-th
      recursive step (the mundane version is n=0).
    - The final digit of every phone number corresponds to the side:
        0 - west
        1 - south
        2 - east
        3 - north
    - The phone numbers of a recursive room consists of the row/column
      of the next-smallest sub-room (which is an n-1st step recursive
      room) followed by the phone number of the entry/exit within
      that room."""
    def __init__(self, recursive: str, mundane: str):
        self.recursive = [list(line) for line in recursive.split('\n')]
        self.mundane = [list(line) for line in mundane.split('\n')]
        self.size = len(self.mundane)

        self.distances: dict[int, dict[PHONE_NUMBER, dict[PHONE_NUMBER, int]]] = {0: {}}
        for start in range(4):
            for end in range(start, 4):
                d = self._calculate_mundane_distance(start, end)
                if d:
                    self.set_distance((start,), (end,), d+1)

    def get_distance(self, start: PHONE_NUMBER, end: PHONE_NUMBER) -> int | None:
        if end < start:
            start, end = end, start
        this = self.distances[len(start)-1].get(start, {})
        if end not in this:
            return None
        return this[end]

    def set_distance(self, start: PHONE_NUMBER, end: PHONE_NUMBER, distance: int) -> None:
        if end < start:
            start, end = end, start
        dist = self.distances[len(start)-1]
        if start not in dist:
            dist[start] = {}
        if end in dist[start] and dist[start][end] <= distance:
            return
        dist[start][end] = distance
        if end not in dist:
            dist[end] = {}
        dist[end][start] = distance

    def get_entry(self, side: int) -> tuple[int, int]:
        if side == 0:
            return 0, self.size//2
        if side == 1:
            return self.size//2, self.size-1
        if side == 2:
            return self.size-1, self.size//2
        return self.size//2, 0

    def _calculate_mundane_distance(self, start: int, end: int) -> int:
        """Returns length of path from start to end.
        If no path exists, returns 0"""
        goal = self.get_entry(end)
        points = {self.get_entry(start)}
        burned = set()
        distance = 0
        while goal not in points:
            if not points:
                return 0

            for point in points.copy():

                burned.add(point)

                for d in {(0, 1), (1, 0), (0, -1), (-1, 0)}:
                    x, y = point[0]+d[0], point[1]+d[1]
                    if x < 0 or y < 0 or x == self.size or y == self.size:
                        continue
                    if self.mundane[y][x] != '.':
                        continue
                    if (x, y) in burned:
                        continue
                    points.add((x, y))
                points.remove(point)
            distance += 1

        return distance

    def _get_lower_coordinate(self, phone: PHONE_NUMBER) -> tuple[int, int]:
        """Returns the coordinates of the next smaller square
        which contains the entry/exit corresponding to the passed
        phone number."""
        side = phone[-1]
        if side == 0:
            return 0, phone[0]
        if side == 1:
            return phone[0], self.size-1
        if side == 2:
            return self.size-1, phone[0]
        return phone[0], 0

    def _calculate_recursive_distance(self, start: PHONE_NUMBER):
        states = {(0, self._get_lower_coordinate(start), start[1:])}
        best: dict[tuple[tuple[int, int], PHONE_NUMBER], int] = {}

        while states:
            dist, (x0, y0), phone = states.pop()
            sub_room = rooms[self.recursive[y0][x0]]
            this = sub_room.distances[len(phone)-1]

            if phone not in this:
                # Path is blocked.
                continue

            for sub_phone, step in this[phone].items():

                x, y = x0, y0
                side = sub_phone[-1]
                if side == 0:
                    x -= 1
                elif side == 1:
                    y += 1
                elif side == 2:
                    x += 1
                elif side == 3:
                    y -= 1

                new_side = (side+2)%4
                new_phone = sub_phone[:-1] + (new_side,)

                best_key = (x, y), new_phone
                if best_key in best and best[best_key] <= dist+step:
                    continue

                best[best_key] = dist+step

                # Check whether we exited the maze.
                # If so, save this and purge this state.
                t = None
                if x == -1 or x == self.size:
                    t = y
                elif y == -1 or y == self.size:
                    t = x
                if t is not None:
                    full_phone = (t,) + sub_phone
                    self.set_distance(start, full_phone, dist+step)
                    continue

                states.add((dist+step, (x, y), new_phone))

    def calculate_recursive_distances(self, n: int) -> None:
        assert n > 0
        self.distances[n] = {}
        for start in self.distances[n-1]:
            for i in range(self.size):
                self._calculate_recursive_distance((i,) + start)

    def calculate_recursive_distances_cheese(self, n: int) -> None:
        self.distances[n] = {}
        for direction in range(4):
            self._calculate_recursive_distance(tuple([self.size//2]*n) + (direction, ))


def solve(text: str) -> int:
    rooms.clear()

    for s_room in text.split('\n\n\n'):
        name, recursive, mundane = s_room.split('\n\n')
        rooms[name[-3]] = Room(recursive, mundane)

    # {'P': '', 'H': '023', 'm': '', 'K': '013', 'w': '012', 'd': '23', 'q': '023', 'G': '023', '2': '0123', 'D': '12', 'n': '13', 'g': '0123', 'r': '123', 'M': '02', 'p': '013', 'N': '0123', 'C': '', 'J': '013', 'T': '02', 'V': '123', 'W': '23', 'h': '01', 'b': '01', 's': '13', 'Q': '03', 'S': '12', 'v': '01', 't': '03', 'f': '03', 'R': '13', '9': '123', 'F': '012', 'B': '02', 'c': '012', 'k': '23', 'j': '12'}

    # room = rooms['P']
    for i in range(9):
        for room in rooms.values():
            room.calculate_recursive_distances(i+1)

    best = float('infinity')
    for start, ends in rooms['T'].distances[9].items():
        if start[-1] != 0:
            continue
        for end, dist in ends.items():
            if end[-1] != 2:
                continue
            best = min(best, dist)
    return best-1

def run(title: str, filename: str, expected: int | None) -> None:
    with open(filename, 'r') as f:
        text = f.read().strip()

    got = solve(text)
    if expected is not None:
        assert got == expected, f'{title}; Got: {got}, Expected: {expected}'
        return
    print(f'{title}: {got}')


def main():

    run('Test A', 'test_input.txt', 19472200)
    run('Problem A', 'input.txt', 955850249147212)


def timed_main():
    import time

    t_start = time.perf_counter()
    main()
    delay = time.perf_counter() - t_start

    print(f'All problems passed in {delay:.04f}s.')


if __name__ == '__main__':
    timed_main()
