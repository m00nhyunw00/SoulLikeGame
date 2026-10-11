"""Create only Knight03-owned texture and material assets."""
import unreal,json
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Knight03';W=R/'Saved/AssetEditSessions/20261012_Knight03'
MP='/Game/_Assets/Armour/Materials';TP='/Game/_Assets/Armour/Textures'
ME=unreal.MaterialEditingLibrary;AT=unreal.AssetToolsHelpers.get_asset_tools()
owned=json.loads((W/'materials_owned.json').read_text()) if (W/'materials_owned.json').exists() else []
for kind in ['Metal','Leather','Mail']:
    tasks=[]
    for suffix in ['D','N','ORM']:
        name=f'T_knight_03_{kind}_{suffix}';path=TP+'/'+name
        exists=unreal.EditorAssetLibrary.does_asset_exist(path)
        assert not exists or (W/'materials_owned.json').exists(),'Unowned asset collision: '+path
        t=unreal.AssetImportTask();t.filename=str(P/(name+'.png'));t.destination_path=TP;t.destination_name=name;t.automated=True;t.replace_existing=exists;t.save=False;tasks.append(t);owned.append(path)
    AT.import_asset_tasks(tasks)
    for suffix in ['D','N','ORM']:
        tex=unreal.load_asset(TP+f'/T_knight_03_{kind}_{suffix}');tex.set_editor_property('srgb',suffix=='D')
        if suffix=='N':tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif suffix=='ORM':tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
    name='M_knight_03_'+kind;path=MP+'/'+name
    assert not unreal.EditorAssetLibrary.does_asset_exist(path) or (W/'materials_owned.json').exists()
    mat=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else AT.create_asset(name,MP,unreal.Material,unreal.MaterialFactoryNew())
    owned.append(path);ME.delete_all_material_expressions(mat);mat.set_editor_property('used_with_skeletal_mesh',True)
    mat.set_editor_property('two_sided',kind in ['Leather','Mail'])
    def node(cls,**kw):
        n=ME.create_material_expression(mat,cls)
        for k,v in kw.items():n.set_editor_property(k,v)
        return n
    def link(a,b,key,out=''):
        names=ME.get_material_expression_input_names(b)
        if key not in names and len(names)==1:key=names[0]
        assert ME.connect_material_expressions(a,out,b,key),(key,names)
    def scalar(name,v):return node(unreal.MaterialExpressionScalarParameter,parameter_name=name,default_value=v)
    uv=node(unreal.MaterialExpressionTextureCoordinate)
    uvscale=node(unreal.MaterialExpressionMultiply);link(uv,uvscale,'A');link(scalar('DetailTiling',1),uvscale,'B')
    samples=[]
    for suffix,stype in [('D',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),('N',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),('ORM',unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)]:
        t=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+f'/T_knight_03_{kind}_{suffix}'),sampler_type=stype);link(uvscale,t,'UVs');samples.append(t)
    base,norm,orm=samples
    tint=node(unreal.MaterialExpressionVectorParameter,parameter_name='Tint',default_value=unreal.LinearColor(1,1,1,1))
    color=node(unreal.MaterialExpressionMultiply);link(base,color,'A');link(tint,color,'B')
    wear=node(unreal.MaterialExpressionVertexColor)
    amount=node(unreal.MaterialExpressionMultiply);link(wear,amount,'A','R');link(scalar('EdgeWear',.7 if kind=='Metal' else .1),amount,'B')
    bright=node(unreal.MaterialExpressionMultiply);link(color,bright,'A');link(scalar('EdgeBrightness',1.35),bright,'B')
    mix=node(unreal.MaterialExpressionLinearInterpolate);link(color,mix,'A');link(bright,mix,'B');link(amount,mix,'Alpha');ME.connect_material_property(mix,'',unreal.MaterialProperty.MP_BASE_COLOR)
    rough=node(unreal.MaterialExpressionAdd);link(orm,rough,'A','G');link(scalar('RoughnessBias',0),rough,'B')
    polish=node(unreal.MaterialExpressionMultiply);link(amount,polish,'A');link(scalar('EdgePolish',.1),polish,'B')
    rr=node(unreal.MaterialExpressionSubtract);link(rough,rr,'A');link(polish,rr,'B');ME.connect_material_property(rr,'',unreal.MaterialProperty.MP_ROUGHNESS)
    ME.connect_material_property(orm,'B',unreal.MaterialProperty.MP_METALLIC);ME.connect_material_property(orm,'R',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    flat=node(unreal.MaterialExpressionConstant3Vector,constant=unreal.LinearColor(0,0,1,1))
    nm=node(unreal.MaterialExpressionLinearInterpolate);link(flat,nm,'A');link(norm,nm,'B');link(scalar('NormalStrength',.65 if kind=='Mail' else .3),nm,'Alpha')
    nn=node(unreal.MaterialExpressionNormalize);link(nm,nn,'VectorInput');ME.connect_material_property(nn,'',unreal.MaterialProperty.MP_NORMAL)
    ME.layout_material_expressions(mat);ME.recompile_material(mat)
settings={'Steel':('Metal',(.92,.97,1.0),0,1),'Gold':('Metal',(1.9,1.18,.40),.025,1),'DarkSteel':('Metal',(.26,.28,.30),.10,1),'Leather':('Leather',(.20,.14,.10),0,2),'Mail':('Mail',(.8,.82,.86),0,1),'Edge':('Metal',(1.2,1.24,1.28),-.10,1)}
for slot,(kind,col,rb,tiling) in settings.items():
    name='MI_knight_03_'+slot;path=MP+'/'+name
    assert not unreal.EditorAssetLibrary.does_asset_exist(path) or (W/'materials_owned.json').exists()
    mi=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else AT.create_asset(name,MP,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    ME.set_material_instance_parent(mi,unreal.load_asset(MP+'/M_knight_03_'+kind))
    ME.set_material_instance_vector_parameter_value(mi,'Tint',unreal.LinearColor(*col,1))
    ME.set_material_instance_scalar_parameter_value(mi,'RoughnessBias',rb);ME.set_material_instance_scalar_parameter_value(mi,'DetailTiling',tiling);ME.update_material_instance(mi);owned.append(path)
owned=list(dict.fromkeys(owned))
(W/'materials_owned.json').write_text(json.dumps(owned,indent=2))
for path in owned:assert unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False)
print('SAVED_KNIGHT03_MATERIALS',len(owned))
