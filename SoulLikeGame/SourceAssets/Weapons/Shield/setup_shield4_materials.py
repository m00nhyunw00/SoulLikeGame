import unreal
from pathlib import Path
W=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Weapons/Shield'
MP='/Game/_Assets/Weapons/Materials/Weapons/Shields'
TP='/Game/_Assets/Weapons/Textures/Weapons/Shields'
ME=unreal.MaterialEditingLibrary
tools=unreal.AssetToolsHelpers.get_asset_tools()
# The textures are technical maps, never sRGB color photographs.
tasks=[]
for name in ('T_Shield4_ReliefNormal','T_Shield4_ReliefMasks'):
 t=unreal.AssetImportTask();t.filename=str(W/(name+'.png'));t.destination_path=TP;t.destination_name=name;t.automated=True;t.save=False;t.replace_existing=True;t.factory=unreal.TextureFactory();tasks.append(t)
if tasks:tools.import_asset_tasks(tasks)
texnormal=unreal.load_asset(TP+'/T_Shield4_ReliefNormal');texmask=unreal.load_asset(TP+'/T_Shield4_ReliefMasks')
for tex in (texnormal,texmask):
 tex.set_editor_property('srgb',False)
 tex.set_editor_property('address_x',unreal.TextureAddress.TA_CLAMP);tex.set_editor_property('address_y',unreal.TextureAddress.TA_CLAMP)
texnormal.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
texmask.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
def material(name):
 m=unreal.load_asset(MP+'/'+name)
 if not m:m=tools.create_asset(name,MP,unreal.Material,unreal.MaterialFactoryNew())
 for e in list(ME.get_material_expressions(m)):ME.delete_material_expression(m,e)
 return m
def node(cls,**kw):
 n=ME.create_material_expression(mat,cls)
 for k,v in kw.items():n.set_editor_property(k,v)
 return n
def link(a,b,i,out=''):
 names=ME.get_material_expression_input_names(b)
 if i not in names and len(names)==1:i=names[0]
 assert ME.connect_material_expressions(a,out,b,i),(i,out,names)
def scalar(v):return node(unreal.MaterialExpressionConstant,r=v)
def vector(v):return node(unreal.MaterialExpressionConstant3Vector,constant=unreal.LinearColor(*v,1))
def custom(code,inputs,kind=unreal.CustomMaterialOutputType.CMOT_FLOAT3):
 custom_inputs=[]
 for k in inputs:
  ci=unreal.CustomInput();ci.set_editor_property('input_name',k);custom_inputs.append(ci)
 n=node(unreal.MaterialExpressionCustom,code=code,output_type=kind,inputs=custom_inputs)
 for k,(v,out) in inputs.items():link(v,n,k,out)
 return n
def prop(n,p):assert ME.connect_material_property(n,'',p)
mat=material('M_Shield4_LionFace')
uv=node(unreal.MaterialExpressionTextureCoordinate)
mask=node(unreal.MaterialExpressionTextureSample,texture=texmask,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
normal=node(unreal.MaterialExpressionTextureSample,texture=texnormal,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
link(uv,mask,'UVs');link(uv,normal,'UVs')
base_detail=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/Clean/T_Shield_BaseColor'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
micro_normal=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/Clean/T_Shield_Normal'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
micro_orm=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/Clean/T_Shield_OcclusionRoughnessMetallic'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
coords=custom('return frac(UV*float2(3,4))*float2(0.09,0.055)+float2(0.415,0.26);',{'UV':(uv,'')},unreal.CustomMaterialOutputType.CMOT_FLOAT2)
for t in (base_detail,micro_normal,micro_orm):link(coords,t,'UVs')
color=custom('float wear=saturate((M.b-.42)/.58); float3 sculpt=lerp(float3(.085,.046,.020),float3(.50,.325,.145),pow(wear,.65)); float3 plate=lerp(float3(.105,.053,.023),float3(.36,.218,.093),P); float3 bronze=lerp(plate,sculpt,M.r); float brushed=.98+.02*sin(UV.x*1919.0+sin(UV.y*271.0)); return bronze*(.72+.28*dot(T,float3(.333,.333,.334)))*(.16+.84*M.g)*brushed;',{'UV':(uv,''),'M':(mask,'RGB'),'P':(mask,'A'),'T':(base_detail,'RGB')})
prop(color,unreal.MaterialProperty.MP_BASE_COLOR)
rough=custom('return clamp(0.62-0.15*M.b+0.085*T.g+0.13*(1-M.g),0.38,0.75);',{'M':(mask,'RGB'),'T':(micro_orm,'RGB')},unreal.CustomMaterialOutputType.CMOT_FLOAT1);prop(rough,unreal.MaterialProperty.MP_ROUGHNESS)
prop(scalar(1),unreal.MaterialProperty.MP_METALLIC)
norm=custom('return normalize(float3(N.xy*0.52+T.xy*0.075,N.z));',{'N':(normal,'RGB'),'T':(micro_normal,'RGB')});prop(norm,unreal.MaterialProperty.MP_NORMAL)
ao=node(unreal.MaterialExpressionComponentMask,r=False,g=True,b=False,a=False);link(mask,ao,'Input','RGB');prop(ao,unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
ME.layout_material_expressions(mat);ME.recompile_material(mat)
mat=material('M_Shield4_Fittings')
uv=node(unreal.MaterialExpressionTextureCoordinate);vc=node(unreal.MaterialExpressionVertexColor)
coords=custom('return frac(UV)*float2(0.09,0.055)+float2(0.415,0.26);',{'UV':(uv,'')},unreal.CustomMaterialOutputType.CMOT_FLOAT2)
base=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/Clean/T_Shield_BaseColor'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
normal=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/Clean/T_Shield_Normal'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
orm=node(unreal.MaterialExpressionTextureSample,texture=unreal.load_asset(TP+'/Clean/T_Shield_OcclusionRoughnessMetallic'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
for t in (base,normal,orm):link(coords,t,'UVs')
color=custom('return float3(.30,.185,.080)*(.65+.35*T.r)*(.75+.25*V.r);',{'T':(base,'RGB'),'V':(vc,'')});prop(color,unreal.MaterialProperty.MP_BASE_COLOR)
rough=custom('return 0.53+T.g*0.12;',{'T':(orm,'RGB')},unreal.CustomMaterialOutputType.CMOT_FLOAT1);prop(rough,unreal.MaterialProperty.MP_ROUGHNESS)
prop(scalar(1),unreal.MaterialProperty.MP_METALLIC)
norm=custom('return normalize(float3(N.xy*0.25,N.z));',{'N':(normal,'RGB')});prop(norm,unreal.MaterialProperty.MP_NORMAL)
ME.layout_material_expressions(mat);ME.recompile_material(mat)
print('SHIELD4_MATERIALS_READY')
