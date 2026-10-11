"""Apply the solid cast-brass revision to weapon 5 only; shared parent is read-only."""
import unreal
MP='/Game/_Assets/Weapons/Materials/Weapons/Polearms'
ME=unreal.MaterialEditingLibrary
steel=(.422,.235,.075,.36)
settings={
 'ForgedMetal':((.40,.275,.13),.08,.36,.018,.035),
 'HonedEdge':((1.50,1.23,.77),.06,.245,.018,.04),
 'Brass':((.58,.385,.185),.08,.37,.035,.055),
 'Inlay':((2.10,1.76,1.10),.06,.32,.012,.035),
 'Recess':((.16,.115,.065),.86,.04,.035,.06),
}
for surface,(tint,rs,rb,ns,detail) in settings.items():
 inst=unreal.load_asset(f'{MP}/MI_Polearm5_{surface}')
 assert inst
 ME.set_material_instance_vector_parameter_value(inst,'AtlasRegion',unreal.LinearColor(*steel))
 ME.set_material_instance_vector_parameter_value(inst,'TextureTint',unreal.LinearColor(*tint,1))
 for k,v in {'Metallic':1,'RoughnessScale':rs,'RoughnessBias':rb,'NormalStrength':ns,'TextureDetail':detail}.items():ME.set_material_instance_scalar_parameter_value(inst,k,v)
 ME.update_material_instance(inst)
print('Updated Polearm 5 cast bronze and polished relief materials only')

# The approved haft keeps its original materials. The continuous carved head
# has separate, low-contrast antique-gold finishes and projected relief detail.
from pathlib import Path
ROOT=Path(unreal.Paths.project_dir()).resolve()
AT=unreal.AssetToolsHelpers.get_asset_tools()
TP='/Game/_Assets/Weapons/Textures/Weapons/Polearms'
tex_path=TP+'/T_Polearm5_ReliefGuide'
tex=unreal.load_asset(tex_path) if unreal.EditorAssetLibrary.does_asset_exist(tex_path) else None
if tex is None:
 task=unreal.AssetImportTask()
 for k,v in {'filename':str(ROOT/'SourceAssets/Weapons/Polearm/T_Polearm5_ReliefGuide.png'),'destination_path':TP,'destination_name':'T_Polearm5_ReliefGuide','automated':True,'save':False,'factory':unreal.TextureFactory()}.items():task.set_editor_property(k,v)
 AT.import_asset_tasks([task]);tex=unreal.load_asset(tex_path)
assert tex
tex.set_editor_property('srgb',False)
tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_BC7)
tex.set_editor_property('power_of_two_mode',unreal.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO)
name='M_Polearm5_SculptedMetal'
mat=unreal.load_asset(MP+'/'+name) if unreal.EditorAssetLibrary.does_asset_exist(MP+'/'+name) else AT.create_asset(name,MP,unreal.Material,unreal.MaterialFactoryNew())
ME.delete_all_material_expressions(mat)
def node(cls,**props):
 n=ME.create_material_expression(mat,cls)
 for k,v in props.items():n.set_editor_property(k,v)
 return n
def link(a,b,inp,out=''):
 names=ME.get_material_expression_input_names(b)
 if inp=='Input' and 'None' in names:inp='None'
 if inp not in names and len(names)==1:inp=names[0]
 assert ME.connect_material_expressions(a,out,b,inp),(str(b),inp,out)
def scalar(name,v):return node(unreal.MaterialExpressionScalarParameter,parameter_name=name,default_value=v)
# The restored photo remains source provenance only. Its drawn motifs did not
# align perfectly with the real sculpture. Use the original weapon atlas for
# quiet micro finish instead of drawing a second set of decorative outlines.
uv=node(unreal.MaterialExpressionTextureCoordinate,u_tiling=18,v_tiling=18)
uv_repeat=node(unreal.MaterialExpressionFrac);link(uv,uv_repeat,'Input')
patch_size=node(unreal.MaterialExpressionConstant2Vector,r=.045,g=.10)
uv_scale=node(unreal.MaterialExpressionMultiply);link(uv_repeat,uv_scale,'A');link(patch_size,uv_scale,'B')
patch_offset=node(unreal.MaterialExpressionConstant2Vector,r=.432,g=.31)
uv_patch=node(unreal.MaterialExpressionAdd);link(uv_scale,uv_patch,'A');link(patch_offset,uv_patch,'B')
grain_texture=unreal.load_asset('/Game/_Assets/Weapons/Textures/Weapons/Polearms/Clean/T_Polearm_BaseColor')
grain=node(unreal.MaterialExpressionTextureSample,texture=grain_texture,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR);link(uv_patch,grain,'UVs')
grey=node(unreal.MaterialExpressionDesaturation);link(grain,grey,'Input','RGB')
one=node(unreal.MaterialExpressionConstant,r=1);link(one,grey,'Fraction')
finish=node(unreal.MaterialExpressionVertexColor)
detail=node(unreal.MaterialExpressionLinearInterpolate);link(one,detail,'A');link(grey,detail,'B');link(scalar('MetalGrain',.045),detail,'Alpha')
tint=node(unreal.MaterialExpressionVectorParameter,parameter_name='MetalColor',default_value=unreal.LinearColor(.30,.20,.085,1))
root_tint=node(unreal.MaterialExpressionVectorParameter,parameter_name='RootMetalColor',default_value=unreal.LinearColor(.185,.132,.062,1))
haft_tint=node(unreal.MaterialExpressionVectorParameter,parameter_name='HaftRootMetalColor',default_value=unreal.LinearColor(.263,.181,.086,1))
root_kind=node(unreal.MaterialExpressionLinearInterpolate);link(haft_tint,root_kind,'A');link(root_tint,root_kind,'B');link(finish,root_kind,'Alpha','A')
finish_tint=node(unreal.MaterialExpressionLinearInterpolate);link(root_kind,finish_tint,'A');link(tint,finish_tint,'B');link(finish,finish_tint,'Alpha','B')
color=node(unreal.MaterialExpressionMultiply);link(finish_tint,color,'A');link(detail,color,'B')
patina=node(unreal.MaterialExpressionMultiply);link(color,patina,'A');link(finish,patina,'B','R');ME.connect_material_property(patina,'',unreal.MaterialProperty.MP_BASE_COLOR)
inverse=node(unreal.MaterialExpressionOneMinus);link(finish,inverse,'Input','R')
range_node=node(unreal.MaterialExpressionMultiply);link(inverse,range_node,'A');link(scalar('RecessRoughness',.06),range_node,'B')
root_rough=node(unreal.MaterialExpressionLinearInterpolate);link(scalar('HaftRootRoughness',.40),root_rough,'A');link(scalar('RootRoughness',.48),root_rough,'B');link(finish,root_rough,'Alpha','A')
finish_rough=node(unreal.MaterialExpressionLinearInterpolate);link(root_rough,finish_rough,'A');link(scalar('Roughness',.38),finish_rough,'B');link(finish,finish_rough,'Alpha','B')
rough=node(unreal.MaterialExpressionAdd);link(range_node,rough,'A');link(finish_rough,rough,'B')
wear=node(unreal.MaterialExpressionMultiply);link(finish,wear,'A','G');link(scalar('PolishedRidge',.12),wear,'B')
rough_final=node(unreal.MaterialExpressionSubtract);link(rough,rough_final,'A');link(wear,rough_final,'B');ME.connect_material_property(rough_final,'',unreal.MaterialProperty.MP_ROUGHNESS)
ME.connect_material_property(one,'',unreal.MaterialProperty.MP_METALLIC)
ME.layout_material_expressions(mat);ME.recompile_material(mat)
for surface,tint,rough,detail in [('SculptedHead',(.185,.132,.062),.48,.045),('SculptedEdge',(.30,.225,.12),.40,.035)]:
 name='MI_Polearm5_'+surface
 inst=unreal.load_asset(MP+'/'+name) if unreal.EditorAssetLibrary.does_asset_exist(MP+'/'+name) else AT.create_asset(name,MP,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
 ME.set_material_instance_parent(inst,mat)
 ME.set_material_instance_vector_parameter_value(inst,'MetalColor',unreal.LinearColor(*tint,1))
 for k,v in {'Roughness':rough,'MetalGrain':detail}.items():ME.set_material_instance_scalar_parameter_value(inst,k,v)
 ME.update_material_instance(inst)
print('Updated continuous sculpted head in antique gold; haft preserved')
