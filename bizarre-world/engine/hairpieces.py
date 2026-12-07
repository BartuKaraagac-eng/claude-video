"""Smooth molded hair with relief modeled into continuous surfaces."""
from functools import lru_cache

import numpy as np
from r3d2 import MAT_HAIR


STYLES = ("afro_compact", "bun_molded", "tails_molded", "dad_parted", "flat", "long", "swept", "bun", "tiko", "wavy", "loose_waves")


def quads(rings):
    rings = np.asarray(rings)
    next_vertex = np.roll(rings, -1, axis=1)
    return np.stack((rings[:-1], rings[1:], next_vertex[1:], next_vertex[:-1]), axis=2).reshape(-1,4,3)


def rounded_curls(points):
    """Sample the outer envelope of oval locks from the middle of the cap."""
    origin = np.array([0., .59, -.035])
    delta = points-origin
    distance = np.linalg.norm(delta,axis=-1)
    rays = delta/distance[...,None]
    envelope = distance.copy()
    # Nest staggered rows into the underlying dome; broaden the front curl.
    for count,latitude,phase in ((1,1.56,0),(6,1.23,.14),(11,.90,-.05),(16,.56,.14),(18,.23,-.04),(19,-.09,.12),(17,-.41,-.09),(14,-.69,.13)):
        for i in range(count):
            angle = phase+2*np.pi*i/count
            lat = latitude+.021*np.sin(2.3*i+phase)
            radial = np.array([np.sin(angle),0,np.cos(angle)])
            tangent = np.array([np.cos(angle),0,-np.sin(angle)])
            center = 1.50*np.cos(lat)*radial+np.array([-.045,1.59*np.sin(lat),0])
            axis = np.stack((tangent,[0,1,0],radial))
            radii = np.array([.33+.018*np.cos(i*2.7),.345+.023*np.sin(i*1.7),.35])
            if count==1:
                radii = np.array([.36,.34,.36])
            basis = axis.T/radii
            d = rays@basis
            c = center@basis
            aa = (d*d).sum(-1)
            proj = d@c
            disc = proj**2-aa*(c@c-1)
            hit = np.where(disc>0,(proj+np.sqrt(np.maximum(0,disc)))/aa,0)
            blend = np.maximum(.050-np.abs(envelope-hit),0)
            envelope = np.maximum(envelope,hit)+blend**2/.20
    return origin+rays*envelope[...,None]


@lru_cache(maxsize=None)
def meshes(style):
    a = np.arange(144)*2*np.pi/144
    u = np.linspace(0,1,55)[:,None]
    theta = np.pi*u/2
    front = .5+.5*np.cos(a)
    opening = np.clip((front-.43)/.49,0,1)
    opening *= opening*(3-2*opening)
    low, high, crown, width = {
        "loose_waves": (-2.45,.76,1.72,1.45),
        "flat": (-.42,.84,1.43,1.32),
        "long": (-1.20,.69,1.68,1.46),
        "swept": (-.51,.80,1.87,1.38),
        "bun": (-.63,.88,1.58,1.36),
        "tiko": (-.55,.68,1.68,1.40),
        "wavy": (-.71,.66,1.82,1.43),
        "afro_compact": (-.69,.75,2.13,1.51),
        "bun_molded": (-.69,.91,1.52,1.35),
        "tails_molded": (-.85,.68,1.81,1.40),
        "dad_parted": (-.59,.77,1.75,1.39),
    }[style]
    edge = low+(high-low)*opening
    dx = np.sin(theta)*np.sin(a)
    dz = np.sin(theta)*np.cos(a)
    dy = np.broadcast_to(np.cos(theta),dx.shape)
    if style == "afro_compact":
        relief = 0.
        edge += .075*np.cos(9*a+.7) + .038*np.sin(4*a)
        offset = -.065
    else:
        # Comb lines bend over the crown around an offset part.
        shift, twist, strands = {
            "loose_waves": (-.32,.52,11),
            "flat": (-.27,.55,13), "long": (.12,.32,10),
            "swept": (-.45,-1.34,8), "bun": (.08,-.65,14),
            "tiko": (-.14,.91,9), "wavy": (.18,-.77,7),
            "bun_molded": (.15,-.76,12),
            "tails_molded": (-.13,.61,10),
            "dad_parted": (.37,1.20,9),
        }[style]
        comb = np.arctan2(dx-shift,dz+.13)
        phase = strands*(comb+twist*dy+.12*np.sin(2*comb+3*u))
        distance_to_part = np.hypot(dx-shift,dz+.13)
        groove = (.5+.5*np.cos(phase))**3
        relief = .085 + np.minimum(1,distance_to_part/.31)*(.094-.16*groove+.038*np.cos(2*comb))
        edge += .075*np.cos(phase[-1]) + .13*np.sin(2*a+.5)*front**3
        offset = -.035
    # Dome reaches full head width above the temples, then turns down
    # nearly vertically. The lower lip folds inward into the cylinder.
    radius = width*np.sin(np.minimum(1,u/.70)*np.pi/2)**.92 * (1-(.135 if style == "afro_compact" else .055)*u**6)
    x = radius*np.sin(a)+relief*dx+offset*dy**2
    z = radius*np.cos(a)+relief*dz
    y = edge+(crown-edge)*dy+relief*dy
    if style == "loose_waves":
        lengths = u**3*(1-front**3)
        x += lengths*(.14*np.sin(8*u+2*a)+.14*np.sin(a))
        z -= .42*lengths
        y += .12*u**4*np.cos(7*a+.5)
        # Sculpt only the temples and sides; fade the layers into the back.
        temple = np.exp(-((np.abs(a-np.pi)-1.75)/.72)**4)
        sweep = a + .17*np.sin(2*np.pi*u-.6) + .16*u
        waves = .5+.5*np.cos(12*sweep+.45*np.sin(3*sweep))
        length = u**1.5*temple
        bulge = (.21*waves-.042)*length
        x += bulge*np.sin(a)
        z += bulge*np.cos(a) + length*.18*np.sin(1.7*np.pi*u)
        y += length*(.29-.53*waves)
    outer = np.stack((x,y,z),axis=-1)
    if style == "afro_compact":
        sculpt = rounded_curls(outer)
        fade = np.clip((1-u)/.12,0,1)
        outer += (sculpt-outer)*(fade**2*(3-2*fade))[...,None]
    outer[0] = outer[0].mean(axis=0)
    lip = np.stack((1.13*np.sin(a),edge+.045,1.13*np.cos(a)),axis=-1)
    pieces = [quads(np.concatenate((outer,lip[None])))]
    if style == "loose_waves":
        for side in (-1, 1):
            rings = []
            for t in np.linspace(.002,.998,38):
                taper = np.sin(np.pi*t)**.63
                cx = side*(.96+.44*np.sin(1.7*t))
                cz = .85+.22*np.sin(2*np.pi*t)-.56*t
                cy = 1.26-(2.22+.16*side)*t
                rings.append(np.column_stack((cx+.24*taper*np.sin(a),
                    np.full_like(a,cy),cz+.34*taper*np.cos(a))))
            pieces.append(quads(rings))
    if style == "bun_molded":
        pieces.append(lock(a,(.06,1.40,-1.43),(.05,-.38,-1.53),.78,.74,9))
    if style == "bun":
        pieces.append(lock(a,(0,2.24,-.93),(0,.93,-1.25),.61,.62,9))
    if style == "tails_molded":
        for side in (-1,1):
            pieces.append(lock(a,(side*1.14,1.16,-.52),(side*1.47,-1.00,-.92),.45,.46,7))
    return pieces


def lock(a, start, end, width, depth, ridges):
    """Tapered swept lobe with continuous molded strand grooves."""
    start, end = np.array(start), np.array(end)
    rings = []
    for u in np.linspace(.001,.999,24):
        x,y,z = start*(1-u)+end*u
        x += np.sign(end[0])*.25*np.sin(np.pi*u)
        z -= .16*np.sin(np.pi*u)
        cross = np.sin(np.pi*u)**.64 * (1+.075*np.cos(ridges*a+3*u))
        rings.append(np.column_stack((x+width*cross*np.sin(a),np.full_like(a,y),
                                      z+depth*cross*np.cos(a))))
    return quads(rings)


def draw(sc, style, transform, color, owner):
    for surface in meshes(style):
        world = surface @ transform[:3,:3].T + transform[:3,3]
        sc.faces(world, color, gloss=.34 if style == "afro_compact" else .42,
                 owner=owner, mat=MAT_HAIR)
