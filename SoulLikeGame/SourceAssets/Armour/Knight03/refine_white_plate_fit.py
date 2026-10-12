"""Fit the cuirass depth and keep manufactured plate hems stable in animation."""
def refine_white_plate_fit():
    if sc.get('white_plate_fit')==1:return
    # Reduce the excess front/back depth without changing body, skeleton or the
    # upper shoulder opening. Upper collar boundaries keep their fitted position.
    def cage(p):
        z=p.z
        back=float(np.interp(z,[100,111,128,141,152,160],[.77,.71,.75,.87,1.,1.]))
        front=float(np.interp(z,[100,111,128,141,152,160],[.89,.84,.85,.94,1.,1.]))
        width=float(np.interp(z,[100,111,128,142,160],[.99,.985,.985,1.,1.]))
        return Vector((p.x*width,1.1+(p.y-1.1)*(front if p.y>=1.1 else back),p.z))
    body_terms=['breastplate','dorsal','cuirass','plackart','waist','fauld','side fastening','chased sweep','silver chase edge','buckle tongue','forged buckle','stitched seam']
    for ob in PARTS['knight']:
        name=ob.name.lower();body_plate=any(s in name for s in body_terms)
        if name.startswith('peened rivet'):
            p=sum((ueco(v.co) for v in ob.data.vertices),Vector())/len(ob.data.vertices)
            body_plate=abs(p.x)<21 and 106<p.z<143
        if body_plate:
            for v in ob.data.vertices:v.co=blendco(cage(ueco(v.co)))
            finish(ob,0,0)
    # The cuff, cuisse and greave are plates, not fabric. A consistent anatomical
    # transfer avoids the wavy rims inherited from the old padded donor surface.
    for part in ['knight','glove','pants','boot']:
        for ob in PARTS[part]:
            name=ob.name.lower()
            if part=='knight':selected='rerebrace' in name or 'couter' in name or 'elbow' in name
            elif part=='glove':selected=any(s in name for s in ['vambrace','forearm guard','forearm gilt'])
            elif part=='pants':selected='cuisse' in name or 'poleyn' in name
            else:selected=any(s in name for s in ['greave','calf backplate','posterior ankle','rear ankle'])
            if selected:anatomical_skin(part,ob)
    sc['white_plate_fit']=1
