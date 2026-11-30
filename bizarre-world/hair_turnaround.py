import sys, os, numpy as np, cv2, multiprocessing as mp
SRC, HERE = sys.argv[1], sys.argv[2]
sys.path.insert(0, SRC); sys.path.insert(0, HERE)
import mfig, lm_style
from lm_style import CAST
from r3d2 import Scene, Cam, Light, render, Mt
def one(a):
    who, ang = a
    sc = Scene()
    sc.add("box", (400, 1.0, 400, 0.1), Mt(0, -0.5, 0), (214, 200, 172), 0.3, layer=0)
    sc.add("box", (400, 200, 1.0, 0.1), Mt(0, 100, -30), (236, 226, 204), 0.2, layer=0)
    f = CAST[who]
    mfig.build(sc, f, mfig.pose(face="smile", t=0.9, yaw=ang))
    hy = (mfig.SHORT_TOP if f.short else mfig.HIP_TOP) + 1.6 + mfig.NECK_H + 1.07
    cam = Cam((0, hy + 2.2, 15.0), (0, hy + 0.2, 0), fov=22, ap=0.2)
    img = render(sc, cam, Light(key=(-0.5, 0.75, 0.6), key_i=2.6, fill_i=0.45, rim_i=1.2, exposure=0.78))
    h, w = img.shape[:2]; img = img[(h - w)//2:(h + w)//2]
    return cv2.resize(img, (320, 320), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    whos = sys.argv[3].split(",")
    jobs = [(w, a) for w in whos for a in (0, 50, 130, 180)]
    with mp.get_context("fork").Pool(4) as p: ims = p.map(one, jobs)
    rows = [np.hstack(ims[i:i+4]) for i in range(0, len(ims), 4)]
    cv2.imwrite(sys.argv[4], np.vstack(rows)); print(sys.argv[4])
