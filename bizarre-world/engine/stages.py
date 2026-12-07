"""Reusable stages (set + light + sky) for Bizarre World shots. Subclass one per shot and add cast/plan/props:

    class S01(stages.YardShot):
        name, dur = "S01", 3.0
        def cast(self, t): ...           # [(Fig, pose)]
        def plan(self, t, parts): ...    # kit.fig_plan(...) / kit.fixed(...)

Sets come from sets_ep (EP001) and grow with every episode: when an episode builds a new location, add it here as a
new stage (new set_name!) so later episodes can reuse it. env_scene caches by set_name - change the content, change the name.
"""
import math

import numpy as np

import kit
from kit import *  # noqa: F401,F403  (SE, Mt/My/Mx/Mz/Ms, C, materials, DShot ...)
from kit import DShot, SE
from r3d2 import MAT_BRICK

WY = SE.WALK_Y
PATH_Y = SE.YARD_FLOOR["path"]          # walking height on Grandma's garden path
SY = SE.YARD_Y                          # school yard floor


def city_extras(sc):
    """V2: a busier, more detailed town around the EP001 bank street (upper floors, more shops, skyline, street furniture).
    Everything new stands against the facades (z ~ -9) or outside the action zones, so no blocking changes."""
    B = SE.box
    BR, PL, WY_ = 2.4, 0.8, SE.WALK_Y
    HS = 9 * BR + PL
    rng = np.random.default_rng(21)
    flowers = ((232, 70, 90), (250, 200, 40), (240, 120, 180), (250, 250, 250))

    def upper(x0, x1, wall, floors=2):
        y0 = HS + PL
        for f in range(floors):
            yb = y0 + f * 10.0
            B(sc, x0, yb, -30, x1, yb + 10.0, -10.0, wall, 0.4, MAT_BRICK, step=8.0)
            n = int((x1 - x0) // 7)
            for k in range(n):
                wx = x0 + (x1 - x0) * (k + 0.5) / n
                B(sc, wx - 2.0, yb + 2.4, -10.2, wx + 2.0, yb + 8.2, -9.6, SE.WHITE, 0.6)
                B(sc, wx - 1.6, yb + 2.8, -9.75, wx + 1.6, yb + 7.8, -9.5, (130, 170, 205), 0.95, MAT_GLASS, r=0.03)
                B(sc, wx - 0.12, yb + 2.8, -9.7, wx + 0.12, yb + 7.8, -9.45, SE.WHITE, 0.6)
                B(sc, wx - 2.1, yb + 1.6, -10.0, wx + 2.1, yb + 2.4, -8.8, (150, 96, 58), 0.5)        # flower box
                for j in range(5):
                    sc.add("sph", (), Mt(wx - 1.6 + 0.8 * j, yb + 2.7, -9.4) @ Ms(0.42), flowers[(k + j + f) % 4], 0.6)
        top = HS + PL + floors * 10.0
        B(sc, x0 - 0.6, top, -30, x1 + 0.6, top + 1.2, -9.4, SE.WHITE, 0.6)                            # cornice
        for k in range(int((x1 - x0) // 9)):
            B(sc, x0 + 3 + 9 * k, top + 1.2, -24, x0 + 5 + 9 * k, top + 4.5, -21, (120, 70, 60), 0.5)  # chimneys

    upper(-62.0, -26.0, (214, 170, 130))
    upper(26.0, 62.0, (150, 176, 204))
    SE._shop(sc, -104.0, -62.0, -10.0, C("#E9C46A"), C("#264653"), "CAFE")
    SE._shop(sc, 62.0, 104.0, -10.0, C("#F4A3B5"), C("#6A4C93"), "TOYS")
    upper(-104.0, -62.0, (190, 120, 96), floors=3)
    upper(62.0, 104.0, (226, 214, 190), floors=1)
    # skyline: towers behind the street (gives the town depth when the camera looks up)
    for k, x in enumerate(range(-180, 190, 26)):
        hgt = rng.uniform(45, 95)
        z0 = rng.uniform(-95, -60)
        col = [(196, 204, 214), (214, 200, 180), (170, 186, 204), (226, 222, 214)][k % 4]
        B(sc, x - 10, 0, z0 - 16, x + 10, hgt, z0, col, 0.5, MAT_MATTE)
        for yb in np.arange(8.0, hgt - 4, 6.0):
            B(sc, x - 9, yb, z0 - 0.3, x + 9, yb + 2.6, z0 + 0.2, (120, 150, 186), 0.95, MAT_GLASS, r=0.02)
        B(sc, x - 10.4, hgt, z0 - 16.4, x + 10.4, hgt + 1.0, z0 + 0.4, (120, 124, 132), 0.5, MAT_MATTE)
    # street furniture against the facades (behind every actor)
    for x in (-58.0, -30.0, 30.0, 58.0, -98.0, 98.0):
        sc.add("cyl", (1.0, 0.8, 1.8, 16), Mt(x, WY_ + 0.9, -8.6), (150, 96, 58), 0.5)                    # planter
        sc.add("sph", (), Mt(x, WY_ + 2.6, -8.6) @ Ms(1.3, 1.1, 1.3), C("#3E9B3C"), 0.35, mat=MAT_MATTE)
        for j in range(4):
            a = j * 1.57 + 0.4
            sc.add("sph", (), Mt(x + 0.9 * math.cos(a), WY_ + 3.2, -8.6 + 0.9 * math.sin(a)) @ Ms(0.35), flowers[j], 0.6)
    for x in (-40.0, 44.0):                                                                          # bins
        sc.add("cyl", (0.9, 0.8, 2.6, 16), Mt(x, WY_ + 1.3, -8.8), (40, 120, 80), 0.6)
        sc.add("cyl", (1.0, 1.0, 0.3, 16), Mt(x, WY_ + 2.75, -8.8), (30, 90, 60), 0.6)
    for x in (-48.0, 50.0):                                                                          # A-board menus
        for s_ in (-1, 1):
            sc.add("box", (2.2, 3.4, 0.2, 0.05), Mt(x, WY_ + 1.6, -8.4 + s_ * 0.5) @ Mx(s_ * 12), (40, 40, 44), 0.5)
        sc.add("box", (1.6, 0.18, 0.1, 0.02), Mt(x, WY_ + 2.6, -7.75) @ Mx(12), (250, 250, 248), 0.3, shadow=False)
        sc.add("box", (1.2, 0.18, 0.1, 0.02), Mt(x, WY_ + 2.0, -7.67) @ Mx(12), (250, 250, 248), 0.3, shadow=False)
    for x in (-36.0, -33.0, 36.0 - 0.0):                                                             # bike rack hoops
        sc.add("tube", (1.1, 0.95, 0.15, 0.0, math.pi, 12), Mt(x, WY_, -8.2) @ Mx(90) @ Mz(0), (70, 74, 80), 0.8)
    sc.add("box", (1.6, 3.0, 1.2, 0.2), Mt(-30.0, WY_ + 1.5, 6.6), (214, 48, 60), 0.7)                # post box (kerb, by the bank)
    sc.add("box", (1.7, 0.4, 1.3, 0.1), Mt(-30.0, WY_ + 3.2, 6.6), (180, 36, 46), 0.7)
    for x in (-90.0, -75.0, 88.0):                                                                    # kerb trees far from the action
        B(sc, x - 2.2, 0.0, 4.4, x + 2.2, 2.4, 8.4, (150, 150, 154), 0.5, MAT_BRICK, step=8.0)
        SE.tree(sc, x, 6.4, 0.8)
    # bus stop far left (shelter + sign)
    B(sc, -128, WY_, -8.0, -112, WY_ + 9.0, -7.6, (150, 196, 230), 0.95, MAT_GLASS, r=0.03)
    B(sc, -129, WY_ + 9.0, -9.0, -111, WY_ + 9.6, -3.0, (60, 64, 72), 0.7)
    sc.add("cyl", (0.18, 0.18, 11.0, 8), Mt(-108, WY_ + 5.5, 5.5), (70, 74, 80), 0.7)
    sc.add("cyl", (1.2, 1.2, 0.3, 20), Mt(-108, WY_ + 11.2, 5.5) @ Mx(90), (250, 200, 40), 0.7)


class YardShot(DShot):
    """Grandma's house and garden (front door, path, fence, flower beds)."""
    set_name = "yard"
    light = kit.L_DAY
    sky = kit.SKY_DAY
    shadow_center = (0, 0, 4)

    def build_set(self, sc):
        SE.yard(sc)


class DiningShot(DShot):
    """Family dining room / kitchen with a properly laid table (no ceiling net - that was EP002's world rule)."""
    set_name = "dining_v1"
    light = kit.L_IN
    sky = kit.SKY_IN
    shadow_center = (0, 0, 0)

    def build_set(self, sc):
        SE.dining(sc)
        del sc.prims[-5:]                  # EP001's plain plates / cups / jug ...
        kit.table_setting(sc)             # ... replaced by real tableware

    def camera(self, t):                   # almost no depth blur indoors - table props must read
        c = super().camera(t)
        c.ap = 0.008
        return c


class StreetShot(DShot):
    """Town street with the bank, shops, upper floors, skyline and street furniture."""
    set_name = "street_v1"
    light = kit.L_DAY
    sky = kit.SKY_DAY
    shadow_center = (-20, 0, 0)

    def build_set(self, sc):
        SE.bank_street(sc)
        city_extras(sc)


class SchoolShot(DShot):
    """School building and yard."""
    set_name = "school"
    light = kit.L_DAY
    sky = kit.SKY_DAY
    shadow_center = (0, 0, 6)

    def build_set(self, sc):
        SE.school(sc)
