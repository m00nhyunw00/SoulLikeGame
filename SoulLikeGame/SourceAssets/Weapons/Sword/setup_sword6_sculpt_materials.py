import unreal
from pathlib import Path
W=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Weapons/Sword'
MP='/Game/_Assets/Weapons/Materials/Weapons/Swords';TP='/Game/_Assets/Weapons/Textures/Weapons/Swords'
ME=unreal.MaterialEditingLibrary;tools=unreal.AssetToolsHelpers.get_asset_tools();textures={}
tasks=[]
for name in ['EngravingNormal','EngravingMasks','BronzeNormal','BronzeMasks']:
 t=unreal.AssetImportTask();t.filename=str(W/('T_Sword6_'+name+'.png'));t.destination_path=TP;t.destination_name='T_Sword6_'+name;t.automated=True;t.save=False;t.replace_existing=True;t.factory=unreal.TextureFactory();tasks.append(t)
tools.import_asset_tasks(tasks)
for name in ['EngravingNormal','EngravingMasks','BronzeNormal','BronzeMasks']:
 tex=unreal.load_asset(TP+'/T_Sword6_'+name);tex.set_editor_property('srgb',False)
 tex.set_editor_property('address_x',unreal.TextureAddress.TA_CLAMP);tex.set_editor_property('address_y',unreal.TextureAddress.TA_CLAMP)
 tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP if name.endswith('Normal') else unreal.TextureCompressionSettings.TC_MASKS);textures[name]=tex
mat=unreal.load_asset(MP+'/M_Sword6_Metal') or tools.create_asset('M_Sword6_Metal',MP,unreal.Material,unreal.MaterialFactoryNew())
ME.delete_all_material_expressions(mat)
def node(cls,**kw):
 n=ME.create_material_expression(mat,cls)
 for k,v in kw.items():n.set_editor_property(k,v)
 return n
def link(a,b,i,out=''):
 names=ME.get_material_expression_input_names(b)
 if i not in names and len(names)==1:i=names[0]
 assert ME.connect_material_expressions(a,out,b,i),(i,out,names)
def custom(code,inputs,kind=unreal.CustomMaterialOutputType.CMOT_FLOAT3):
 arr=[]
 for k in inputs:
  ci=unreal.CustomInput();ci.set_editor_property('input_name',k);arr.append(ci)
 n=node(unreal.MaterialExpressionCustom,code=code,output_type=kind,inputs=arr)
 for k,(v,o) in inputs.items():link(v,n,k,o)
 return n
def prop(n,p):assert ME.connect_material_property(n,'',p)
uv=node(unreal.MaterialExpressionTextureCoordinate);vc=node(unreal.MaterialExpressionVertexColor);gold=node(unreal.MaterialExpressionScalarParameter,parameter_name='Brass',default_value=0)
samples={}
for name,tex in textures.items():
 t=node(unreal.MaterialExpressionTextureSample,texture=tex,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if name.endswith('Normal') else unreal.MaterialSamplerType.SAMPLERTYPE_MASKS);link(uv,t,'UVs');samples[name]=t
inp={'S':(samples['EngravingMasks'],'RGB'),'B':(samples['BronzeMasks'],'RGB'),'V':(vc,''),'G':(gold,''),'UV':(uv,'')}
color=custom('float edge=saturate(V.r); float3 silver=lerp(lerp(float3(.115,.130,.145),float3(.49,.51,.53),pow(S.r,.7))*(.55+.45*S.g),float3(.61,.63,.65),edge); float wear=lerp(V.r,B.r,V.b); float cavity=lerp(1.,B.g,V.b); float3 bronze=lerp(float3(.065,.037,.017),float3(.43,.285,.135),pow(wear,.8))*(.40+.60*cavity); float grain=.98+.02*sin(UV.x*2511.+sin(UV.y*1799.)); return lerp(silver,bronze,G)*grain;',inp);prop(color,unreal.MaterialProperty.MP_BASE_COLOR)
rough=custom('return lerp(lerp(.56-.16*S.r,.26,V.r),lerp(.61-.14*V.r,.64-.21*B.r,V.b),G);',inp,unreal.CustomMaterialOutputType.CMOT_FLOAT1);prop(rough,unreal.MaterialProperty.MP_ROUGHNESS)
prop(node(unreal.MaterialExpressionConstant,r=1),unreal.MaterialProperty.MP_METALLIC)
norm=custom('float3 n=lerp(float3(S.xy*(1-V.r)*.90,S.z),float3(B.xy*V.b*.72,B.z),G); return normalize(n);',{'S':(samples['EngravingNormal'],'RGB'),'B':(samples['BronzeNormal'],'RGB'),'V':(vc,''),'G':(gold,'')});prop(norm,unreal.MaterialProperty.MP_NORMAL)
ao=custom('return lerp(lerp(S.g,1.,V.r),lerp(1.,B.g,V.b),G);',inp,unreal.CustomMaterialOutputType.CMOT_FLOAT1);prop(ao,unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
ME.layout_material_expressions(mat);errors=list(ME.recompile_material(mat));assert not errors,errors
for name,g in [('EngravedSteel',0),('ChasedBrass',1)]:
 mi=unreal.load_asset(MP+'/MI_Sword6_'+name) or tools.create_asset('MI_Sword6_'+name,MP,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
 ME.set_material_instance_parent(mi,mat);ME.set_material_instance_scalar_parameter_value(mi,'Brass',g);ME.update_material_instance(mi)
print('SWORD6_SCULPT_MATERIALS_READY')
