"""Chest-owned waist harness with a continuous pelvis-mounted rear apron."""

def refine_white_chest_skirt():
    if sc.get('white_chest_skirt') == 1:
        return
    # Chest and trousers share this measured mannequin bind. Assert it before
    # transferring geometry; ownership must not alter a vertex's rest space.
    chest_bones = {b['name']: b for b in REFS['knight']['bones']}
    pants_bones = {b['name']: b for b in REFS['pants']['bones']}
    bind_error = max(max(abs(matrix(b['world'])[i][j] - matrix(chest_bones[n]['world'])[i][j])
                         for i in range(4) for j in range(4)) for n, b in pants_bones.items())
    assert bind_error < .002, bind_error
    removed = []
    for ob in list(PARTS['pants']):
        name = ob.name.lower()
        if 'rear tasset' in name or 'rear lining' in name:
            removed.append(ob.name)
            PARTS['pants'].remove(ob)
            bpy.data.objects.remove(ob, do_unlink=True)
    moved = []
    for ob in list(PARTS['pants']):
        if any(s in ob.name.lower() for s in ['tasset', 'waist belt']):
            moved.append(ob.name)
            PARTS['pants'].remove(ob)
            PARTS['knight'].append(ob)
            ob['part'] = 'knight'
            ob['attachment_role'] = 'chest waist harness, articulated front tasset'
    assert moved, 'No lower harness found on Pants'
    start = len(PARTS['knight'])

    def envelope(x, z):
        v = max(0, min(1, (104-z)/20))
        return -2.2-(9.2-.45*v)*math.sqrt(max(.04, 1-(x/20.2)**2))-.58*math.sin(math.pi*v)-.65*v

    def apron(u, v):
        t = 2*u-1
        x = (19.1-.7*v)*t
        top = 105.2-.75*t*t
        hem = 86.8+4.1*t*t
        z = top*(1-v)+hem*v
        flute = (.12*math.exp(-(t/.15)**2)+.10*math.exp(-((abs(t)-.50)/.10)**2))*math.sin(math.pi*v)
        return (x, envelope(x, z)-.49-flute, z)

    plate = grid('knight', 'White Knight continuous rear tasset leaf', apron,
                 96, 40, 0, 'pelvis', .24, .055, (1.8, .95))
    plate['continuous_centerline'] = True
    tube('knight', 'White Knight continuous rear apron rolled hem',
         [apron(i/120, 1) for i in range(121)], .078, 5, 'pelvis', 8)
    for edge in [0, 1]:
        tube('knight', 'White Knight continuous rear apron side roll',
             [apron(edge, i/48) for i in range(49)], .060, 5, 'pelvis', 8)
    for u in [.08, .32, .68, .92]:
        p = Vector(apron(u, .13)); p.y -= .10
        ob = rivet('knight', p, 'pelvis', 5, .16)
        ob.name = 'White Knight continuous rear apron seated rivet'

    def lining(u, v):
        t = 2*u-1
        x = (18.8-.65*v)*t
        top = 104.6-.7*t*t
        hem = 85.0+4.1*t*t
        z = top*(1-v)+hem*v
        fold = .10*math.cos(3*math.pi*t)*v*v
        return (x, envelope(x, z)+.20+fold, z)

    grid('knight', 'White Knight continuous short rear lining', lining,
         88, 36, 6, 'pelvis', .09, .02, (2.2, 1.0))
    tube('knight', 'White Knight continuous rear lining stitched hem',
         [lining(i/120, 1) for i in range(121)], .04, 6, 'pelvis', 6)
    for ob in PARTS['knight'][start:]:
        ob['attachment_role'] = 'chest rear apron, pelvis only, no alternating thigh motion'
        assert all(ob.vertex_groups[g.group].name == 'pelvis'
                   for v in ob.data.vertices for g in v.groups if g.weight > 1e-6)
    assert not any('tasset' in o.name.lower() or 'rear lining' in o.name.lower()
                   for o in PARTS['pants'])
    sc['white_chest_skirt'] = 1
    (P/'white_chest_skirt_revision.json').write_text(json.dumps({
        'revision': 33, 'transferred_pants_to_chest': moved,
        'superseded_split_rear_objects': removed,
        'rear_plate': plate.name, 'rear_plate_connected_surface': True,
        'rear_weights': {'pelvis': 1.0},
        'front_tasset_weights': 'existing articulated pelvis / same-side thigh weights retained',
        'waist_belt': 'already Chest; retained without duplication',
        'bind_matrix_max_error': bind_error,
        'pants_retained': 'continuous full-length lining, thigh plates and knees',
        'verification': 'pending Unreal validation'
    }, indent=2))
