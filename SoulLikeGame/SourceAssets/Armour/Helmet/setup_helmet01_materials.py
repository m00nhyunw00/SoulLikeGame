"""Dedicated helmet finishes with authored steel maps; original armour is read-only."""
import unreal
from pathlib import Path
MP='/Game/_Assets/Armour/Materials';TP='/Game/_Assets/Armour/Textures';ME=unreal.MaterialEditingLibrary;AT=unreal.AssetToolsHelpers.get_asset_tools()
P=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Armour/Helmet'
tasks=[]
for suffix in ['D','N','ORM']:
 task=unreal.AssetImportTask();task.filename=str(P/('T_helmet_01_'+suffix+'.png'));task.destination_path=TP;task.destination_name='T_helmet_01_'+suffix;task.automated=True;task.replace_existing=True;task.save=False;tasks.append(task)
AT.import_asset_tasks(tasks)
for suffix in ['D','N','ORM']:
 tex=unreal.load_asset(TP+'/T_helmet_01_'+suffix);tex.set_editor_property('srgb',suffix=='D')
 if suffix=='N':tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
 if suffix=='ORM':tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
name='M_helmet_01';path=MP+'/'+name
mat=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else AT.create_asset(name,MP,unreal.Material,unreal.MaterialFactoryNew())
ME.delete_all_material_expressions(mat);mat.set_editor_property('used_with_skeletal_mesh',True)
def node(cls,**kw):
 n=ME.create_material_expression(mat,cls)
 for k,v in kw.items():n.set_editor_property(k,v)
 return n
def link(a,b,key,out=''):
 names=ME.get_material_expression_input_names(b)
 if key not in names and len(names)==1:key=names[0]
 assert ME.connect_material_expressions(a,out,b,key),(key,names)
def scalar(name,v):return node(unreal.MaterialExpressionScalarParameter,parameter_name=name,default_value=v)
def mask(n,channels):
 r=node(unreal.MaterialExpressionComponentMask,r='r' in channels,g='g' in channels,b='b' in channels,a='a' in channels);link(n,r,'Input','RGBA' if 'a' in channels else '');return r
uv=node(unreal.MaterialExpressionTextureCoordinate)
uvmul=node(unreal.MaterialExpressionMultiply);link(uv,uvmul,'A');link(scalar('DetailTiling',1.0),uvmul,'B')
uvfrac=node(unreal.MaterialExpressionFrac);link(uvmul,uvfrac,'Input')
region=node(unreal.MaterialExpressionVectorParameter,parameter_name='AtlasRegion',default_value=unreal.LinearColor(0,0,1,1))
mul=node(unreal.MaterialExpressionMultiply);link(uvfrac,mul,'A');link(mask(region,'ba'),mul,'B')
coords=node(unreal.MaterialExpressionAdd);link(mul,coords,'A');link(mask(region,'rg'),coords,'B')
ts=[]
for suffix,stype in [('D',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),('N',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),('ORM',unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)]:
 t=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/T_helmet_01_'+suffix),sampler_type=stype);link(coords,t,'UVs');ts.append(t)
base,norm,orm=ts
tint=node(unreal.MaterialExpressionVectorParameter,parameter_name='Tint',default_value=unreal.LinearColor(.75,.79,.85,1))
color=node(unreal.MaterialExpressionMultiply);link(base,color,'A');link(tint,color,'B')
wear=node(unreal.MaterialExpressionVertexColor)
wear_amount=node(unreal.MaterialExpressionMultiply);link(wear,wear_amount,'A','R');link(scalar('EdgeWear',.7),wear_amount,'B')
worn=node(unreal.MaterialExpressionMultiply);link(color,worn,'A');link(scalar('EdgeBrightness',1.55),worn,'B')
color_mix=node(unreal.MaterialExpressionLinearInterpolate);link(color,color_mix,'A');link(worn,color_mix,'B');link(wear_amount,color_mix,'Alpha');ME.connect_material_property(color_mix,'',unreal.MaterialProperty.MP_BASE_COLOR)
rough=node(unreal.MaterialExpressionMultiply);link(orm,rough,'A','G');link(scalar('RoughnessScale',.74),rough,'B')
ra=node(unreal.MaterialExpressionAdd);link(rough,ra,'A');link(scalar('RoughnessBias',.07),ra,'B');wear_rough=node(unreal.MaterialExpressionMultiply);link(wear_amount,wear_rough,'A');link(scalar('EdgePolish',.10),wear_rough,'B')
rr=node(unreal.MaterialExpressionSubtract);link(ra,rr,'A');link(wear_rough,rr,'B');ME.connect_material_property(rr,'',unreal.MaterialProperty.MP_ROUGHNESS)
metal=node(unreal.MaterialExpressionMultiply);link(orm,metal,'A','B');link(scalar('Metallic',1),metal,'B');ME.connect_material_property(metal,'',unreal.MaterialProperty.MP_METALLIC)
flat=node(unreal.MaterialExpressionConstant3Vector,constant=unreal.LinearColor(0,0,1,1))
ln=node(unreal.MaterialExpressionLinearInterpolate);link(flat,ln,'A');link(norm,ln,'B');link(scalar('NormalStrength',.30),ln,'Alpha')
nn=node(unreal.MaterialExpressionNormalize);link(ln,nn,'VectorInput');ME.connect_material_property(nn,'',unreal.MaterialProperty.MP_NORMAL)
ME.connect_material_property(orm,'R',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
ME.layout_material_expressions(mat);ME.recompile_material(mat)
settings={'Steel':((1.04,1.035,1.01),1,1.0,.01,.30,(0,0,1,1)), 'Trim':((2.05,1.58,.83),1,.93,.025,.45,(0,0,1,1)), 'Recess':((.19,.16,.12),.8,1.,.10,.50,(0,0,1,1)), 'Liner':((.018,.014,.010),0,1.3,.20,.45,(0,0,1,1))}
for n,(t,metal,rs,rb,ns,region) in settings.items():
 name='MI_helmet_01_'+n;path=MP+'/'+name
 mi=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else AT.create_asset(name,MP,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
 ME.set_material_instance_parent(mi,mat);ME.set_material_instance_vector_parameter_value(mi,'Tint',unreal.LinearColor(*t,1));ME.set_material_instance_vector_parameter_value(mi,'AtlasRegion',unreal.LinearColor(*region))
 for k,v in {'Metallic':metal,'RoughnessScale':rs,'RoughnessBias':rb,'NormalStrength':ns}.items():ME.set_material_instance_scalar_parameter_value(mi,k,v)
 ME.update_material_instance(mi)
print('Helmet materials ready')
