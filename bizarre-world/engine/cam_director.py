"""V10 camera: projected geometry fit, stable tracking, bounded lookahead and diagnostics."""
import math
import numpy as np
import r3d2
from core import Cam,Scene,build
FILL,ANGLE,ELEV,FOV=.70,15.,6.,36.
SAFE_TOP,SAFE_BOTTOM,SAFE_SIDE=.05,.09,.07
MIN_CAM_Y=.9

def figure_parts(fig,p):
    sc=Scene(); out=build(sc,fig,dict(p,hold_r=None,hold_l=None),owner=fig.name); head=np.asarray(out['head']); hands=tuple(np.asarray(out[k]) for k in ('hand_r','hand_l')); arrays=[pr[3].reshape(-1,3) for pr in sc.prims]; P=np.concatenate(arrays); lo=P[:,1].min(); parts={'all':P,'head_c':head,'hand_c':hands,'head':P[np.linalg.norm(P-head,axis=1)<1.9],'hair':P[P[:,1]>head[1]+.3],'feet':P[P[:,1]<lo+.9]}
    for k,h in zip(('hand_r','hand_l'),hands): parts[k]=P[np.linalg.norm(P-h,axis=1)<.75]
    return parts

def env_boxes(sc_env,min_top=.35,max_extent=60.):
    boxes=[]
    for pr in sc_env.prims:
        a=pr[3].reshape(-1,3); lo,hi=a.min(0),a.max(0); size=(hi-lo).max()
        if hi[1]>=min_top and .25<=size<=max_extent and pr[9]!=r3d2.MAT_GLASS: boxes.append((lo,hi))
    return tuple(np.array([b[i] for b in boxes]).reshape(-1,3) for i in (0,1))

def blocked(cam_pos,points,boxes,pad=.15):
    lo,hi=boxes; points=np.asarray(points).reshape(-1,3)
    if not len(lo): return 0.
    if np.any(np.all((cam_pos>=lo-pad)&(cam_pos<=hi+pad),axis=1)): return 1.
    hits=0
    for q in points:
        d=q-cam_pos; parallel=np.abs(d)<1e-9; valid=np.all(~parallel|((cam_pos>=lo-pad)&(cam_pos<=hi+pad)),axis=1); inv=1/np.where(parallel,1,d); a=(lo-pad-cam_pos)*inv; b=(hi+pad-cam_pos)*inv; near=np.where(parallel,-np.inf,np.minimum(a,b)).max(1); far=np.where(parallel,np.inf,np.maximum(a,b)).min(1); hits+=bool(np.any(valid&(near<=far)&(far>.02)&(near<.97)))
    return hits/max(1,len(points))

def frame_ratio(cam,P):
    pc=cam.cam(P); xy=cam.proj(pc); W,H=r3d2.W,r3d2.H
    return float(max(np.max(abs(xy[:,0]-W/2)/(W*(.5-SAFE_SIDE))),np.max((H/2-xy[:,1])/(H*(.5-SAFE_TOP))),np.max((xy[:,1]-H/2)/(H*(.5-SAFE_BOTTOM))))),float(pc[:,2].min())

def view_dir(yaw_deg,az_deg,elev_deg):
    a,e=np.radians([yaw_deg+az_deg,elev_deg]); return np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)])

def _fit(c,u,d,fov,P,min_y):
    def pos(x):
        p=c+u*x; p[1]=max(p[1],min_y); return p
    def ok(x):
        r,z=frame_ratio(Cam(pos(x),c,fov=fov,ap=0),P); return r<=1 and z>.3
    d=max(.5,d)
    if ok(d): return d,pos(d)
    low=d; high=d
    for _ in range(24):
        high*=1.2
        if ok(high): break
    for _ in range(12):
        mid=(low+high)/2
        if ok(mid): high=mid
        else: low=mid
    return high,pos(high)

class Director:
    def __init__(self,segments,boxes,fps=30,look_ahead=.5):
        self.segments=segments; self.fps=fps; self.look_ahead=look_ahead; self.ts=np.arange(int(round(segments[-1][1]*fps))+1)/fps; self.seg_id=np.array([self._seg(t) for t in self.ts]); plans=[self._plan(t) for t in self.ts]; n=len(plans); pos=[]; tgt=[]; fovs=[]; swings=[]; oc=[]; prev=0
        for k,p in enumerate(plans):
            if k==0 or self.seg_id[k]!=self.seg_id[k-1]: prev=0
            P=np.asarray(p['points']); c=np.asarray(p['center'],float); f=p.get('fov',FOV); los=p.get('los',P[:1]); floor=p.get('min_cam_y',MIN_CAM_Y)
            if p.get('fixed') is not None: x,c=map(lambda a:np.asarray(a,float),p['fixed']); step=0
            else:
                h=p.get('height') or np.ptp(P[:,1]); d=max(.5,h/(2*math.tan(math.radians(f/2))*p.get('fill',FILL))); best=None
                for s in sorted(set([0,prev,6,-6,12,-12,24,-24,36,-36]),key=lambda s:abs(s)+.65*abs(s-prev)):
                    u=view_dir(p['yaw'],p.get('az',ANGLE)+s,p.get('elev',ELEV)); _,candidate=_fit(c,u,d,f,P,floor); b=blocked(candidate,los,boxes); score=b*1000+abs(s)+.65*abs(s-prev)
                    if best is None or score<best[0]: best=(score,candidate,s)
                    if b==0: break
                _,x,step=best
            prev=step; pos.append(x); tgt.append(c); fovs.append(f); swings.append(step); oc.append(blocked(x,los,boxes))
        pos=np.array(pos); tgt=np.array(tgt); self.fov=np.array(fovs); self.avoid_swing=np.array(swings); self.ideal_occluded=np.array(oc); self.pos=pos.copy(); self.tgt=tgt.copy(); self.guard=np.zeros(n)
        # Symmetric finite window: constant-speed tracking has no phase lag; no smoothing across cuts.
        for k,p in enumerate(plans):
            if p.get('fixed') is not None: continue
            radius=max(1,int(p.get('tau',.25)*fps)); ids=np.arange(max(0,k-radius),min(n,k+radius+1)); ids=ids[self.seg_id[ids]==self.seg_id[k]]; w=(1-abs(ids-k)/(radius+1))**2; w/=w.sum(); self.pos[k]=w@pos[ids]; self.tgt[k]=w@tgt[ids]
        need=np.zeros(n)
        for k,p in enumerate(plans):
            if p.get('fixed') is not None: continue
            d=self.pos[k]-self.tgt[k]; length=max(.001,np.linalg.norm(d)); fit,_=_fit(self.tgt[k],d/length,length,self.fov[k],p['points'],p.get('min_cam_y',MIN_CAM_Y)); need[k]=max(0,fit-length)
        radius=int(look_ahead*fps)
        for k,p in enumerate(plans):
            if p.get('fixed') is not None: continue
            ids=np.arange(max(0,k-radius),min(n,k+radius+1)); ids=ids[self.seg_id[ids]==self.seg_id[k]]; self.guard[k]=max(need[ids]*(.5+.5*np.cos(np.pi*abs(ids-k)/(radius+1)))); d=self.pos[k]-self.tgt[k]; self.pos[k]+=d/max(.001,np.linalg.norm(d))*self.guard[k]; self.pos[k,1]=max(self.pos[k,1],p.get('min_cam_y',MIN_CAM_Y))
            # If smoothing introduces an obstruction, fall back to the verified ideal, not an unsafe interpolated pose.
            los=p.get('los',p['points'][:1]); r,z=frame_ratio(Cam(self.pos[k],self.tgt[k],fov=self.fov[k]),p['points']); b=blocked(self.pos[k],los,boxes)
            if r>1.001 or z<=.3 or b>oc[k]: self.pos[k]=pos[k]; self.tgt[k]=tgt[k]
        self.final_occluded=np.array([blocked(self.pos[k],p.get('los',p['points'][:1]),boxes) for k,p in enumerate(plans)]); self.final_frame_ratio=np.array([frame_ratio(Cam(self.pos[k],self.tgt[k],fov=self.fov[k]),p['points'])[0] for k,p in enumerate(plans)])
    def _seg(self,t):
        return next((i for i,(a,b,_) in enumerate(self.segments) if a-1e-9<=t<b-1e-9),len(self.segments)-1)
    def _plan(self,t): return self.segments[self._seg(t)][2](t)
    def camera(self,t):
        k=int(np.clip(round(t*self.fps),0,len(self.ts)-1)); return Cam(self.pos[k],self.tgt[k],fov=float(self.fov[k]),ap=.035)
