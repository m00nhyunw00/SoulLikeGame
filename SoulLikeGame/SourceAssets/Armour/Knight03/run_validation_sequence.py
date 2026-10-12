"""Run actual-view checks sequentially, never overlap pose/camera callbacks."""
import unreal,json,traceback
from pathlib import Path
P=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Armour/Knight03';W=P.parents[2]/'Saved/AssetEditSessions/20261012_Knight03'
prefix=globals().get('prefix','white25')
jobs=globals().get('jobs',[
 ('capture_quality_set.py','detail','capture_done.txt',{'shots':['chest','quarter','gloves','legs','rear_chest']}),
 ('capture_set.py','default','capture_done.txt',{'shots':['front','side','back','helmet','rear_legs']}),
 ('pose_validation.py','motion','results.json',{}),
 ('joint_validation.py','joints','results.json',{}),
 ('combination_validation.py','pants','results.json',{}),
 ('lod_validation.py','lods','results.json',{})
])
for _,name,marker,_ in jobs:assert not (W/(prefix+'_'+name+'_'+marker)).exists(),'Use a fresh validation prefix.'
index=0;active=False
def step(dt):
 global index,active
 try:
  filename,name,marker,extra=jobs[index];tag=prefix+'_'+name
  if not active:
   (W/(prefix+'_sequence_progress.json')).write_text(json.dumps({'stage':name,'completed':[j[1] for j in jobs[:index]]}))
   source=P/filename;env={'__name__':'validation','tag':tag,**extra}
   exec(compile(source.read_text(),str(source),'exec'),env,env);active=True
  for suffix in ['error.txt','capture_error.txt']:
   error=W/(tag+'_'+suffix)
   if error.exists():raise RuntimeError(error.read_text())
  if (W/(tag+'_'+marker)).exists():
   index+=1;active=False
   if index==len(jobs):
    unreal.unregister_slate_post_tick_callback(handle)
    (W/(prefix+'_sequence_complete.json')).write_text(json.dumps({'completed':[j[1] for j in jobs],'visual_review_pending':True},indent=2))
 except Exception:
  unreal.unregister_slate_post_tick_callback(handle);(W/(prefix+'_sequence_error.txt')).write_text(traceback.format_exc())
handle=unreal.register_slate_post_tick_callback(step)
