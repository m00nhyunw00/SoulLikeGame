"""UE 5.8 Cascade parry sparks; only creates/updates the owned Parry folder.

Run inside Unreal Editor. All changes use editor property notifications so GPU
distributions rebuild. No weapon, Blueprint, source effect or map is changed.
"""
import json
from pathlib import Path
import unreal as u

ROOT=Path(u.Paths.project_dir()).resolve()
OUT=ROOT/'SourceAssets/Effects/ParrySparks'
WORK=ROOT/'Saved/AssetEditSessions/20261012_ParrySparks'
BASE='/Game/_Assets/Particle/Parry'
SOURCE='/Game/_Assets/Particle/Realistic_Starter_VFX_Pack_Vol2/Particles/Hit/P_Wood'
SYSTEM=BASE+'/P_Parry_Sparks'
MATERIAL=BASE+'/M_Parry_Spark'
assert not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world(), 'Run outside PIE'
OUT.mkdir(parents=True,exist_ok=True)
WORK.mkdir(parents=True,exist_ok=True)
ps=u.load_asset(SYSTEM) if u.EditorAssetLibrary.does_asset_exist(SYSTEM) else u.EditorAssetLibrary.duplicate_asset(SOURCE,SYSTEM)
assert ps and ps.get_class().get_name()=='ParticleSystem'
changes=[]

def obj(name):
    value=u.load_object(None,ps.get_path_name()+':'+name)
    assert value and value.get_path_name().startswith(ps.get_path_name()+':'),name
    return value

def edit(value,**props):
    # Toolset API handles legacy enum/struct types not wrapped by Python.
    schema=json.loads(u.ToolsetLibrary.list_struct_properties(value.get_class()))
    assert set(props)<=set(schema),(value.get_path_name(),set(props)-set(schema))
    before=u.ToolsetLibrary.get_object_properties(value,list(props))
    assert u.ToolsetLibrary.set_object_properties(value,json.dumps(props)),value.get_path_name()
    after=u.ToolsetLibrary.get_object_properties(value,list(props))
    changes.append({'object':value.get_path_name(),'before':json.loads(before),'after':json.loads(after)})

def vec(v):return dict(zip(('x','y','z'),v))
def uniform(path,minimum,maximum,vector=False):
    props={'min':vec(minimum) if vector else minimum,'max':vec(maximum) if vector else maximum}
    edit(obj(path),**props)

# Analytic tapered sprite: no wood texture or tiled debris silhouette.
mat=u.load_asset(MATERIAL) if u.EditorAssetLibrary.does_asset_exist(MATERIAL) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_Parry_Spark',BASE,u.Material,u.MaterialFactoryNew())
mel=u.MaterialEditingLibrary
mel.delete_all_material_expressions(mat)
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('two_sided',True)
mel.set_material_usage(mat,u.MaterialUsage.MATUSAGE_PARTICLE_SPRITES)

def node(cls,x,y,**props):
    n=mel.create_material_expression(mat,cls,x,y)
    for k,v in props.items():n.set_editor_property(k,v)
    return n
def inputs(*names):
    result=[]
    for name in names:
        entry=u.CustomInput();entry.set_editor_property('input_name',name);result.append(entry)
    return result
uv=node(u.MaterialExpressionTextureCoordinate,-900,-180)
age=node(u.MaterialExpressionParticleRelativeTime,-900,0)
eye=node(u.MaterialExpressionEyeAdaptation,-900,180)
power=node(u.MaterialExpressionScalarParameter,-900,350,parameter_name='SparkIntensity',default_value=4.0)
shape=node(u.MaterialExpressionCustom,-500,-180,description='Soft tapered sliver; analytic antialiased edge',output_type=u.CustomMaterialOutputType.CMOT_FLOAT1,inputs=inputs('UV','Age'),code='''
float2 p=UV*2-1;
float edge=1-(p.x*p.x+p.y*p.y);
float aa=max(fwidth(edge),0.015);
float mask=smoothstep(-aa,aa,edge)*pow(saturate(edge),0.55);
return mask*(1-smoothstep(0.18,1.0,Age));
''')
energy=node(u.MaterialExpressionCustom,-500,180,description='Hot amber cools to dull orange; exposure compensation only reduces energy',output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,inputs=inputs('Age','Eye','Intensity'),code='''
float3 hot=float3(1.0,0.48,0.11);
float3 cool=float3(0.46,0.085,0.008);
float3 rgb=lerp(hot,cool,smoothstep(0.05,0.9,Age));
return rgb*Intensity/max(1.0,Eye);
''')
for src,out,dest,pin in [(uv,'',shape,'UV'),(age,'',shape,'Age'),(age,'',energy,'Age'),(eye,'',energy,'Eye'),(power,'',energy,'Intensity')]:assert mel.connect_material_expressions(src,out,dest,pin)
assert mel.connect_material_property(shape,'',u.MaterialProperty.MP_OPACITY)
assert mel.connect_material_property(energy,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(mat)

# Keep the source's world-space one-shot calling convention and GPU collision.
# Four unused wood/smoke layers have zero spawn, and no wood material references.
for module in (0,18,2,3,1,5):
    edit(obj(f'ParticleModuleRequired_{module}'),material={'refPath':mat.get_path_name()},screenAlignment='PSA_Velocity',interpolationMethod='PSUVIM_None',subImages_Horizontal=1,subImages_Vertical=1,emitterDuration=0.08,emitterLoops=1,bUseLocalSpace=False,bUseVelocityForMotionBlur=False)
for index,low,high in [(0,34,44),(20,18,26),(3,0,0),(6,0,0),(5,0,0),(7,0,0)]:
    edit(obj(f'ParticleModuleSpawn_{index}'),burstList=[{'count':high,'countLow':low,'time':0.0}] if high else [])
    edit(obj(f'ParticleModuleSpawn_{index}.RequiredDistributionSpawnRate'),constant=0.0)

for size,velocity,rotation,rotation_rate,drag,accel,life,smin,smax,vmin,vmax in [
    (0,0,0,0,0,0,(0.28,0.50),(0.80,6.0,0.80),(1.35,11.0,1.35),(-285,-285,-45),(285,285,270)),
    (18,13,16,3,2,10,(0.18,0.34),(0.38,1.5,0.38),(0.72,3.6,0.72),(-165,-165,-35),(165,165,175))]:
    uniform(f'ParticleModuleLifetime_{size}.DistributionLifetime',*life)
    dist=obj(f'ParticleModuleSize_{size}.DistributionVectorUniform_1')
    edit(dist,lockedAxes='EDVLF_None')
    uniform(f'ParticleModuleSize_{size}.DistributionVectorUniform_1',smin,smax,True)
    uniform(f'ParticleModuleVelocity_{velocity}.DistributionVectorUniform_0',vmin,vmax,True)
    uniform(f'ParticleModuleRotation_{rotation}.DistributionStartRotation',0.0,0.0)
    uniform(f'ParticleModuleRotationRate_{rotation_rate}.DistributionFloatUniform_0',0.0,0.0)
    edit(obj(f'ParticleModuleAccelerationDrag_{drag}.DistributionDragCoefficient'),constant=1.2)
    edit(obj(f'ParticleModuleAccelerationConstant_{accel}'),acceleration=vec((0,0,-980)))
for collision in (0,1):
    edit(obj(f'ParticleModuleCollisionGPU_{collision}.ResilienceDistribution'),constant=0.18)
    edit(obj(f'ParticleModuleCollisionGPU_{collision}'),friction=0.40)

for index,name in [(1,'hot_slivers'),(0,'cooling_flecks'),(3,'unused_smoke_zero_spawn'),(5,'unused_wood_zero_spawn'),(2,'unused_dirt_zero_spawn'),(4,'unused_wood_zero_spawn')]:
    obj(f'ParticleSpriteEmitter_{index}').set_editor_property('EmitterName',name)

ps.set_editor_property('use_fixed_relative_bounding_box',True)
ps.set_editor_property('fixed_relative_bounding_box',u.Box(min=u.Vector(-150,-150,-180),max=u.Vector(150,150,120)))
ps.set_editor_property('warmup_time',0.0)
ps.set_editor_property('thumbnail_warmup',0.12)
ps.set_editor_property('auto_deactivate',True)
# Final required-module notification rebuilds GPU resources after child edits.
obj('ParticleModuleRequired_0').set_editor_property('EmitterDuration',0.08)
for asset in (mat,ps):assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
task=u.AssetExportTask();task.object=ps;task.filename=str(OUT/'P_Parry_Sparks.t3d');task.automated=True;task.prompt=False;task.exporter=u.ObjectExporterT3D();assert u.Exporter.run_asset_export_task(task)
(WORK/'build_changes.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
(WORK/'checkpoint.json').write_text(json.dumps({'stage':'Built; actual runtime day/night QA pending','system':SYSTEM,'material':MATERIAL,'own_PIE':False},indent=2))
print('BUILT',SYSTEM,MATERIAL,len(changes),'edits; runtime review pending')
