"""V10 deterministic gesture interpolation (segment chaining, per-group spring, elbow clamp, opt-in profiles); compatible with EP002 keys."""
import math
import numpy as np
GROUPS={'head':(-.025,3.2,.82),'torso':(0,2.8,.9),'shoulder':(.025,3.8,.82),'elbow':(.055,4.2,.85),'wrist':(.085,4.6,.88),'legs':(0,4,.95)}
CHANNELS={**dict.fromkeys(('hy','hpitch','hroll'),'head'),**dict.fromkeys(('twist','body_lean','body_roll'),'torso'),**dict.fromkeys(('pelvis_x','pelvis_y'),'legs'),**dict.fromkeys(('ra','la','rsplay','lsplay','rroll','lroll'),'shoulder'),**dict.fromkeys(('rbend','lbend'),'elbow'),**dict.fromkeys(('rh','lh'),'wrist')}
REST=dict.fromkeys(CHANNELS,0.); REST.update(pelvis_y=.145,rsplay=20.,lsplay=20.,rbend=22.,lbend=22.)
DT=1/240
PROFILES={'tiko':(1.,1.),'grandma':(.8,1.15),'default':(1.,1.)}
def FWD(d): return -d
def _ease(u,kind):
    u=np.clip(u,0,1)
    if isinstance(kind,(int,float)):   # V12 persona ease: smootherstep on skewed time (kind<1 quick start / long settle, >1 calm wind-up)
        s=u**kind; return s*s*s*(s*(s*6-15)+10)
    return 1-(1-u)**3 if kind=='snap' else u*u*(3-2*u)
class Gesture:
    def __init__(self,keys,t_end,rest=None,profile='default'):
        self.rest=dict(REST,**(rest or {})); self.keys=sorted(keys,key=lambda k:k[0]); self.ts=np.arange(-.5,t_end+.5+DT,DT); self.curves={}
        speed,damping=profile if isinstance(profile,tuple) else PROFILES[profile]
        for ch,grp in CHANNELS.items():
            delay,f,zeta=GROUPS[grp]; segments=[]
            def value(t):
                if not segments: return self.rest[ch]
                for start,dur,kind,a,b in reversed(segments):
                    if t>=start: return a+(b-a)*_ease((t-start)/dur,kind)
                return self.rest[ch]
            for start,dur,kind,p in self.keys:
                if ch in p: segments.append((start,max(dur,DT),kind,value(start),p[ch]))
            target=np.array([value(t-delay) for t in self.ts]); w=2*math.pi*f*speed; x=target[0]; v=0.; out=[]
            for g in target:
                v+=(w*w*(g-x)-2*zeta*damping*w*v)*DT; x+=v*DT; out.append(x)
            self.curves[ch]=np.array(out)
    def sample(self,t):
        p={ch:float(np.interp(t,self.ts,c)) for ch,c in self.curves.items()}
        for ch in ('rbend','lbend'): p[ch]=float(np.clip(p[ch],0,145))
        return p

def face_at(faces,t,blend=.18):
    cur=faces[0][1]; prev=None; change=-9
    for tc,f in faces:
        if t>=tc and f!=cur: prev,cur,change=cur,f,tc
    if prev is not None and t-change<blend: return prev,cur,float(_ease((t-change)/max(blend,DT),'smooth'))
    return cur,None,0.

def talk_mouth(face_params,t,spans,rate=7.5):
    mo,mw,mc,sk=(face_params[k] for k in ('mo','mw','mc','sk'))
    for a,b in spans:
        if a<=t<=b:
            x=t-a; env=min(1.,x/.06,(b-t)/.06); phase=math.pi*(rate*x+.24*math.sin(5*x)); s=abs(math.sin(phase)); mo=max(mo,env*(.08+.39*s)); mw*=1-.14*env*s
    return {'brows':((0.,0.),(0.,0.)),'mouth':(mo,mw,mc,sk)}
