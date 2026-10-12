"""Connect the editable construction to the delivered PBR and inlay maps.

Unreal is the authoritative shader/render verification. This material preview
keeps the same authored maps and UVs available while editing the Blender source.
"""

def setup_blender_preview():
    import bpy,json
    from pathlib import Path
    p=Path(__file__).resolve().parent
    palette=json.loads((p/'white_knight_material_palette.json').read_text())
    for slot,(tint,bias,strength,tiling) in palette.items():
        mat=bpy.data.materials.get(slot)
        if not mat:continue
        kind=slot if slot in ['Leather','Mail','Cloth'] else 'Metal'
        mat.use_nodes=True;nodes=mat.node_tree.nodes;links=mat.node_tree.links;nodes.clear()
        def node(kind):return nodes.new(kind)
        def mathop(op,a,b):
            n=node('ShaderNodeMath');n.operation=op
            for i,value in enumerate([a,b]):
                if isinstance(value,(int,float)):n.inputs[i].default_value=value
                else:links.new(value,n.inputs[i])
            return n.outputs[0]
        def mix(a,b,factor):
            n=node('ShaderNodeMixRGB');links.new(a,n.inputs[1])
            if isinstance(b,tuple):n.inputs[2].default_value=(*b,1)
            else:links.new(b,n.inputs[2])
            if isinstance(factor,(int,float)):n.inputs[0].default_value=factor
            else:links.new(factor,n.inputs[0])
            return n.outputs[0]
        uv=node('ShaderNodeTexCoord');scale=node('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs[3].default_value=tiling;links.new(uv.outputs['UV'],scale.inputs[0])
        uv1=node('ShaderNodeUVMap');uv1.uv_map='OrnamentUV'
        def texture(name,vector,linear=False):
            n=node('ShaderNodeTexImage');im=bpy.data.images.load(str(p/(name+'.png')),check_existing=True);im.reload();im.colorspace_settings.name='Non-Color' if linear else 'sRGB';im.pack();n.image=im;links.new(vector,n.inputs['Vector']);return n.outputs['Color']
        out=node('ShaderNodeOutputMaterial');bs=node('ShaderNodeBsdfPrincipled');links.new(bs.outputs['BSDF'],out.inputs['Surface'])
        color=texture('T_knight_03_'+kind+'_D',scale.outputs['Vector'])
        tintnode=node('ShaderNodeMixRGB');tintnode.blend_type='MULTIPLY';tintnode.inputs[0].default_value=1.;tintnode.inputs[2].default_value=(*tint,1);links.new(color,tintnode.inputs[1]);color=tintnode.outputs[0]
        orm=node('ShaderNodeSeparateColor');links.new(texture('T_knight_03_'+kind+'_ORM',scale.outputs['Vector'],True),orm.inputs[0]);links.new(orm.outputs['Blue'],bs.inputs['Metallic'])
        rough=mathop('ADD',orm.outputs['Green'],bias)
        base_normal=texture('T_knight_03_'+kind+'_N',scale.outputs['Vector'],True)
        normal=mix(base_normal,(.5,.5,1),1-strength)
        if kind=='Metal':
            mask=node('ShaderNodeSeparateColor');links.new(texture('T_knight_03_Ornament_Mask',uv1.outputs[0],True),mask.inputs[0])
            patina=mathop('MULTIPLY',mask.outputs['Red'],.60)
            color=mix(color,(0,0,0),patina)
            gold=node('ShaderNodeRGB');gold.outputs[0].default_value=(.82,.66,.39,1)
            goldcolor=mix(gold.outputs[0],(0,0,0),patina)
            color=mix(color,goldcolor,texture('T_knight_03_Ornament_Inlay',uv1.outputs[0],True))
            rough=mathop('ADD',rough,mathop('MULTIPLY',mask.outputs['Red'],.15))
            rough=mathop('SUBTRACT',rough,mathop('MULTIPLY',mask.outputs['Green'],.07))
            detail=texture('T_knight_03_Ornament_N',uv1.outputs[0],True)
            normal=detail
        links.new(color,bs.inputs['Base Color']);links.new(rough,bs.inputs['Roughness'])
        # Authored maps use Unreal's DirectX green convention.
        separate=node('ShaderNodeSeparateColor');links.new(normal,separate.inputs[0]);combine=node('ShaderNodeCombineColor')
        links.new(separate.outputs['Red'],combine.inputs['Red']);links.new(mathop('SUBTRACT',1.,separate.outputs['Green']),combine.inputs['Green']);links.new(separate.outputs['Blue'],combine.inputs['Blue'])
        nm=node('ShaderNodeNormalMap');links.new(combine.outputs[0],nm.inputs['Color']);nm.inputs['Strength'].default_value=1.12 if kind=='Metal' else 1.;links.new(nm.outputs[0],bs.inputs['Normal'])
        for i,n in enumerate(nodes):n.location=(i%8*210,-(i//8)*230)
    bpy.context.scene['white_material_revision']=25

if __name__=='__main__':
    import bpy
    from pathlib import Path
    p=Path(__file__).resolve().parent
    bpy.ops.wm.open_mainfile(filepath=str(p/'Knight03_Construction.blend'))
    setup_blender_preview()
    bpy.ops.wm.save_as_mainfile(filepath=str(p/'Knight03_Construction.blend'))
