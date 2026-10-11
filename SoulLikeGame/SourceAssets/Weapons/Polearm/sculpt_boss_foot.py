"""Shallow cast relief in the spear foot itself, with no separate wire strips.

The approved leaf outline and round stem remain the construction boundary.
Broad flowing shoulders and quiet sunk cells share the actual surface vertices.
"""
foot_ribs=[
 ([(0,-87),(-.15,-91),(.15,-95),(.38,-99),(.13,-103),(0,-107)],.80,.14),
 ([(-.18,-92),(-1.25,-94),(-2.15,-96.8),(-1.45,-100.2),(-.1,-104.6)],.74,.12),
 ([(.16,-92.5),(1.8,-94.7),(2.6,-97.1),(1.65,-100.2),(.1,-104.5)],.85,.12),
 ([(-1.8,-96.3),(-.85,-97.1),(.1,-98.2),(1.65,-99.7)],.64,.065),
 ([(-1.4,-100.0),(-.50,-100.5),(.5,-102.1)],.65,.055),
]
foot_segments=[]
for path,width,rise in foot_ribs:
 curve=path_curve(path,10)
 for a,b in zip(curve,curve[1:]):foot_segments.append((a,b,width,rise))
foot_A=np.array([[a.x,a.y] for a,b,w,r in foot_segments])
foot_D=np.array([[b.x-a.x,b.y-a.y] for a,b,w,r in foot_segments])
foot_L=(foot_D*foot_D).sum(1)
foot_W=np.array([w for a,b,w,r in foot_segments])
foot_H=np.array([r for a,b,w,r in foot_segments])

def foot_surface(x,z,l,r):
 q=np.array([x,z]);delta=q-foot_A
 t=np.clip((delta*foot_D).sum(1)/np.maximum(foot_L,1e-10),0,1)
 d2=((delta-foot_D*t[:,None])**2).sum(1)
 ridge=float(np.max(foot_H*np.exp(-d2/(foot_W*foot_W))))
 cavity=0
 for cx,cz,rx,rz in [(-1.25,-96.7,.78,1.3),(1.7,-97.0,.94,1.45),(.95,-101,.65,1.05)]:
  cavity=max(cavity,.075*math.exp(-1.4*(((x-cx)/rx)**2+((z-cz)/rz)**2)))
 centre=(l+r)/2;half=max(.001,(r-l)/2)
 edge=max(0,1-((x-centre)/half)**2)**2
 top=max(0,min(1,(-z-87)/4));top=top*top*(3-2*top)
 bottom=max(0,min(1,(z+108)/5));bottom=bottom*bottom*(3-2*bottom)
 envelope=edge*top*bottom
 relief=(.065+ridge-cavity)*envelope
 wear=min(1,ridge/.14)*envelope
 tone=.64+.12*wear-.06*(cavity/.075)*envelope
 return relief,max(.5,min(.82,tone)),.16+.35*wear
