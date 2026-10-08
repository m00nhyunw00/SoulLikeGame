import unreal,json
from pathlib import Path
MP='/Game/_Assets/Weapons/Materials/Weapons/Swords'
TP='/Game/_Assets/Weapons/Textures/Weapons/Swords/Clean'
ME=unreal.MaterialEditingLibrary
mat=unreal.load_asset(MP+'/M_Sword4_Surface')
if not mat:mat=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Sword4_Surface',MP,unreal.Material,unreal.MaterialFactoryNew())
ME.delete_all_material_expressions(mat)
def node(cls,**props):
 n=ME.create_material_expression(mat,cls)
 for k,v in props.items():n.set_editor_property(k,v)
 return n
def link(a,b,inp,out=''):
 names=ME.get_material_expression_input_names(b)
 if inp not in names and len(names)==1:inp=names[0]
 assert ME.connect_material_expressions(a,out,b,inp),(str(a),str(b),inp,out,names)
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
 t=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/T_Swords_'+n),sampler_type=stype);link(coords,t,'UVs');tex.append(t)
base,normal,orm=tex
# Existing source texture detail retained; per-surface tint controls subdued palette.
tint=node(unreal.MaterialExpressionVectorParameter,parameter_name='TextureTint',default_value=unreal.LinearColor(.34,.40,.46,1))
color=node(unreal.MaterialExpressionMultiply);link(base,color,'A','RGB');link(tint,color,'B');ME.connect_material_property(color,'',unreal.MaterialProperty.MP_BASE_COLOR)
rough=node(unreal.MaterialExpressionMultiply);link(orm,rough,'A','G');link(scalar('RoughnessScale',1),rough,'B')
roughadd=node(unreal.MaterialExpressionAdd);link(rough,roughadd,'A');link(scalar('RoughnessBias',0),roughadd,'B');ME.connect_material_property(roughadd,'',unreal.MaterialProperty.MP_ROUGHNESS)
ME.connect_material_property(scalar('Metallic',1),'',unreal.MaterialProperty.MP_METALLIC)
flat=node(unreal.MaterialExpressionConstant3Vector,constant=unreal.LinearColor(0,0,1,1))
norm=node(unreal.MaterialExpressionLinearInterpolate);link(flat,norm,'A');link(normal,norm,'B','RGB');link(scalar('NormalStrength',.35),norm,'Alpha')
normalize=node(unreal.MaterialExpressionNormalize);link(norm,normalize,'VectorInput');ME.connect_material_property(normalize,'',unreal.MaterialProperty.MP_NORMAL)
# Subtle micro-occlusion; atlas samples avoid its silhouette and other UV islands.
ME.connect_material_property(orm,'R',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
ME.layout_material_expressions(mat);ME.recompile_material(mat)
# UV regions are expressed in the Unreal atlas coordinate convention.
settings={
 'BladeSteel':((.306,.055,.044,.36),(1.0,1.03,1.08),1,.40,.10,.10),
 'HonedEdge':((.306,.055,.044,.36),(1.16,1.18,1.20),1,.26,.10,.035),
 'BlackIron':((.306,.055,.044,.36),(.14,.16,.18),1,.65,.13,.25),
 'BlackWrap':((.91,.55,.055,.35),(.18,.24,.32),0,.55,.38,.55),
 'RaySkin':((.306,.055,.044,.36),(1.28,1.13,.83),0,.45,.52,.40),
 'Brass':((.306,.055,.044,.36),(.90,.56,.20),1,.50,.14,.15)
}
for name,(region,tint,metal,rs,rb,ns) in settings.items():
 inst=unreal.load_asset(MP+'/MI_Sword4_'+name)
 if not inst:inst=unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_Sword4_'+name,MP,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
 ME.set_material_instance_parent(inst,mat)
 ME.set_material_instance_vector_parameter_value(inst,'AtlasRegion',unreal.LinearColor(*region))
 ME.set_material_instance_vector_parameter_value(inst,'TextureTint',unreal.LinearColor(*tint,1))
 for k,v in {'Metallic':metal,'RoughnessScale':rs,'RoughnessBias':rb,'NormalStrength':ns}.items():ME.set_material_instance_scalar_parameter_value(inst,k,v)
 ME.update_material_instance(inst)
print('SWORD4_PBR_READY',list(settings))
