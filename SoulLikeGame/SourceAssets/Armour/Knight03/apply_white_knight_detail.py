"""Place the authored ornament atlas by plate role; retain primary metal UVs."""
def apply_white_knight_detail():
    counts={};roles={}
    for part,objects in PARTS.items():
        for ob in objects:
            name=ob.name.lower();tile=0
            if 'swept keeled breast' in name:tile=1
            elif 'raised swept plackart' in name:tile=2
            elif 'five-lame pauldron 0' in name:tile=3
            elif 'closed tapered rerebrace' in name:tile=4
            elif 'fluted two-piece vambrace' in name:tile=5
            elif part=='glove' and any(w in name for w in ['dorsal','metacarpal','knuckle','hand plate']):tile=6
            elif 'front cuisse shell' in name:tile=7
            elif 'shield poleyn lame 1' in name:tile=8
            elif 'long keeled front' in name:tile=9
            elif 'closed pointed sabaton' in name:tile=10
            elif part=='helmet' and name.startswith(('angular pointed','angular peak','forged fluted sallet')):tile=11
            elif 'tasset leaf' in name:tile=12
            elif 'seated collarbone yoke' in name:tile=13
            elif 'sculpted dorsal overlap 0' in name:tile=13
            elif 'articulated posterior cuisse' in name:tile=4
            elif 'shaped hinged calf backplate' in name:tile=9
            elif any(w in name for w in ['gilt inlay','inlaid gilt border','forged pauldron border']):tile=14
            primary=ob.data.uv_layers[0]
            detail=ob.data.uv_layers.get('OrnamentUV') or ob.data.uv_layers.new(name='OrnamentUV')
            vals=[p.uv.copy() for p in primary.data]
            lo=[min(p[k] for p in vals) for k in [0,1]];hi=[max(p[k] for p in vals) for k in [0,1]]
            for i,p in enumerate(vals):
                q=[max(0,min(1,(p[k]-lo[k])/max(1e-6,hi[k]-lo[k]))) for k in [0,1]]
                detail.data[i].uv=((tile%4+.04+.92*q[0])/4,1-(tile//4+.96-.92*q[1])/4)
            ob['ornament_atlas_tile']=tile;ob['ornament_uv_channel']=1
            ob.data.uv_layers.active_index=0;ob.data.uv_layers[0].active_render=True
            counts[str(tile)]=counts.get(str(tile),0)+1
            if tile:roles[ob.name]=tile
    (P/'white_knight_ornament_placement.json').write_text(json.dumps({'uv_channel':1,'counts':counts,'plate_roles':roles,'primary_uv_unchanged':True},indent=2))
    sc['white_ornament_revision']=1
