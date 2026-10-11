# SoulLikeGame 방어구 기준

2026-10-11 실제 프로젝트에서 확인한 값이다. 새 작업에서는 현재 참조를 다시 읽고 변경된 부분을 갱신한다. 모든 캐릭터에 고정할 규격은 아니다.

## 경로와 이름

저장소는 `C:/workspace/GitHub/SoulLikeGame`, Unreal 프로젝트는 그 안의 `SoulLikeGame/`이다. 메시 폴더는 `/Game/_Assets/Armour/Meshes`, 재질/텍스처는 같은 Armour 아래 `Materials`, `Textures`다. 장비 BP는 `/Game/_Game/Blueprints/Equipments/Armour/`, 플레이어는 `/Game/_Game/Blueprints/Characters/BP_Player`다.

| 부위 | 기준 BP | Skeletal Mesh | Static Mesh | LOD0 삼각형 / 본 수 |
| --- | --- | --- | --- | --- |
| 갑옷 | BP_Chest2 | SKM_knight_01 | SM_Knight_01 | 15,110 / 150 |
| 바지 | BP_Pants2 | SKM_pants_05 | SM_pants_05 | 7,488 / 150 |
| 신발 | BP_Boots2 | SKM_boot_04 | SM_boot_04 | 3,638 / 150 |
| 장갑 | BP_Gloves2 | SKM_glove_01 | SM_glove_01 | 6,796 / 71 |
| 투구 | 없음 | SKM_helmet_01 | SM_helmet_01 | 52,621 / 342 |

기사 네 부위는 LOD 1개다. 투구는 LOD 3개이며 Skeletal 삼각형은 52,621 / 13,154 / 6,577, Static은 52,621 / 23,680 / 9,471이다. 새 디자인에 이 개수를 강제하지 않는다. 기존 Static은 convex collision이 없었고 투구도 같은 정책이며 Skeletal Physics Asset은 없다.

Static/Skeletal 원점은 다를 수 있다. 확인한 Z 중심 차이(Skeletal − Static)는 갑옷 약 117.144cm, 바지 62.502cm, 장갑 102.889cm, 신발 0cm다. 투구 Static에 `(0,0,155.793833)`cm를 더하면 Skeletal 몸 기준 위치와 일치한다. 이는 해당 파일의 기록이며 모든 새 장비에 무조건 적용할 값이 아니다. X/Y·회전도 정점 대응으로 검증한다.

## 플레이어와 스켈레톤

- Body: `/Game/_Assets/Characters/MetaHumans/Nasim_High/Body/SKM_Nasim_BodyMesh`
- Face: `/Game/_Assets/Characters/MetaHumans/Nasim_High/Face/SKM_Nasim_FaceMesh`
- Body skeleton: `/Game/_Assets/Characters/MetaHumans/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel`
- 기사 네 부위 skeleton: `/Game/_Assets/Armour/Base/SK_Mannequin_UE5`

CharacterMesh0 상대 Z=-89cm, yaw=-90°, scale=1. 기사 ArmourMesh 상대 변환은 identity다. `Source/SoulLikeGame/Equipments/SLArmour.*`의 부착 로직을 확인한다. 확인 당시 Body에 NAME_None, SnapToTarget으로 붙이고 `SetLeaderPoseComponent(Character->GetMesh())`를 사용했다. Skeletal 투구를 head 소켓에 이중으로 이동시키지 않는다.

Body는 342본/4LOD. head index=9, 기준 위치 약 `(0.000413,0.855277,155.793833)`cm. neck_01 index=7, Z=145.757; neck_02 index=8, Z=150.710이다. 기사 mannequin의 head Z=162.575로 Nasim보다 약 6.78cm 높다. 같은 본 이름이 같은 bind pose를 뜻하지 않는다. 투구는 Body의 정확한 본 계층·기준 변환과 skeleton을 사용했다.

Face는 별도 skeleton(875본)이며 목까지 포함한다. Face Z 범위는 134.711–172.507cm. 목/어깨 정점까지 합친 Face 전체 너비를 두개골 폭으로 쓰지 않는다. Hair, Beard, Mustache, Fuzz, Eyelashes, Eyebrows는 별도 Groom이다. 투구 착용 시 Face는 표시하고 Hair Groom만 숨긴다. 나머지 Groom은 기존 표시 상태를 유지한다. 그 상태로 실제 착용한 앞·뒤·측면과 관련 대표 자세에서 판금 밖으로 튀어나오는 부분이 없으면 규격을 충족한다. 해제 시 Hair의 이전 visibility를 복구한다. CharacterMesh0 전체를 숨기면 몸도 사라진다.

## 부위별 웨이트

기준 장비의 실제 vertex bone weights를 읽어 사용 본, 영향 수, 좌우, 관절 혼합 구간을 확인한다. 전체 본 수만으로 스킨을 추정하지 않는다. 새 토폴로지에는 해당 부위 표면/본 대응을 이용해 전이하고 필요하면 Body 기준 자세로 좌표를 변환한다. 가까운 정점만 선택하면 좌우 팔다리나 겹친 판금의 웨이트가 섞일 수 있다.

기사 네 부위의 원본 웨이트를 실측한 `SourceAssets/Armour/Helmet/knight_reference_weights.json`에는 본별 영향 정점 수·좌표 범위·영향 수 분포가 있다. 그 파일의 투구 항목은 초기 제작 시점의 기록이며, 수정된 투구는 `helmet01_asset_report.json`과 현재 에셋에서 실제 웨이트를 다시 읽는다. 갑옷은 정점당 2–8본, 바지는 1–12본(대부분 2–7), 신발은 1–4본, 장갑은 1–7본, 투구는 1–2본이었다. 갑옷·바지는 mannequin 보정 본을 다수 사용하며 신발에는 ball/foot/calf/ankle, 장갑에는 metacarpal/손가락/손목/아래팔 본이 실제로 사용된다. 새 에셋의 영향 수를 무조건 2나 4로 잘라 기존 굽힘을 손상시키지 않는다. 원본 영향 수와 런타임 예산을 비교해 결정한다.

- 투구 외피는 head에 rigid하게, 남은 하단 내피 일부는 head–neck_01에서 혼합했다. Face의 실제 목을 보이게 하기 위해 인공 목 칼라는 제거했다. 다른 부위에 이 규칙을 적용하지 않는다. 엔진 조회에 `(root,0)` 같은 항목이 포함되므로 유효 영향만 검사한다.
- 갑옷은 흉갑과 어깨판/팔·허리의 가동 부분을 구분한다. 어깨 올림과 공격 시 겨드랑이를 검사한다.
- 바지는 골반과 좌우 허벅지·무릎을 분리하고, 앉기/구르기에서 가랑이·갑옷 밑단을 확인한다.
- 장갑은 각 손가락 계층·손목 전이와 주먹을 쥔 상태를 확인한다.
- 신발은 발목·발끝/종아리 영향과 바지 밑단, 걷기의 발끝 굽힘을 확인한다.

완성 투구 소스는 프로젝트 `SourceAssets/Armour/Helmet/`의 `SM_helmet_01.blend`, `.fbx`, `build_helmet01.py`, `import_helmet01.py`, `setup_helmet01_materials.py`, `finalize_helmet01.py`에 있다. `helmet01_model_stats.json`과 `helmet01_asset_report.json`에 크기·변환·검증 결과가 있다. **Helmet 01 전용 스크립트를 새 요청에 그대로 실행해 기존 투구를 덮지 않는다.** 필요한 구조만 새 경로·대상에 맞춰 재사용한다.

## Unreal 실행과 임포트

Rider `ue_health`로 프로젝트 연결을 확인한다. UE 5.8.2에서 확인한 방법이며 API는 실행 중인 엔진에서 조회한다. 재시작은 실제 엔진 경로와 .uproject를 명시한다.

Rider TaskGraph 내부의 FBX 임포트와 무거운 mesh/LOD build에서 재진입 문제가 발생했다. 이 환경에서는 독립 Python dict의 일회성 Slate post-tick으로 실행하고 **작업 전에 자신을 해제**한다. 여러 프레임 촬영도 독립 globals를 유지하고 마지막/예외 경로에서 해제한다. 이 방식으로도 무거운 메시 작업 이후 Rider Python 호출이 충돌한 사례가 있다. 같은 증상이 재현되면 저장 성공·미저장 패키지 없음을 먼저 확인하고 에디터를 정상 재시작한 뒤 다음 조회를 진행한다. 이전 Rider 호출의 locals/globals가 다음 프레임에 남는다고 가정하지 않는다.

```python
ctx = {'__name__': 'armour_once', 'unreal': unreal,
       'script_path': script_path, 'result_path': result_path}
exec('''def run(dt):
 unreal.unregister_slate_post_tick_callback(handle)
 import traceback
 try:
  job = {'__name__': 'armour_job'}
  exec(script_path.read_text(encoding='utf-8'), job, job)
  result_path.write_text('SUCCESS')
 except Exception:
  result_path.write_text(traceback.format_exc())
handle = unreal.register_slate_post_tick_callback(run)
''', ctx, ctx)
```

완료 파일·로그·실제 에셋 확인 후 다음 단계로 넘어간다. 레거시 FBX 경로에는 `FbxFactory`를 명시한다. 현재 `Interchange.FeatureFlags.Import.FBX`를 기록하고 임시 0 설정 후 finally로 복구한다. 새 이름은 replace_existing=False, 같은 작업의 산출물 수정에만 True를 사용한다.

GeometryScript로 Static에서 Skeletal을 만들 때 실제 Body bone info를 복사하고 `mesh_create_bone_weights` 후 웨이트를 설정한다. `use_mesh_bone_proportions=True`로 기준 변환을 보존했다. 소스와 렌더 데이터의 정점/본/웨이트/재질을 확인한다.

일부 판금 가장자리에서 import tangent가 0이 되었다. 실제 tangent 길이를 검사하고 `GeometryScript_Normals.compute_tangents` 결과를 유지한 채 에셋에 복사해 해결했다. 노멀맵을 꺼서 문제를 가리지 않는다. 모든 메시의 필수 고정 옵션으로 만들 필요는 없다.

DynamicMesh를 에셋으로 다시 쓸 때 Material ID만 존재한다고 연결을 보장하지 않는다. 대응하는 material interface와 slot name 배열도 명시해 보존하고, 내피·판금 등의 실제 section 재질을 화면에서 재확인한다.

고정 포즈는 animation single node에서 play rate=0, position 설정 후 다음 프레임의 본 변환을 읽는다. 자신의 PIE에서만 장비·Face/Groom·카메라를 바꾸고 종료해 복구한다. 촬영은 HighResShot 등 실제 Unreal 결과를 사용한다.
