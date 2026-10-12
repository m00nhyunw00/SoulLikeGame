"""Create only Knight03-owned texture and material assets."""
import unreal,json
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Knight03';W=R/'Saved/AssetEditSessions/20261012_Knight03'
MP='/Game/_Assets/Armour/Materials';TP='/Game/_Assets/Armour/Textures'
ME=unreal.MaterialEditingLibrary;AT=unreal.AssetToolsHelpers.get_asset_tools()
owned=json.loads((W/'materials_owned.json').read_text()) if (W/'materials_owned.json').exists() else []
ornament_enabled=(P/'T_knight_03_Ornament_N.png').exists() and (P/'T_knight_03_Ornament_Mask.png').exists()
if ornament_enabled:
    for suffix in ['N','Mask','Inlay']:
        name='T_knight_03_Ornament_'+suffix;path=TP+'/'+name
        assert not unreal.EditorAssetLibrary.does_asset_exist(path) or path in owned,'Unowned ornament texture collision'
        task=unreal.AssetImportTask();task.filename=str(P/(name+'.png'));task.destination_path=TP;task.destination_name=name;task.automated=True;task.replace_existing=path in owned;task.save=False
        AT.import_asset_tasks([task]);owned.append(path)
        tex=unreal.load_asset(path);tex.set_editor_property('srgb',False);tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP if suffix=='N' else unreal.TextureCompressionSettings.TC_MASKS)
    (W/'materials_owned.json').write_text(json.dumps(list(dict.fromkeys(owned)),indent=2))
for kind in ['Metal','Leather','Mail','Cloth']:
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
    mat.set_editor_property('two_sided',kind in ['Leather','Mail','Cloth'])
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
    if kind=='Metal' and ornament_enabled:
        uv1=node(unreal.MaterialExpressionTextureCoordinate,coordinate_index=1)
        detail=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/T_knight_03_Ornament_N'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL);link(uv1,detail,'UVs')
        mask=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/T_knight_03_Ornament_Mask'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS);link(uv1,mask,'UVs')
        detailmix=node(unreal.MaterialExpressionLinearInterpolate);link(flat,detailmix,'A');link(detail,detailmix,'B');link(scalar('OrnamentStrength',.8),detailmix,'Alpha')
        summed=node(unreal.MaterialExpressionAdd);link(nn,summed,'A');link(detailmix,summed,'B')
        adjusted=node(unreal.MaterialExpressionSubtract);link(summed,adjusted,'A');link(flat,adjusted,'B')
        finalnormal=node(unreal.MaterialExpressionNormalize);link(adjusted,finalnormal,'VectorInput');ME.connect_material_property(finalnormal,'',unreal.MaterialProperty.MP_NORMAL)
        grime=node(unreal.MaterialExpressionMultiply);link(mask,grime,'A','R');link(scalar('RecessPatina',.26),grime,'B')
        clean=node(unreal.MaterialExpressionOneMinus);link(grime,clean,'Input')
        aged=node(unreal.MaterialExpressionMultiply);link(mix,aged,'A');link(clean,aged,'B');ME.connect_material_property(aged,'',unreal.MaterialProperty.MP_BASE_COLOR)
        goldmask=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/T_knight_03_Ornament_Inlay'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS);link(uv1,goldmask,'UVs')
        inlaycolor=node(unreal.MaterialExpressionVectorParameter,parameter_name='InlayColor',default_value=unreal.LinearColor(.82,.66,.39,1))
        inlayage=node(unreal.MaterialExpressionMultiply);link(inlaycolor,inlayage,'A');link(clean,inlayage,'B')
        goldamount=node(unreal.MaterialExpressionMultiply);link(goldmask,goldamount,'A','R');link(scalar('InlayAmount',1.),goldamount,'B')
        inlaymix=node(unreal.MaterialExpressionLinearInterpolate);link(aged,inlaymix,'A');link(inlayage,inlaymix,'B');link(goldamount,inlaymix,'Alpha');ME.connect_material_property(inlaymix,'',unreal.MaterialProperty.MP_BASE_COLOR)
        grimerough=node(unreal.MaterialExpressionMultiply);link(mask,grimerough,'A','R');link(scalar('RecessRoughness',.10),grimerough,'B')
        agedrough=node(unreal.MaterialExpressionAdd);link(rr,agedrough,'A');link(grimerough,agedrough,'B')
        rubbed=node(unreal.MaterialExpressionMultiply);link(mask,rubbed,'A','G');link(scalar('LocalizedPolish',.07),rubbed,'B')
        finalrough=node(unreal.MaterialExpressionSubtract);link(agedrough,finalrough,'A');link(rubbed,finalrough,'B');ME.connect_material_property(finalrough,'',unreal.MaterialProperty.MP_ROUGHNESS)
    ME.layout_material_expressions(mat);ME.recompile_material(mat)
settings={'Steel':('Metal',(.92,.97,1.0),0,1),'Gold':('Metal',(1.9,1.18,.40),.025,1),'DarkSteel':('Metal',(.26,.28,.30),.10,1),'Leather':('Leather',(.20,.14,.10),0,2),'Mail':('Mail',(.8,.82,.86),0,1),'Edge':('Metal',(1.2,1.24,1.28),-.10,1),'Cloth':('Cloth',(.93,.97,1.0),0,1)}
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
