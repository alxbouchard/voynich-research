"""Topological checks of two simple axes of MS 408A. No external dependencies.
C = central area, R = right flap, F and B are recto and verso.
A stack runs from bottom to top. Each item is (lower surface, upper surface).
Positions are discrete cells, not measured coordinates. Ignore thickness, slip,
the narrow V1 tab and the folds outside this two-crease model.
"""
from itertools import product

from folds import coord, data, flip


def sheet():
    # x=-1: inside V1 and beyond the reach of the right flap.
    # x=0 and 1: two facing columns near V2.
    # y=0: upper band. y=1 and 2: either side of H4.
    out = {}
    names = {(0, 0): 'C', (1, 0): 'R', (0, 1): 'C', (1, 1): 'R',
             (0, 2): 'CB', (1, 2): 'RB', (-1, 1): 'L', (-1, 2): 'LB'}
    marks = {(0, 0): ('', '1'), (1, 0): ('6*', '2'),
             (0, 2): ('3', ''), (1, 2): ('4', ''), (1, 1): ('8*', ''),
             (-1, 2): ('7', '')}
    for pos, name in names.items():
        b, f = marks.get(pos, ('', ''))
        out[pos] = [(name+'.B'+b, name+'.F'+f)]
    return out


def crease(sheet, kind, above):
    moving = {}
    for (x, y), stack in list(sheet.items()):
        if kind == 'V2' and x == 1:
            dest = (0, y)
        elif kind == 'H4' and y == 2:
            dest = (x, 1)
        else:
            continue
        del sheet[x, y]
        moving[dest] = [(up, low) for low, up in reversed(stack)]
    for dst, part in moving.items():
        sheet[dst] = sheet[dst] + part if above else part + sheet[dst]
    return sheet


def touch(stack, a, b):
    return any((up.endswith(a) and down.endswith(b)) or
               (up.endswith(b) and down.endswith(a))
               for (_, up), (down, _) in zip(stack, stack[1:]))


def controls():
    # Check direction and handedness independently of marked locations.
    strip = {(0, 0): [('A.b', 'A.f')], (1, 0): [('B.b', 'B.f'), ('C.b', 'C.f')]}
    assert crease(strip.copy(), 'V2', True)[0, 0] == [
        ('A.b', 'A.f'), ('C.f', 'C.b'), ('B.f', 'B.b')]
    assert crease(strip.copy(), 'V2', False)[0, 0] == [
        ('C.f', 'C.b'), ('B.f', 'B.b'), ('A.b', 'A.f')]
    assert crease(sheet(), 'H4', True)[0, 1] == [('C.B', 'C.F'), ('CB.F', 'CB.B3')]
    assert not touch([('a', '1'), ('a', 'b'), ('2', 'c')], '1', '2')


def enumerate_stacks():
    winners = []
    for (first, second) in [('H4', 'V2'), ('V2', 'H4')]:
        for u, v in product((True, False), repeat=2):
            s = crease(crease(sheet(), first, u), second, v)
            assert len(s) == 3 and sum(len(w) for w in s.values()) == 8
            top, lower = s[0, 0], s[0, 1]
            t, b = touch(top, '1', '2'), touch(lower, '3', '4')
            code = first + ('+' if u else '-') + second + ('+' if v else '-')
            print(code, int(t), int(b), ' '.join(x+'/'+y for x, y in lower))
            if t and b:
                winners.append(code)
                assert (top[-1][1].endswith('6*') and lower[-1][1].endswith('8*')
                        and s[-1, 1][-1][1].endswith('7'))
    assert winners == ['H4+V2+']


def extra():
    # Post hoc. Approximate centers by sight, non-blind, no new hypothesis
    # test. The small damaged ring 7 does not define a registration.
    seven = {'yale-vf': (2851, 3774), 'q0017': (3142, 4451), 'q0051': (3167, 4232)}
    for name, marks, scale, _, axes in data():
        if name not in seven:
            continue
        a = seven[name]
        v1, v, h = (axes[k] for k in ('V1', 'V2', 'H4'))
        b = flip(a, h)
        print(name, 'mm', '7 to V1', round(abs(coord(a, v1))/scale, 1),
              '7 to V2', round(abs(coord(a, v))/scale, 1),
              '6 to V2', round(abs(coord(marks[6], v))/scale, 1),
              '8 to V2', round(abs(coord(marks[8], v))/scale, 1),
              'row offset 7 to 8 after H4', round(abs(coord(b, h) -
                                                          coord(marks[8], h))/scale, 1),
              'row offset 7 to 8 after both',
              round(abs(coord(b, h)-coord(flip(marks[8], v), h))/scale, 1),
              '7 to folded 8 along V2 normal',
              round(abs(coord(b, v)-coord(flip(marks[8], v), v))/scale, 1))


if __name__ == '__main__':
    print('+ onto the recto side, - underneath. Columns 2 and 3: contact 1/2, 3/4.')
    print('An asterisk indicates the same panel, NOT the same point.')
    controls()
    enumerate_stacks()
    extra()
