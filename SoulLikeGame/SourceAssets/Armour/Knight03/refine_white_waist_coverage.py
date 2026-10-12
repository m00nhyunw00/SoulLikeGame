"""Continuous body-fitted waist lining, including views inside the skirt."""

def refine_white_waist_coverage():
    data=json.loads((P/'ReferenceBasis/body_lod1_rest.json').read_text())
    bones=data['bones'];source={b['name']:b for b in bones}
    pos=[Vector(p) for p in data['positions']]
    normals=[Vector() for p in pos];volume=0.
    for a,b,c in data['triangles']:
        n=(pos[b]-pos[a]).cross(pos[c]-pos[a]);volume+=pos[a].dot(pos[b].cross(pos[c]))
        for i in [a,b,c]:normals[i]+=n
    keys=[tuple(round(float(c),4) for c in p) for p in pos];buckets={}
    for key,n in zip(keys,normals):buckets[key]=buckets.get(key,Vector())+n
    sign=1 if volume>0 else -1
    summary={};centerline={}
    for part,lo,hi,name in [('pants',13.6,107.5,'White Knight runtime-fitted pants lining'),
                            ('knight',99.0,119.0,'White Knight continuous fitted waist undershirt')]:
        target={b['name']:b for b in REFS[part]['bones']}
        transforms={n:matrix(b['world'])@matrix(source[n]['world']).inverted() for n,b in target.items()}
        wslist=[];padded=[];eligible=[]
        for i,(p,original) in enumerate(zip(pos,data['weights'])):
            ws={}
            trunk=sum(w for bi,w in original if bones[bi]['name'].startswith(('pelvis','thigh','calf','spine')))
            eligible.append(trunk>.95)
            for bi,w in original:
                bone=bones[bi]
                while bone['name'] not in target and bone['parent']>=0:bone=bones[bone['parent']]
                ws[bone['name']]=ws.get(bone['name'],0)+w
            # Keep the already validated knee envelope, with slightly more
            # cloth clearance at the crotch where opposing surfaces converge.
            clearance=.65 if 33<p.z<62 else .48
            if part=='knight':clearance=.52
            if part=='pants' and 72<p.z<94 and abs(p.x)<8:clearance=.68
            padded.append(p+buckets[keys[i]].normalized()*(sign*clearance));wslist.append(ws)
        vertices=[];weights=[];faces=[];lookup={};provenance=[];fitted_cross=[]
        def interpolate(a,b,t):
            pp=a[0].lerp(b[0],t);w={n:a[1].get(n,0)*(1-t)+b[1].get(n,0)*t for n in a[1].keys()|b[1].keys()}
            origin={n:a[3].get(n,0)*(1-t)+b[3].get(n,0)*t for n in a[3].keys()|b[3].keys()}
            return (pp,w,a[2]*(1-t)+b[2]*t,origin)
        def clip(poly,z,lower):
            out=[]
            for a,b in zip(poly,poly[1:]+poly[:1]):
                ai=a[2]>=z if lower else a[2]<=z;bi=b[2]>=z if lower else b[2]<=z
                if ai:out.append(a)
                if ai!=bi:out.append(interpolate(a,b,(z-a[2])/(b[2]-a[2])))
            return out
        for tri in data['triangles']:
            if not all(eligible[i] for i in tri):continue
            poly=[(padded[i],wslist[i],pos[i].z,{i:1.}) for i in tri]
            poly=clip(poly,lo,True)
            if not poly:continue
            poly=clip(poly,hi,False)
            if len(poly)<3:continue
            ids=[]
            for pp,ws,z,original in poly:
                out=Vector()
                for n,w in ws.items():out+=(transforms[n]@pp)*w
                key=tuple(round(c,5) for c in out)
                if key not in lookup:
                    lookup[key]=len(vertices);vertices.append(out);weights.append(ws)
                    opposite=abs(out.x)>5 and any(n.endswith('_r' if out.x>0 else '_l') and w>1e-5 for n,w in ws.items())
                    if opposite:
                        assert all(abs(pos[i].x)<10 and 70<pos[i].z<112 for i in original),(part,out,original)
                        fitted_cross.append({'body_source_coefficients':original,'position':list(out),'weights':ws})
                    if part=='pants' and abs(out.x)>5 and any(n.endswith('_r' if out.x>0 else '_l') and w>1e-5 for n,w in ws.items()):
                        assert len(original)==1,(out,ws)
                        original_index=next(iter(original));assert abs(pos[original_index].x)<8
                        provenance.append({'body_lod1_vertex':original_index,'position':list(out),'weights':ws})
                ids.append(lookup[key])
            if sign<0:ids.reverse()
            for j in range(1,len(ids)-1):
                if len({ids[0],ids[j],ids[j+1]})==3:faces.append((ids[0],ids[j],ids[j+1]))
        remove(part,lambda o:o.name==name)
        ob=mesh(part,name,vertices,faces,4,weights=weights,thick=.08,bevel=0)
        ob['rig_basis']='Body LOD1 padded surface and original skin mapped to reference bind'
        ob['continuous_clipped_hem']=True
        summary[part]={'source_body_z_interval_cm':[lo,hi],'vertices':len(vertices),'triangles':len(faces),'upper_lower_edges':'triangle clipping with interpolated skin; no whole-face staircase'}
        centerline[part]=fitted_cross
        if part=='pants':
            report=json.loads((P/'white_knee_runtime_fit.json').read_text())
            report.update({'revision':33,'rest_z_interval_cm':[lo,hi],'skin_clearance_cm':{'knee':.65,'inner_crotch':.68,'other':.48},'centerline_skin_provenance':provenance})
            (P/'white_knee_runtime_fit.json').write_text(json.dumps(report,indent=2))
    sc['white_waist_coverage']=1
    (P/'white_waist_coverage.json').write_text(json.dumps({'revision':33,'parts':summary,'waist_overlap_source_cm':8.5,'centerline_skin_provenance':centerline,'body_hidden':False,'verification':'pending low-angle inside-skirt and flexion views'},indent=2))
