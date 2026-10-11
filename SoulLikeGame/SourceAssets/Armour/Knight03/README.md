# Knight03 — 사진 기반 기사 방어구

작업 상태와 최종 검증 판정은 `quality_review.json`에 기록한다. 이 문서만으로 품질 통과를 뜻하지 않는다.

## 에셋

모든 메시의 Unreal 폴더는 `/Game/_Assets/Armour/Meshes`다. 장갑과 신발은 각각 좌우 한 쌍을 한 에셋으로 묶었다.

| 부위 | Static | Skeletal | 기준 메시 |
| --- | --- | --- | --- |
| 투구 | SM_helmet_03 | SKM_helmet_03 | Nasim Body bind, Helmet01 착용 기준 |
| 몸통 | SM_knight_03 | SKM_knight_03 | BP_Chest2 / SKM_knight_01 |
| 바지 | SM_pants_03 | SKM_pants_03 | BP_Pants2 / SKM_pants_05 |
| 장갑 | SM_glove_03 | SKM_glove_03 | BP_Gloves2 / SKM_glove_01 |
| 신발 | SM_boot_03 | SKM_boot_03 | BP_Boots2 / SKM_boot_04 |

전용 재질은 `/Game/_Assets/Armour/Materials/MI_knight_03_*`, 새 표면 텍스처는 `/Game/_Assets/Armour/Textures/T_knight_03_*`에 있다. 몸통·바지·신발의 원본 표면을 보존한 부분에만 해당 원본의 UV 및 텍스처를 사용했다. 장갑 내피는 검은 가죽 재질이며 새 판금에는 독립 UV와 전용 Metal/Leather/Mail 표면을 사용한다. `reference_material_provenance.json`에 조사한 기준 재질을 기록했다.

## 착용

기존 `SLArmour` 방식으로 BP_Player의 Body에 상대 변환 identity, `NAME_None`, `SetLeaderPoseComponent(Body)`를 사용한다. Skeletal 투구를 head 소켓에 다시 이동시키지 않는다. 영구 BP 연결과 기준 메시·공유 스켈레톤은 수정하지 않았다.

투구는 Nasim Body의 342본 기준 자세를, 나머지 네 부위는 해당 기사 장비의 기준 자세와 `SK_Mannequin_UE5`를 유지한다. 본 이름만 같다고 서로 bind pose를 교환할 수 없다. Static→Skeletal 피벗 이동은 `knight03_model_stats.json`의 각 `offset`이며 단위는 cm다.

검증 시 Body와 Face는 표시하며 Hair Groom만 숨긴다. 투구 해제 시 Hair의 기존 visibility를 복구해야 한다. Beard/Mustache/Fuzz/Eyelashes/Eyebrows의 원래 상태는 유지했다.

## 편집 및 재현

- `Knight03_Construction.blend`: 개별 판금·깃털·날개·발톱을 분리한 편집 소스. 기준 Albedo 이미지를 패킹했다.
- `SM_*.fbx`: Static 교환 파일.
- `SKM_*.fbx`: Unreal에 저장된 기준 스켈레톤·LOD0 웨이트를 포함하는 Skeletal 교환 파일. Blender에서는 FBX의 `root` 노드가 Armature 오브젝트로 표현된다.
- `*_skin.json`: 생성 좌표와 정점별 웨이트, 피벗 이동.
- `ReferenceBasis`: 실제 기준 장비의 메시·본·웨이트·텍스처 및 사용자 컨셉.

Blender 4.5 LTS에서 `build_knight03.py`를 실행하면 구성 메시를 다시 만든다. 현재 `.blend`를 직접 수정했으면 `export_construction.py`를 사용해 재생성 없이 FBX와 스킨 데이터를 갱신한다. 전체 재생성은 현재 구성 파일을 덮으므로 수동 편집본은 먼저 따로 저장한다.

Unreal에서는 자기 검증용 PIE를 종료한 뒤 `setup_materials.py`, `setup_reference_materials.py`, `import_part.py` 순서로 처리한다. `import_part.py`에는 `part`를 `helmet/knight/pants/glove/boot` 중 하나로 전달한다. 기존 에셋의 무단 덮어쓰기를 막는 작업 소유권 기록이 필요하다. 무거운 임포트·LOD·저장은 `references/project-reference.md`에 따른 독립 globals의 일회성 Slate post-tick 콜백에서 실행한다.

다섯 부위 임포트 후 `configure_glove_lods.py`, `verify_and_lods.py`, `verify_bind_transforms.py`, `export_skeletal.py`를 실행한다. 장갑은 전용 `LOD_knight_03_Gloves` 설정에서 내피와 손가락 경계·부피를 보존한다. 일반 자동 감소율을 적용하면 먼 거리에서 내피가 줄어 피부가 드러날 수 있으므로 이 단계를 생략하지 않는다. `check_skeletal_exchange.py`는 Blender에서 최종 Skeletal FBX의 본과 웨이트를 다시 읽는다.

새 checkout에서 `Saved` 작업 기록이 없으면 `prepare_reimport.py`를 먼저 실행한다. 영구 `asset_manifest.json`과 파일 해시가 일치하는 기존 Knight03 에셋에 한해 임포트 소유권 기록을 복원한다. 이미 사용자가 수정한 같은 이름의 에셋이 있으면 중단한다. 첫 재생성 전에 편집본을 보존하고 변경을 검토한다.

## 검증 자료

`*_verification.json`, `bind_transform_verification.json`, `skeletal_fbx_verification.json`은 수치 검사다. `Preview`에는 실제 Unreal 착용·관절·Static 및 추가 최종 검토 화면을 보존한다. 대표 자세 검증은 모든 애니메이션 프레임과 표정의 무관통을 보장하지 않는다.

원본 사진에 보이지 않는 등판·허리 뒤·잠금 구조는 앞면 디자인과 기준 장비의 가동 구조를 이어 설계했다.
