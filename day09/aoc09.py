from PIL import Image, ImageDraw
import colorsys

def get_colour(i: int) -> str:
    if i == 0:
        return 'black'
    if i == -1:
        return 'lightgray'

    angle = 137.50776405
    hue = (i * angle) % 360
    r, g, b = colorsys.hsv_to_rgb(hue/360, 0.75, 0.95)

    return '#{:02X}{:02X}{:02X}'.format(int(r * 255), int(g * 255), int(b * 255))

tile_cost = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13
}

top_tiles = {'|', 'L', 'J'}
bottom_tiles = {'|', 'F', '7'}
left_tiles = {'-', '7', 'J'}
right_tiles = {'-', 'F', 'L'}

def get_possible_tiles(top: bool | None, bottom: bool | None, left: bool | None, right: bool | None) -> list[str]:
    """Returns a list of all tiles that could be placed at a given position.
    Parameters determine whether a connection to the respective side is
    - True: forced
    - None: unknown
    - False: impossible"""
    tiles = {'|', '-', 'F', '7', 'L', 'J'}
    for side, side_tiles in ((top, top_tiles), (bottom, bottom_tiles), (left, left_tiles), (right, right_tiles)):
        if side:
            tiles.intersection_update(side_tiles)
        elif side is False:
            tiles.difference_update(side_tiles)
    return list(tiles)

def get_tile(top: bool, bottom: bool, left: bool, right: bool) -> str:
    if top and bottom:
        return '|'
    if left and right:
        return '-'
    if bottom and right:
        return 'F'
    if bottom and left:
        return '7'
    if top and right:
        return 'L'
    return 'J'


class Board:
    def __init__(self, text: str, skip_components: bool):
        self.tiles: list[list[str]] = [list(line) for line in text.split('\n')]
        self.height = len(self.tiles)
        self.width = len(self.tiles[0])
        self.build(self._get_broken_tiles())
        self.components: list[set[tuple[int, int]]] = []
        self.component_dict: dict[tuple[int, int], int] = {}
        if not skip_components:
            self.find_components()

    def get_connecting_sides(self, x: int, y: int) -> None | list[bool | None]:
        if self.tiles[y][x] != '.':
            return None

        top, bottom, left, right = None, None, None, None

        if x == 0:
            left = False
        elif self.tiles[y][x-1] in {'#', '|', '7', 'J'}:
            left = False
        elif self.tiles[y][x-1] in {'-', 'F', 'L'}:
            left = True

        if x == self.width - 1:
            right = False
        elif self.tiles[y][x+1] in {'#', '|', 'F', 'L'}:
            right = False
        elif self.tiles[y][x+1] in {'-', '7', 'J'}:
            right = True

        if y == 0:
            top = False
        elif self.tiles[y-1][x] in {'#', '-', 'L', 'J'}:
            top = False
        elif self.tiles[y-1][x] in {'|', 'F', '7'}:
            top = True

        if y == self.height - 1:
            bottom = False
        elif self.tiles[y+1][x] in {'#', '-', 'F', '7'}:
            bottom = False
        elif self.tiles[y+1][x] in {'|', 'L', 'J'}:
            bottom = True

        return [top, bottom, left, right]

    def deduce(self, x: int, y: int) -> str | None:
        sides = self.get_connecting_sides(x, y)
        if sides is None:
            return None

        must_connect = sides.count(True)
        if must_connect > 2:
            # This may happen when deduce is called in b)
            return None
        if must_connect > 1:
            return get_tile(*[side is True for side in sides])

        can_connect = must_connect + sides.count(None)
        if can_connect < 3:
            assert can_connect == 2
            return get_tile(*[side is not False for side in sides])

    def get_surrounds(self, x: int, y: int) -> set[tuple[int, int]]:
        out = set()

        if x > 0 and self.tiles[y][x-1] == '.':
            out.add((x-1, y))
        if x < self.width - 1 and self.tiles[y][x+1] == '.':
            out.add((x+1, y))
        if y > 0 and self.tiles[y-1][x] == '.':
            out.add((x, y-1))
        if y < self.height - 1 and self.tiles[y+1][x] == '.':
            out.add((x, y+1))
        return out

    def _get_broken_tiles(self) -> set[tuple[int, int]]:
        out = set()
        for y, line in enumerate(self.tiles):
            for x, tile in enumerate(line):
                if tile == '.':
                    out.add((x, y))
        return out

    def build(self, tiles: set[tuple[int, int]]) -> set[tuple[int, int]]:
        new = set()
        for x, y in tiles:
            set_tile = self.deduce(x, y)
            if set_tile is None:
                continue
            new.add((x, y))
            self.tiles[y][x] = set_tile

        if not new:
            return new

        surrounds = set()
        for x, y in new:
            surrounds.update(self.get_surrounds(x, y))
        more = self.build(surrounds)
        new.update(more)
        return new

    def complete(self) -> None:
        updated = set()
        for x, y in self._get_broken_tiles():
            sides = self.get_connecting_sides(x, y)
            if sides.count(True) == 0:
                continue
            possible_tiles = get_possible_tiles(*sides)
            if len(possible_tiles) != 2:
                continue
            tile1, tile2 = possible_tiles
            if not self.guess(x, y, tile1):
                self.tiles[y][x] = tile2
                updated.add((x, y))
                continue
            if not self.guess(x, y, tile2):
                self.tiles[y][x] = tile1
                updated.add((x, y))

        if updated:
            surrounds = set()
            for point in updated:
                surrounds.update(self.get_surrounds(*point))
            new = self.build(surrounds)
            updated.update(new)
            self.find_new_components(updated)
            self.complete()

    def get_connected_points(self, x, y) -> list[tuple[int, int]]:
        tile = self.tiles[y][x]
        connected = []
        if tile in top_tiles:
            connected.append((x, y-1))
        if tile in bottom_tiles:
            connected.append((x, y+1))
        if tile in left_tiles:
            connected.append((x-1, y))
        if tile in right_tiles:
            connected.append((x+1, y))
        return connected

    def guess(self, x: int, y: int, tile: str) -> bool:
        self.tiles[y][x] = tile

        component_1 = None
        component_2 = None
        other_point = None

        for point in self.get_connected_points(x, y):
            if self.tiles[point[1]][point[0]] != '.':
                component_1 = self.get_component(*point)
            else:
                other_point = point

        other_tile = self.deduce(*other_point)
        if other_tile is None:
            self.tiles[y][x] = '.'
            return True

        self.tiles[other_point[1]][other_point[0]] = other_tile
        for other_other_point in self.get_connected_points(*other_point):
            if other_other_point == (x, y):
                continue
            component_2 = self.get_component(*other_other_point)

        self.tiles[y][x] = '.'
        self.tiles[other_point[1]][other_point[0]] = '.'

        if component_1 == component_2:
            # bad unless we're already finished
            return False
        return True

    def _find_component(self, component: set[tuple[int, int]], x: int, y: int) -> None:
        if (x, y) in component:
            return
        tile = self.tiles[y][x]
        if tile == '.':
            return
        component.add((x, y))

        if tile in top_tiles:
            self._find_component(component, x, y - 1)
        if tile in bottom_tiles:
            self._find_component(component, x, y + 1)
        if tile in left_tiles:
            self._find_component(component, x - 1, y)
        if tile in right_tiles:
            self._find_component(component, x + 1, y)

        return

    def find_components(self) -> None:
        self.components = []
        found = set()
        for y, line in enumerate(self.tiles):
            for x, tile in enumerate(line):
                if tile in {'#', '.'}:
                    continue
                if (x, y) in found:
                    continue
                component = set()
                self._find_component(component, x, y)
                found.update(component)
                self.components.append(component)
        self.make_component_dict()

    def find_new_components(self, points: set[tuple[int, int]]) -> None:
        for x, y in points:
            components = []
            for point in self.get_connected_points(x, y):
                if self.tiles[point[1]][point[0]] != '.':
                    component = self.get_component(*point)
                    if component > -1:
                        components.append(self.components[component])

            if not components:
                self.components.append({(x, y)})
                self.component_dict[(x, y)] = len(self.components)-1
                continue

            if len(components) == 1 or components[0] is components[1]:
                component = components.pop()
                component.add((x, y))
                self.component_dict[(x, y)] = self.components.index(component)
                continue

            # We merge components[0] and components[1]
            index = self.components.index(components[0])
            for p in components[1]:
                self.component_dict[p] = index
            self.component_dict[(x, y)] = index
            components[0].update(components[1])
            components[0].add((x, y))
            components[1].clear()
            # self.components.remove(components[1])

    def make_component_dict(self) -> None:
        self.component_dict = {}
        for i, component in enumerate(self.components):
            for point in component:
                self.component_dict[point] = i

    def get_component(self, x: int, y: int) -> int:
        if (x, y) in self.component_dict:
            return self.component_dict[(x, y)]
        return -1

    def print(self) -> None:
        print('\n'.join([''.join(line) for line in self.tiles]))

    def get_total_cost(self) -> int:
        total = 0
        for y, line in enumerate(self.tiles):
            for x, tile in enumerate(line):
                if tile in tile_cost:
                    pos_factor = 1 + y + 1000*x
                    total += pos_factor * tile_cost[tile]
        return total

    def draw(self, size: int = 50) -> Image.Image:

        img = Image.new('RGB', (self.width*size, self.height*size), '#FFFFFF')
        draw = ImageDraw.Draw(img)

        line_width = 5
        margin = int(0.2*size)

        for r, line in enumerate(self.tiles):
            for c, tile in enumerate(line):
                x = c * size
                y = r * size

                cx = x + size // 2
                cy = y + size // 2

                if tile == '.':
                    draw.rectangle([x+margin, y+margin, x+size-margin, y+size-margin], fill='lightgray')
                    continue

                if tile == '#':
                    draw.rectangle([x, y, x+size-1, y+size-1], fill='black')
                    continue

                colour = get_colour(self.get_component(c, r))
                if tile == '|':
                    draw.line([(cx, y), (cx, y+size)], fill=colour, width=line_width)
                    continue

                if tile == '-':
                    draw.line([(x, cy), (x+size, cy)], fill=colour, width=line_width)
                    continue

                endpoints = {
                    'F': [(cx, cy), (cx, y+size), (x+size, cy)],
                    '7': [(cx, cy), (cx, y+size), (x, cy)],
                    'L': [(cx, cy), (cx, y), (x+size, cy)],
                    'J': [(cx, cy), (cx, y), (x, cy)],
                }

                for endpoint in endpoints[tile][1:]:
                   draw.line([endpoints[tile][0], endpoint], fill=colour, width=line_width)
                # draw.line(endpoints[tile][1:], fill=colour, width=line_width)

        return img


def solve(text: str, part_a: bool) -> int | tuple[int, ...]:
    if '\n\n' in text:
        return tuple(solve(problem, part_a) for problem in text.split('\n\n'))

    board = Board(text, part_a)

    if not part_a:
        board.complete()

    return board.get_total_cost()


def run(title: str, filename: str, part_a: bool, expected: int | tuple[int, ...] | None) -> None:
    with open(filename, 'r') as f:
        text = f.read().strip()

    got = solve(text, part_a)
    if expected is not None:
        assert got == expected, f'{title}; Got: {got}, Expected: {expected}'
        return
    print(f'{title}: {got}')


def main():
    test_solutions = (290521, 50104, 1853455), (662985, 50104, 2663193)
    solutions = 8072985006, 8701547557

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
