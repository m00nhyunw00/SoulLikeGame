"""Compact eagle anatomy and taper the layered metal feathers."""
def refine_helmet(objects):
    for o in objects:
        if o.get('eagle_refinement')==7:continue
        name=o.name.lower()
        if 'eagle' in name:
            wing=any(x in name for x in ['wing','flight feather','covert'])
            for v in o.data.vertices:
                p=v.co
                if wing:
                    p.x*=.88
                    p.z=181+(p.z-181)*.9
                elif 'tail' not in name and 'hock' not in name and 'talon' not in name:
                    z=p.z
                    if z>181:
                        p.z=181+(z-181)*.56
                        p.y-=(z-181)*.31
                    if any(x in name for x in ['head','eye','brow','beak']):p.x*=1.12
            if 'covert' in name:
                # The near row sits against the mantle rather than curling upward.
                for v in o.data.vertices:v.co.y+=.12
        o['eagle_refinement']=7
