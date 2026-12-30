"""Draw just the orchard stories. Run with python3 tools/art/build_orchard.py."""
import math
import random
import re

from build_art import (
    GDK, GREEN, GY, LG, PALE, RT, P, blade, f, flower, palm, pt, roots,
    save, smaller, star, twinepole, umbel, wrap,
)

BARK = '#7C5736'
GRASS = '#769A48'
SAGE = '#819767'
GOLD = '#E5AE39'
DARK = '#38582E'
LEAF = (GREEN, GDK)
LIGHT = ('#739F45', GREEN)
DEEP = ('#477443', '#365B32')


def place(x, y, body, angle=0, scale=1, flip=False):
    transforms = [f'translate({f(x)} {f(y)})']
    if angle:
        transforms.append(f'rotate({f(angle)})')
    if flip:
        transforms.append(f'scale({-scale:g} {scale:g})')
    elif scale != 1:
        transforms.append(f'scale({scale:g})')
    return f'<g transform="{" ".join(transforms)}">{body}</g>'


def line(d, color=GDK, width=2):
    return P(d, 'none', color, width)


def dot(x, y, r, color):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{color}"/>'


def plant(top, seed, count=6, depth=125, spread=1.05, weight=1.8):
    return wrap(top, roots(100, GY, seed, count, depth, spread, weight))


def banana():
    # Each blade unfurls from a different sheath of the false trunk.
    up = P('M86 233 Q104 158 92 79 L108 79 Q104 170 119 233Z', '#8B9D45')
    up += P('M86 233 Q99 160 92 79 Q109 142 97 233Z', GREEN)
    up += line('M94 230 Q111 184 102 102 M109 215 Q99 175 100 132', '#D5D882', 2)
    for x, y, angle, size, flip in [(98, 96, -74, .91, False), (99, 100, 70, .95, True),
                                    (102, 103, -38, .97, False), (99, 94, 35, .92, True),
                                    (97, 117, -105, .82, False), (106, 103, 110, .85, True)]:
        # Notches split the paddle into strips along its veins.
        leaf = P('M0 0 Q-32-24 -18-51 L-7-54 L-17-55 Q-12-78 12-86 Q27-71 21-57 L10-54 L20-52 Q17-41 11-32 L5-30 L10-29 Q0-15 0 0Z', GREEN)
        leaf += P('M0 0 Q-13-48 12-86 Q27-71 21-57 L10-54 L20-52 Q17-41 11-32 L5-30 L10-29 Q0-15 0 0Z', '#709841')
        leaf += line('M0 6 Q-14-48 11-82 M-4-31 L-17-40 M-4-39 L12-43 M1-60 L-10-66 M3-65 L18-69', PALE, 1.4)
        up += place(x, y, leaf, angle, size, flip)
    up += line('M101 111 C115 84 150 102 144 135 L138 183', GDK, 4)
    up += P('M139 176 Q119 187 138 209 Q155 186 139 176Z', '#9B3C4A')
    up += P('M138 179 Q132 190 138 209 Q115 179 138 179Z', '#D77161')
    # Successive hands curl up towards the leaves, with the inner fingers in front.
    for i in (2, 1, 0):
        for angle, size, color in [(-6, 1.1, '#E6AB31'), (-34, .94, '#F9CA43')]:
            fruit = P('M-2-3 C9-2 19-6 22-20 L26-19 Q30 3 7 10 Q-3 12 -2-3Z', color, '#AE7425', 1)
            fruit += line('M5 1 Q19-1 22-12', '#FFF1A4', 2) + line('M23-20 l2 1', BARK, 3)
            for side in (-1, 1):
                up += place(144-i*2, 129+i*19+side, fruit, angle*side+5, size-i*.09, side<0)
    down = roots(100, GY+8, 101, 10, 109, 1.28)
    return wrap(up, down + P('M82 230 Q100 272 123 230Z', '#BF955F', '#875E38', 1.5))


def blueberry():
    up = line('M98 231 Q80 137 44 96 M98 231 Q106 96 83 58 M101 231 Q111 175 150 124 M101 230 Q144 186 166 178', BARK, 3.5)
    up += line('M81 171 Q58 161 40 146 M95 106 Q119 75 140 78 M116 176 L114 138 M90 79 L51 58', BARK)
    for x, y, a in [(44, 96, -39), (48, 101, 18), (40, 146, -62), (57, 158, -13), (80, 171, -49),
                    (83, 58, -23), (83, 58, 27), (54, 58, -45), (94, 101, 41), (130, 79, 4),
                    (140, 78, 54), (142, 135, 29), (150, 124, 73), (115, 140, 4), (116, 174, -34),
                    (162, 180, 58), (134, 201, 80), (93, 208, -52), (54, 109, 70)]:
        up += blade(x, y, a, 32, 11, *(DEEP if a<0 else LIGHT), side=False)
    for x, y in [(51, 61), (65, 67), (138, 78)]:
        up += place(x, y, line('M0-3 v9', GRASS, 1.6) + P('M0 4 Q-11 8 -5 18 L-6 21 L0 19 L6 21 L5 18 Q11 8 0 4Z', '#FFF4E3', '#CF967F', 1.2))
    for x, y, scale in [(44, 98, 1), (92, 94, .91), (151, 124, 1.08), (50, 154, .96), (112, 165, .86)]:
        bunch = line('M-13 18 L0 0 L12 16 M0 0 V32', GRASS, 2)
        for j, (dx, dy) in enumerate([(-10, 13), (10, 11), (3, 29), (-3, 19)]):
            color = ['#536693', '#7187AC', '#3D4D7D', '#576CA1'][j]
            berry = dot(0, 0, 10.3, color) + line('M-7 0 Q-6-6 0-7', '#AFC0DC', 1.8)
            berry += P('M2 0 l2 3 4-1-2 3 1 3-4-2-3 2 1-4-2-2 3 1Z', '#2E375A')
            bunch += place(dx, dy, berry, j*67)
        up += place(x, y, bunch, 0, scale)
    return plant(up, 102, 8, 88, 1.4, 1.5)


def strawberry():
    up = ''
    for x, y, angle in [(48, 128, -33), (84, 78, -13), (147, 108, 19), (116, 138, 14)]:
        up += line(f'M99 232 Q{pt((100+x)/2, y+23)} {pt(x,y)}', GRASS, 3.2)
        for a in (-62, 62, 0):
            up += toothed(x, y, angle+a, .94 if a==0 else .77, LIGHT if a<0 else LEAF)
    up += line('M97 223 Q60 109 35 158 M100 217 Q106 72 165 147 M99 224 Q90 106 78 174 M79 145 Q53 85 33 92 M134 128 Q161 89 170 86', GDK, 2.6)
    for x, y in [(33, 92), (169, 86)]:
        up += star(x, y, 1, '#FFFBEC', '#D6BD95')
    for x, y, a, s, c in [(34, 155, 15, .88, '#C13B32'), (162, 144, -14, 1.04, '#C03B36'), (77, 171, -8, 1, '#E44F3D')]:
        fruit = P('M0 0 C-27-9 -31 14 -5 39 Q1 44 6 38 C31 11 26-7 0 0Z', c)
        fruit += P('M14 0 Q34 9 5 39 L0 41 Q20 18 14 0Z', '#A5302E')
        for i, n in enumerate((4, 5, 4, 3, 2, 1)):
            for j in range(n):
                fruit += line(f'M{pt((j-(n-1)/2)*6.8,6+i*5.6)} l.3 1.6', '#FFE2A0', 1.7)
        fruit += P('M0-2 L-17-8 L-10-1 L-23 4 L-6 3 L-2 11 L3 3 L16 7 L11 0 L20-5 L6-4 L3-11Z', GREEN)
        up += place(x, y, fruit, a, s)
    # A runner connects the crown to a second plant at soil level.
    up += line('M100 230 Q130 189 164 229', '#AB6648', 2.4)
    for a in (-56, 0, 54):
        up += toothed(164, 230, a, .51, LIGHT)
    return wrap(up, roots(100, GY, 103, 7, 82, 1.3)+roots(164, GY, 104, 4, 51, .72, 1.3))


def orchard_tree(branches, fans, seed, long=False):
    r = random.Random(seed)
    tree = P('M89 234 Q98 195 94 148 L105 148 Q104 203 111 234Z', BARK)
    tree += line(branches, BARK, 5)
    for x, y, angle in fans:
        for a in (-65, 74, -21, 29):
            length = r.uniform(40, 52) if long else r.uniform(29, 39)
            tree += blade(x, y, angle+a+r.randint(-8, 8), length, 10 if long else 12,
                          *r.choice([LEAF, DEEP, LIGHT]), side=False)
    return tree


def citrus(lemon):
    # Sharper, open crown on the lemon, low and rounded on the orange.
    if lemon:
        wood = 'M99 163 Q87 134 49 118 M99 154 Q100 123 80 64 M99 161 L128 83 M109 132 L155 123 M79 138 L49 89'
        fans = [(49, 118, -24), (80, 64, -18), (128, 83, 24), (155, 123, 54), (49, 89, -34), (90, 108, 8), (112, 130, 40)]
        fruit = P('M0 0 C-3 10 -20 5 -18 28 Q-17 43 -4 46 L0 50 Q3 51 5 45 C25 37 22 9 6 6 L3 0Z', '#F2CB45', '#C08F24', 1.3)
        fruit += P('M12 10 Q30 34 3 46 Q18 35 12 10Z', '#DFAB2F')
        fruit += line('M-12 29 Q-14 15 -4 12', '#FFF4AF', 3)
        crop = [(49, 117, 22, 1), (90, 88, -10, .78), (131, 74, 16, .96), (145, 130, -19, 1.02), (74, 142, -6, .81)]
        blooms = [(42, 84), (114, 101), (150, 111)]
    else:
        wood = 'M99 160 Q71 126 44 131 M99 155 L65 84 M99 165 L101 65 M101 153 L132 78 M100 168 Q120 129 154 130'
        fans = [(44, 131, -45), (65, 84, -34), (101, 65, 4), (132, 78, 25), (154, 130, 54), (139, 114, 2), (96, 117, -19), (62, 125, 1), (127, 144, 88)]
        fruit = dot(0, 18, 19, '#E9872C') + P('M8 1 C26 8 22 39 -4 36 Q18 33 8 1Z', '#CB5F21')
        fruit += line('M-13 17 Q-12 8 -5 6', '#FFD58D', 2.7)
        fruit += dot(-7, 26, 1.3, '#CC6223')+dot(-3, 28, 1, '#CC6223')+dot(-6, 22, 1, '#CC6223')
        crop = [(46, 130, 0, 1.02), (82, 121, -8, .83), (69, 80, 0, .92), (120, 90, 0, 1.1), (155, 125, 0, 1.14), (112, 138, 0, .85)]
        blooms = [(100, 68), (41, 108), (148, 88)]
    up = orchard_tree(wood, fans, 5 if lemon else 16)
    for x, y in blooms:
        up += star(x, y, .73, '#FFF8D9', '#DAB78F')
    for x, y, a, s in crop:
        cap = line('M0-8 L1 2', GDK, 2.5)+P('M0 0 L-9 3 L-3 4 L1 2 L6 6 L5 2 L9 0Z', DARK)
        up += place(x, y, fruit+cap, a, s)
    return plant(up, 105 if lemon else 106, 8, 127 if lemon else 137, 1.04, 2.4)


def grape():
    up = twinepole(102, 234, 29)
    up += line('M93 232 Q72 188 98 140 Q111 100 100 61 M99 137 Q139 90 171 89 M103 83 Q70 79 34 117 M93 152 Q49 143 32 164', BARK, 5)
    up += line('M102 65 C126 44 148 73 163 59 S160 31 153 44 Q150 52 158 50 M55 100 Q8 106 17 75 C23 58 39 74 32 82 Q26 88 23 80 M142 99 Q193 100 180 126 Q164 135 169 118', GRASS, 2)
    for x, y, a, s in [(102, 78, -32, 1.08), (104, 85, 32, .94), (48, 109, 6, .8), (146, 97, 21, .72), (99, 132, -19, .72), (54, 152, -58, .65), (122, 129, 57, .91)]:
        up += palm(x, y, a, s, *(LIGHT if a<0 else LEAF))
    for x, y, angle, s in [(51, 104, 10, 1), (143, 113, -9, 1.2), (77, 148, -7, .91)]:
        bunch = line('M0-10 V18 L16 28 M0 14 L-18 27', GREEN, 3)
        for i, n in enumerate((3, 4, 3, 2, 1)):
            for j in range(n):
                cx, cy = (j-(n-1)/2)*12, 17+i*11+(j%2)*3
                bunch += dot(cx, cy, 8.2, ['#514065', '#784673', '#59365B', '#8C5675'][(i+j*3)%4])
                bunch += dot(cx-2.7, cy-3, 1.9, '#CD9CB2')
        up += place(x, y, bunch, angle, s)
    return plant(up, 107, 7, 129, 1.04, 2.3)


def mango():
    wood = 'M99 158 L51 104 M98 147 L89 63 M101 156 L133 71 M102 155 L147 109 M66 120 L53 68'
    fans = [(51, 104, -97), (89, 63, -42), (133, 71, 25), (147, 109, 105), (61, 85, -40), (89, 101, 169), (123, 99, 76)]
    up = orchard_tree(wood, fans, 36, True)
    for a in (-68, -29, 17):
        up += blade(96, 63, a, 40, 7, '#C77A45', '#A95836', '#E8BB87', False)
    spray = line('M0 10 V-25 M0-8 L-13-16 M0 0 L13-13 M0-14 L8-21 M0 1 L-10-7', '#AD7844', 1.7)
    for x, y in [(-13, -16), (-10, -7), (0, -25), (0, -18), (8, -21), (13, -13), (7, -9), (0, -9)]:
        spray += flower(x, y, .33, '#F4B493')
    up += place(55, 66, spray, -19)
    fruit = P('M0 0 C-23-1 -24 28 -10 46 Q-6 51 -7 55 C26 52 23 2 0 0Z', '#ECA539', '#AE592A', 1)
    fruit += P('M0 0 Q-17 0 -18 18 Q4 8 16 23 Q15 1 0 0Z', '#CB5B37')
    fruit += P('M16 19 Q15 45 -7 55 Q20 53 16 19Z', '#C77624')
    fruit += line('M-11 31 Q-16 14 -6 8', '#FFE09A', 2.6)
    for x, y, a, s in [(52, 116, 9, 1.1), (124, 82, -12, .86), (89, 134, -14, .96), (148, 123, -18, 1.15)]:
        up += place(x, y, line('M-3-21 Q3-14 0 1', '#6F7332', 2.4)+fruit, a, s)
    return plant(up, 109, 9, 131, 1.04, 2.3)


def pineapple():
    def rosette(angles):
        leaves = ''
        for a, h in angles:
            leaf = P('M0 0 Q-19-54 0-100 Q12-50 7 0Z', GREEN)
            leaf += P('M1 0 Q-6-67 0-100 Q14-54 7 0Z', '#3C6743')
            leaf += line('M2-3 Q-6-62 0-95', '#B0CB80', 1.4)
            leaves += place(0, 0, leaf, a, h)
        return leaves

    up = place(100, 231, rosette([(-29, 1.43), (27, 1.34), (-45, 1.19), (48, 1.11), (-60, 1.01), (65, 1)]))
    up += line('M100 230 V146', GREEN, 9)
    up += place(100, 81, rosette([(-47, .55), (49, .62), (-22, .69), (21, .73), (-3, .68)]))
    up += P('M69 102 Q72 73 101 74 Q132 73 132 105 L132 139 Q131 167 99 167 Q68 167 68 140Z', GOLD, '#A06A26', 2)
    for i in range(8):
        n = (3, 4, 5, 4, 5, 4, 5, 4)[i]
        for j in range(n):
            x = 100+(j-(n-1)/2)*12
            eye = P('M0-7 L6-3 V4 L0 8 L-6 4 V-3Z', '#E1A22E' if x>110 else '#EEC34D', '#AC7228', 1)
            eye += P('M-5 0 L0 3 L5 0 L0 6Z', '#B27324') + line('M-3-2 L0-4 L3-2', '#FFE280', 1.3)
            up += place(x, 83+i*10.5, eye)
    up += place(100, 230, rosette([(-70, .76), (73, .83), (-43, .94), (41, .9), (-17, .81), (12, .64)]))
    return plant(up, 110, 9, 76, 1.35, 1.6)


def watermelon():
    up = line('M100 231 Q132 195 113 149 Q93 123 57 160 Q17 187 32 218 M107 184 Q75 157 62 109 M116 151 Q132 126 163 121', GREEN, 4)
    up += line('M62 110 C30 98 13 123 28 132 Q42 135 40 119 Q31 116 32 124 M135 130 C166 101 195 136 172 145 Q159 148 164 136', GRASS)
    # Deep sinuses distinguish the vine from the pumpkin and cucumber.
    lobe = P('M0 0 Q-12 4 -23-4 L-15-6 L-27-12 L-27-20 L-7-13 L-22-29 L-17-37 L-7-32 L-5-21 L-6-41 L1-52 L8-42 L4-24 L11-34 L21-35 L23-25 L8-14 L27-19 L29-11 L16-6 L22-3 Q9 4 0 0Z', GREEN)
    lobe += line('M0 0 L0-44 M0-6 L-17-30 M0-5 L18-29 M0-3 L-21-13 M0-3 L21-12', PALE, 1.2)
    for x, y, a, s in [(65, 121, -25, .98), (79, 141, 17, 1.12), (60, 160, -42, .95), (141, 130, 16, 1.09), (124, 149, 62, .87), (52, 212, -70, .65)]:
        up += place(x, y, lobe, a, s)
    up += flower(124, 119, 1.12, '#EBB534') + flower(46, 160, .79, '#EFC548')
    up += line('M111 164 Q156 148 161 178', GDK, 3.5)
    melon = '<ellipse rx="55" ry="36" fill="#8EB557" stroke="#436C33" stroke-width="2"/>'
    for i in (-2, -1, 0, 1, 2):
        y = i*16
        melon += P(f'M-54 0 C-39 {y*1.4-6} 38 {y*1.35-6} 54 0 C35 {y*1.25+6} -37 {y*1.28+6} -54 0Z', '#386735')
    melon += line('M-40-16 Q-27-29 -10-29', '#CFE990', 2.7)
    up += place(113, 192, melon, -9)
    return plant(up, 111, 6, 118, 1.23)


def pomegranate():
    up = line('M94 231 Q98 157 50 85 M100 232 Q88 141 109 61 M106 232 Q111 143 151 97', BARK, 5)
    up += line('M84 154 L39 132 M70 118 L70 64 M106 79 L139 52 M99 128 L80 104 M117 169 L159 140 M133 122 L121 99', BARK, 3)
    for x, y, a in [(50, 85, -38), (71, 73, 9), (109, 61, -21), (139, 52, 29), (151, 97, 23), (39, 132, -27),
                  (78, 144, 13), (92, 176, -65), (121, 99, -25), (159, 140, 60), (129, 146, 35), (96, 119, -20)]:
        for j in (-59, 9, 62):
            up += blade(x, y, a+j, 32 if j==9 else 25, 7.5, *(LIGHT if j<0 else LEAF), side=False)
    for x, y in [(46, 78), (103, 61), (162, 113)]:
        up += star(x, y, .9, '#E45833', '#B63928', 6)
    for x, y, a, s in [(50, 147, 19, 1), (88, 111, -8, .85), (134, 82, -24, .72), (145, 159, -12, 1.14)]:
        fruit = line('M0-31 V-17', BARK, 2.6)
        fruit += P('M-7 16 L-10 28 L-3 25 L0 31 L4 25 L10 28 L6 16Z', '#A43427')
        fruit += P('M0-20 C30-20 31 17 7 21 L-6 21 C-30 18 -31-20 0-20Z', '#BB3C35')
        fruit += P('M12-17 Q38 8 4 22 Q22 13 12-17Z', '#963033')
        fruit += line('M-14 3 Q-17-9 -7-13', '#ED9B77', 3)
        up += place(x, y, fruit, a, s)
    return plant(up, 112, 8, 132, 1.15, 2.1)


def toothed(x, y, a, s, colors):
    half = 'M0 0 L7-3 7-6 13-7 12-10 18-13 16-16 21-20 18-22 21-27 17-28 18-34 14-34 14-40 10-39 9-44 6-43 0-51Z'
    leaf = P(half, colors[0], x='transform="scale(-1 1)"')+P(half, colors[1])
    leaf += line('M0 0 V-46 M-14-13 L0-7 L14-13 M-17-21 L0-13 L17-21 M-16-27 L0-20 L16-27 M-11-35 L0-28 L11-35', PALE, 1.1)
    return place(x, y, leaf, a, s)


def blossom_spike(x, y, angle, color, highlight, scale=1):
    spike = line('M0 12 V-40', GREEN, 2)
    for i in range(5):
        for side in (-1, 1):
            petal = P('M0 0 C3-9 9-13 10-10 Q12-7 7-5 Q17-8 14-3 Q12 2 0 0Z', color)
            petal += line('M3-2 l6-2', highlight, 1.5)
            spike += place(0, -i*9, petal, side*3, 1.03-i*.14, side<0)
    return place(x, y, spike, angle, scale)


def basil():
    up = line('M100 231 Q108 136 96 53 M102 183 Q142 150 150 103 M101 164 Q55 131 52 81', GREEN, 4.5)
    up += blossom_spike(96, 58, -4, '#D8ABC2', '#FFF9E7', 1.02)
    # Broad paired leaves with curved, cupped side veins.
    for x, y, s, a in [(96, 61, .72, 52), (99, 91, 1.04, 60), (52, 87, .86, 43),
                    (148, 108, .92, 44), (58, 113, 1.03, 71), (138, 133, .97, 79),
                    (102, 136, 1.14, 53), (101, 174, 1.16, 82), (101, 202, .83, 72)]:
        for side in (-1, 1):
            c, d = LIGHT if (x+side)%3==0 else LEAF
            leaf = P('M0 0 C-23-4 -22-30 -5-42 L0-49 Q23-27 16-11 Q13-2 0 0Z', c)
            leaf += P('M0 0 Q-6-24 0-49 Q23-27 16-11 Q13-2 0 0Z', d)
            leaf += line('M0 1 Q-6-24 0-45 M-2-9 Q-10-11 -14-21 M-2-10 Q8-13 14-20 M-3-21 Q-10-24 -12-31 M-3-21 Q7-24 11-31', PALE, 1.15)
            up += place(x, y, leaf, side*(a+side*5), s, side==1)
    return plant(up, 115, 6, 119, 1.1)


def mint():
    up = line('M99 231 Q99 159 82 72 M98 208 Q126 161 145 104 M98 227 Q44 176 42 137', '#547B46', 3.6)
    up += blossom_spike(82, 72, -9, '#AC84AD', '#ECD3D4', 1.21)
    up += blossom_spike(145, 104, 17, '#926A98', '#E8C8DA', 1.03)
    for x, y, s, a in [(82, 80, .63, -10), (88, 107, .78, -7), (92, 139, .91, -7), (96, 172, 1, -5),
                    (144, 110, .7, 14), (133, 140, .8, 15), (119, 172, .91, 12), (43, 151, .78, -14),
                    (64, 188, .77, -19), (98, 211, .92, 2)]:
        for side in (-1, 1):
            up += toothed(x, y, a+side*(58 if y<140 else 74), s, DEEP if side<0 else LEAF)
    # The rhizome emerges again some distance from its parent.
    up += line('M165 230 L169 195', GREEN, 2.4)
    for a in (-51, 37):
        up += toothed(168, 202, a, .59, LIGHT)
    down = roots(100, GY, 116, 6, 98) + roots(165, GY, 117, 4, 60, .7, 1.2)
    down += line('M100 230 Q115 261 134 255 Q159 256 165 230', '#CCA672', 5)
    down += line('M115 246 l-4 6 M133 252 l1 7 M153 245 l5 6', BARK, 1.7)
    return wrap(up, down)


def parsley():
    up = ''
    leaf = P('M0 0 Q-11 0 -15-9 L-11-9 L-17-17 L-10-16 L-12-23 L-6-20 L-5-29 L-2-28 L0-35 L4-28 L7-29 L6-18 L14-22 L11-15 L18-16 L12-8 L16-8 Q8 1 0 0Z', GREEN)
    leaf += line('M0 1 V-26 M0-4 L-10-13 M0-4 L11-13', PALE, 1.1)
    for x, y, a, s in [(63, 144, -35, .94), (143, 148, 36, .95), (109, 119, 12, 1),
                    (73, 100, -20, .93), (49, 188, -58, .77), (149, 188, 52, .73), (101, 173, 0, .9)]:
        up += line(f'M100 231 Q{pt(100+(x-100)*.24,y+36)} {pt(x,y)}', GRASS, 3.3)
        fan = line('M0 4 V-41 M0-8 L-23-24 M0-8 L23-24', GRASS, 2.7)
        for u, v, ang in [(0, -36, 0), (-17, -20, -57), (17, -20, 57)]:
            for off in (-37, 37, 0):
                fan += place(u, v, leaf, ang+off, .65 if off else .98)
        up += place(x, y, fan, a, s)
    tap = P('M94 231 Q105 319 99 377 Q110 321 106 230Z', RT)
    return wrap(up, tap+roots(100, GY, 118, 5, 111, .86, 1.5))


def oregano():
    up = ''
    for x, y, a in [(54, 113, -24), (85, 70, -9), (139, 86, 16), (155, 143, 34), (105, 123, 6), (58, 160, -39)]:
        length = math.hypot(x-100, y-GY)
        angle = math.degrees(math.atan2(x-100, GY-y))
        stem = line(f'M0 1 V-{f(length)}', '#87653A', 2.8)
        for i in range(5):
            for side in (-1, 1):
                stem += blade(0, -length*(.2+i*.16), side*(64+i*4), 31-i*2.6, 12-i, *(LIGHT if i%2 else LEAF), side=False)
        up += place(100, GY, stem, angle)
        spray = line('M0 6 V-21 M0 1 L-13-10 M0 1 L13-10', '#8C6740')
        for u, v in [(-13, -9), (13, -9), (0, -20)]:
            tuft = P('M0 3 Q-10-2 -8-11 L-2-8 L0-16 L4-8 L9-11 Q9 0 0 3Z', '#905269')
            for j in range(3):
                tuft += flower(5*j-5, -10-j%2*6, .5, '#EBA6B6' if j%2 else '#D588A1')
            spray += place(u, v, tuft, u*2)
        up += place(x, y, spray, a)
    return plant(up, 119, 8, 93, 1.22, 1.45)


def rosemary():
    up = ''
    for x, y in [(31, 135), (57, 69), (97, 33), (151, 72), (168, 130), (120, 116), (79, 128)]:
        length = math.hypot(x-100, y-GY)
        angle = math.degrees(math.atan2(x-100, GY-y))
        sprig = line(f'M0 1 V-{f(length)}', BARK, 3.6)
        sprig += line(f'M0-{f(length*.48)} V-{f(length)}', DARK, 2)
        for i in range(int(length*.073)):
            v = -length+7+i*10
            for side in (-1, 1):
                needle = P('M0 0 Q-5-10 -1-28 Q4-20 0 0Z', '#366044') + line('M0-1 L-1-24', '#A9BD8C', 1)
                sprig += place(0, v, needle, side*(19+min(i, 5)*6), .66 if i<2 else .93)
            if i in (1, 3, 4) and y<135:
                side = -1 if (i+x)%2 else 1
                sprig += place(0, v, P('M0 0 Q-13-6 -8-12 Q-3-13 -2-6 Q10-13 8-6 Q7 1 0 0Z', '#8C9DD0')+
                               line('M0-1 L-3-6', '#F3DDF7', 1.4), side*51, 1.18)
        up += place(100, GY, sprig, angle)
    return plant(up, 120, 7, 117, 1.03, 2.1)


def thyme():
    up = ''
    for x, y, a in [(30, 168, -44), (37, 121, -20), (74, 106, -11), (106, 90, 3), (139, 114, 21),
                  (164, 137, 21), (164, 179, 44), (106, 156, 2), (68, 155, -13)]:
        length = math.hypot(x-100, y-GY)
        angle = math.degrees(math.atan2(x-100, GY-y))
        twig = line(f'M0 2 V-{f(length)}', BARK, 2.2)
        for i in range(int(length/11)-1):
            for side in (-1, 1):
                twig += place(0, -length+7+i*10, P('M0 0 C-11-6 -4-18 0-18 Q10-8 0 0Z', GREEN if i%2 else '#648753'), side*(56+i%3*8))
        up += place(100, GY, twig, angle)
        up += blossom_spike(x, y, a, '#BA7795', '#FAD7D7', .74)
    return plant(up, 121, 8, 89, 1.34, 1.55)


def sage():
    up = line('M97 231 L105 76 M101 202 Q73 152 54 115 M104 172 Q143 121 151 79', '#687949', 4)
    for x, y, a, s in [(105, 83, 3, 1.38), (53, 115, -24, 1.11), (151, 82, 18, 1.01)]:
        up += blossom_spike(x, y, a, '#7C6094', '#DBBDDA', s)
    for x, y, a, s in [(104, 104, -35, .9), (104, 110, 32, .91), (53, 125, -35, .83), (148, 109, 44, .85),
                    (102, 151, -66, 1.12), (125, 138, 83, .8), (76, 161, -80, 1), (102, 180, 66, 1.18),
                    (101, 191, -45, 1.22), (103, 205, 95, 1.03), (99, 210, -83, 1.19), (100, 226, 23, 1.19)]:
        leaf = P('M0 0 C-1-13 -21-31 -11-55 Q-4-67 5-60 C25-45 7-15 0 0Z', SAGE, '#586F48', 1.1)
        leaf += P('M0-1 Q-5-28 1-62 C27-50 8-14 0-1Z', '#657F5A')
        leaf += line('M0 0 Q-4-31 0-57 M-1-16 L8-24 M-1-16 L-10-23 M-2-25 L11-34 M-2-25 L-12-32 M-2-35 L10-42 M-2-35 L-12-42 M-1-45 L6-51 M-1-45 L-9-50', '#CBDBAC', 1)
        up += place(x, y, leaf, a, s)
    return plant(up, 122, 6, 111, 1.2, 1.9)


def dill():
    up = line('M100 231 Q92 150 102 56 M96 158 Q62 132 42 101 M97 129 Q132 111 155 82 M99 200 Q151 149 150 136', GRASS, 3)
    for x, y, a, s in [(102, 56, 6, 1.68), (42, 101, -32, 1.31), (155, 82, 24, 1.28), (150, 136, 33, .91)]:
        up += umbel(x, y, a, s, ('#E5B429', '#DB9A23', '#F4CC49'), 9)
    plume = 'M0 0 V-66'
    for i in range(5):
        y = -8-11*i
        dx = 21-i*3
        for side in (-1, 1):
            plume += f'M0 {y} l{side*dx}-21'
            for j in (1, 2, 3):
                plume += f'M{pt(side*dx*j/4,y-21*j/4)} l{side*2}-12 m{-side*2} 12 l{side*9}-4'
    for x, y, a, s in [(96, 145, -11, .92), (97, 174, -54, 1.15), (98, 185, 33, 1.22), (96, 164, 12, .81),
                    (99, 217, -70, .97), (99, 221, 59, .94), (97, 200, -20, 1.06)]:
        up += place(x, y, line(plume, GREEN, 1.45), a, s)
    return plant(up, 123, 5, 123, .91, 1.5)


def pea_flower(x, y, angle, scale, color):
    petals = P('M0 0 Q-22-7 -13-18 Q-4-24 1-18 Q12-25 16-15 Q20-6 0 0Z', color, '#AF8191', 1.1)
    petals += P('M0 2 Q-16-15 0-10 Q13-13 0 2Z', '#D78CA8', '#A25E8B', 1)
    petals += line('M0-1 L-1-7', '#FFF3DC', 2)
    return place(x, y, petals, angle, scale)


def pinnate(x, y, angle, scale, pairs, lentil=False):
    stem = line(f'M0 0 V-{pairs*10+6}', GRASS, 2)
    for i in range(pairs):
        for side in (-1, 1):
            a = side*(69-i*4)
            pair = LIGHT if i%2==0 else LEAF
            if lentil:
                leaflet = P('M0 0 C-8-4 -5-21 0-21 C5-21 8-4 0 0Z', pair[0])
                leaflet += line('M0 0 V-16', pair[1], 1)
            else:
                leaflet = P('M0 0 Q-12-3 -8-14 L-5-13 L-5-19 L-2-17 L0-22 L3-17 L6-19 L5-13 L9-14 Q11-3 0 0Z', pair[0])
                leaflet += line('M0 0 V-16', PALE, 1)
            stem += place(0, -12-i*10, leaflet, a, 1-i*.05)
    tip = -pairs*10-6
    if lentil:
        stem += place(0, tip, line('M0 0 C-1-13 17-9 15-23 C13-34 -2-30 3-21 Q6-17 9-23', GRASS, 1.9))
    else:
        stem += place(0, tip, leaflet, 0, .76)
    return place(x, y, stem, angle, scale)


def legume_roots(seed):
    hair = roots(100, GY, seed, 7, 137, 1.04)
    # Attach each nodule to an actual root, even if the seed changes.
    nodes = re.findall(r'L([\d.]+),([\d.]+)', hair)
    for u, v in random.Random(seed).sample(nodes, 7):
        x, y = float(u), float(v)
        hair += dot(x+2, y, 3.5, '#DC9985')+dot(x-1, y+4, 2.7, '#ECB398')
    return hair


def chickpeas():
    up = line('M100 232 Q91 141 105 79 M97 178 Q76 140 58 93 M99 151 Q131 140 141 108 M98 204 Q135 172 158 167', GDK, 3.2)
    for x, y, a, s in [(102, 88, -8, 1.06), (102, 98, 37, .98), (58, 94, -24, .78), (65, 109, 7, .74),
                    (82, 150, -62, .97), (139, 111, 24, .92), (135, 127, -7, .79),
                    (96, 177, 28, .86), (99, 212, -64, .86), (147, 175, 50, .72)]:
        up += pinnate(x, y, a, s, 5)
    for x, y, a in [(81, 85, -12), (140, 87, 19), (48, 142, -28)]:
        up += pea_flower(x, y, a, .86, '#FFF7EC')
    # An open pod shows the little beak of a kabuli seed.
    seed = P('M-7-7 Q-5-14 0-8 C14-10 14 10 0 10 Q-14 9 -7-7Z', '#EFC887', '#AC7134', 1.1)
    seed += line('M-5 4 Q-8 0 -4-4', '#FFF2C4', 2.5)
    for x, y, a, s, opened in [(62, 100, 27, 1, False), (99, 109, 1, .89, True), (135, 127, -32, 1, False),
                            (71, 148, 23, 1.16, True), (124, 165, -17, 1.09, True)]:
        pod = line('M0-5 Q6 8 0 12', GREEN, 2.3)
        pod += P('M0 9 C27 13 12 42 -6 43 L-12 49 L-11 40 Q-24 19 0 9Z', LG, GDK, 1.6)
        if opened:
            pod += P('M0 12 Q19 13 5 34 Q-8 48 -13 30 Q-15 20 0 12Z', '#E0DF9F')
            pod += place(-2, 27, seed, -24, 1.2)
        else:
            pod += line('M-9 32 Q-12 22 -3 17 M3 12 Q16 26 -7 41', '#D8E798', 1.9)
        pod += P('M0 6 L-12 14 L-4 12 L-3 19 L3 12 L12 14Z', GDK)
        up += place(x, y, pod, a, s)
    return wrap(up, legume_roots(125))


def lentils():
    up = line('M99 232 Q101 140 77 95 M100 230 Q131 170 132 125 M99 175 Q85 144 56 141 M94 151 Q117 129 120 77 M122 177 Q146 164 161 156', GREEN, 2.8)
    for x, y, a, s in [(78, 100, -24, .92), (80, 110, 9, .85), (120, 95, 12, .97), (130, 129, 39, .84),
                    (61, 142, -35, .77), (99, 169, 26, .85), (88, 163, -59, .82),
                    (147, 163, 15, .76), (99, 207, -54, .91), (112, 205, 54, .83)]:
        up += pinnate(x, y, a, s, 5, True)
    for x, y in [(83, 99), (121, 105), (48, 150), (155, 153)]:
        up += pea_flower(x, y, -22, .64, '#B6A7D9')+pea_flower(x+10, y+6, 25, .51, '#EBE0F4')
    for x, y, a, s in [(73, 97, 28, 1), (119, 112, -35, .89), (102, 140, 22, 1.1), (62, 145, 26, 1.05), (132, 165, -21, 1.02)]:
        pod = line('M0-10 V6', GREEN, 2)
        pod += P('M0 3 Q19 11 10 34 L2 46 Q-16 38 -11 16 Q-10 8 0 3Z', '#D9B873', '#967032', 1.3)
        pod += P('M0 6 Q-22 27 2 43 Q19 15 0 6Z', '#FFE1A2')
        for v in (17, 32):
            pod += dot(0, v, 6.5, '#C65D34')+dot(-1, v-1, 5.4, '#E78541')
            pod += line(f'M-4 {v} q0-4 4-4', '#FFBB74', 1.5)
        up += place(x, y, pod, a, s)
    return wrap(up, legume_roots(126))


ORCHARD = {
    'banana': banana, 'blueberry': blueberry, 'strawberry': smaller(strawberry, .94),
    'lemon': lambda: citrus(True), 'orange': smaller(lambda: citrus(False), .97),
    'grape': smaller(grape, .98), 'mango': smaller(mango, .94), 'pineapple': smaller(pineapple, .95),
    'watermelon': watermelon, 'pomegranate': pomegranate,
    'basil': smaller(basil, .97), 'mint': smaller(mint, .93), 'parsley': smaller(parsley, .91),
    'oregano': oregano, 'rosemary': rosemary, 'thyme': smaller(thyme, .96), 'sage': sage,
    'dill': smaller(dill, .93), 'chickpeas': smaller(chickpeas, .95), 'lentils': smaller(lentils, .96),
}


def portrait(draw):
    # Let all the little veins and root hairs inherit the same pen from the SVG.
    pen = ' stroke-linecap="round" stroke-linejoin="round"'
    body = draw().replace(pen, '').replace(' ></path>', '/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 420" aria-hidden="true"{pen}>{body}</svg>'


if __name__ == '__main__':
    for name, draw in ORCHARD.items():
        save(f'plants/{name}.svg', portrait(draw))
