"""Dedicated PBR finishes for Polearm 4/5, reusing the original Polearm atlas.
Existing weapons/materials are read-only. Boss tint follows MI_Plate_Torso_Boss.
"""
import unreal
MP='/Game/_Assets/Weapons/Materials/Weapons/Polearms'
TP='/Game/_Assets/Weapons/Textures/Weapons/Polearms/Clean'
ME=unreal.MaterialEditingLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools()
name='M_Polearm45_Surface'
mat=unreal.load_asset(MP+'/'+name) if unreal.EditorAssetLibrary.does_asset_exist(MP+'/'+name) else AT.create_asset(name,MP,unreal.Material,unreal.MaterialFactoryNew())
ME.delete_all_material_expressions(mat)
def node(cls,**props):
 n=ME.create_material_expression(mat,cls)
 for k,v in props.items():n.set_editor_property(k,v)
 return n
def link(a,b,inp,out=''):
 names=ME.get_material_expression_input_names(b)
 if inp not in names and len(names)==1:inp=names[0]
 assert ME.connect_material_expressions(a,out,b,inp),(str(b),inp,out)
def scalar(name,v):return node(unreal.MaterialExpressionScalarParameter,parameter_name=name,default_value=v)
def mask(n,*ch):
 x=node(unreal.MaterialExpressionComponentMask,r='r' in ch,g='g' in ch,b='b' in ch,a='a' in ch);link(n,x,'Input','RGBA' if 'a' in ch else '');return x
uv=node(unreal.MaterialExpressionTextureCoordinate)
frac=node(unreal.MaterialExpressionFrac);link(uv,frac,'Input')
region=node(unreal.MaterialExpressionVectorParameter,parameter_name='AtlasRegion',default_value=unreal.LinearColor(.422,.235,.075,.36))
scaled=node(unreal.MaterialExpressionMultiply);link(frac,scaled,'A');link(mask(region,'b','a'),scaled,'B')
coords=node(unreal.MaterialExpressionAdd);link(scaled,coords,'A');link(mask(region,'r','g'),coords,'B')
tex=[]
for n,stype in [('BaseColor',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),('Normal',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),('OcclusionRoughnessMetallic',unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)]:
 t=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/T_Polearm_'+n),sampler_type=stype);link(coords,t,'UVs');tex.append(t)
base,normal,orm=tex
# Keep real atlas detail but soften the broad baked mottling on polished blade planes.
neutral=node(unreal.MaterialExpressionConstant3Vector,constant=unreal.LinearColor(.42,.42,.42,1))
detail=node(unreal.MaterialExpressionLinearInterpolate);link(neutral,detail,'A');link(base,detail,'B','RGB');link(scalar('TextureDetail',.55),detail,'Alpha')
tint=node(unreal.MaterialExpressionVectorParameter,parameter_name='TextureTint',default_value=unreal.LinearColor(1,1,1,1))
color=node(unreal.MaterialExpressionMultiply);link(detail,color,'A');link(tint,color,'B');ME.connect_material_property(color,'',unreal.MaterialProperty.MP_BASE_COLOR)
rough=node(unreal.MaterialExpressionMultiply);link(orm,rough,'A','G');link(scalar('RoughnessScale',.7),rough,'B')
roughadd=node(unreal.MaterialExpressionAdd);link(rough,roughadd,'A');link(scalar('RoughnessBias',.02),roughadd,'B');ME.connect_material_property(roughadd,'',unreal.MaterialProperty.MP_ROUGHNESS)
ME.connect_material_property(scalar('Metallic',1),'',unreal.MaterialProperty.MP_METALLIC)
flat=node(unreal.MaterialExpressionConstant3Vector,constant=unreal.LinearColor(0,0,1,1))
norm=node(unreal.MaterialExpressionLinearInterpolate);link(flat,norm,'A');link(normal,norm,'B','RGB');link(scalar('NormalStrength',.18),norm,'Alpha')
normalize=node(unreal.MaterialExpressionNormalize);link(norm,normalize,'VectorInput');ME.connect_material_property(normalize,'',unreal.MaterialProperty.MP_NORMAL)
ME.connect_material_property(orm,'R',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
ME.layout_material_expressions(mat);ME.recompile_material(mat)
boss=unreal.load_asset('/Game/_Assets/PlateArmour/Materials/MI_Plate_Torso_Boss')
boss_tint=ME.get_material_instance_vector_parameter_value(boss,'Color Tint')
steel=(.422,.235,.075,.36);leather=(.017,.165,.063,.285);wood=(.245,.125,.06,.315)
# region, tint, metallic, roughness scale/bias, normal, texture detail
common={
 'Brass':(steel,(.95,.66,.32),1,.78,.025,.20,.50),
 'Leather':(leather,(.16,.48,.46),0,1.0,.04,.72,1.0),
 'Wood':(wood,(.19,.18,.16),0,1.0,.06,.48,1.0),
 'Recess':(steel,(.045,.052,.057),1,.83,.045,.055,.18),
}
settings={4:{**common,'ForgedMetal':(steel,(.43,.49,.55),1,.64,.035,.028,.085),'HonedEdge':(steel,(1.04,1.08,1.10),1,.44,.035,.015,.06),'Inlay':(steel,(1.22,.91,.47),1,.62,.02,.085,.23)},
5:{**common,'ForgedMetal':(steel,(boss_tint.r*.25,boss_tint.g*.25,boss_tint.b*.25),1,.73,.04,.06,.15),'HonedEdge':(steel,(1.35,1.12,.79),1,.50,.035,.035,.10),'Inlay':(steel,(1.95,1.65,1.09),1,.62,.02,.045,.14)}}
created=[mat.get_path_name()]
for number,surfaces in settings.items():
 for surface,(region,tint,metal,rs,rb,ns,detail_strength) in surfaces.items():
  name=f'MI_Polearm{number}_{surface}';path=MP+'/'+name
  inst=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else AT.create_asset(name,MP,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
  ME.set_material_instance_parent(inst,mat)
  ME.set_material_instance_vector_parameter_value(inst,'AtlasRegion',unreal.LinearColor(*region))
  ME.set_material_instance_vector_parameter_value(inst,'TextureTint',unreal.LinearColor(*tint,1))
  for k,v in {'Metallic':metal,'RoughnessScale':rs,'RoughnessBias':rb,'NormalStrength':ns,'TextureDetail':detail_strength}.items():ME.set_material_instance_scalar_parameter_value(inst,k,v)
  ME.update_material_instance(inst);created.append(path)
print('New material family',created,'boss tint',boss_tint)

# Reproduce the current solid cast-brass revision after the shared family setup.
from pathlib import Path
boss_finish=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Weapons/Polearm/setup_boss_polearm5_materials.py'
exec(compile(boss_finish.read_text(),str(boss_finish),'exec'),globals(),globals())
