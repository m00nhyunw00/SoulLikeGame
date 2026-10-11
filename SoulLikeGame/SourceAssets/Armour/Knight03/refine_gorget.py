"""Raise the articulated gorget to the actual Nasim jaw after LeaderPose binding."""
def refine_gorget():
    if any(o.get('gorget_seated') for o in PARTS['knight']):return
    for ob in PARTS['knight']:
        collar='gorget' in ob.name.lower()
        collar_rivet=ob.name.startswith('Peened rivet') and sum(v.co.z for v in ob.data.vertices)/len(ob.data.vertices)>144
        if collar or collar_rivet:
            for vertex in ob.data.vertices:vertex.co.z+=5.5
        ob['gorget_seated']=True
