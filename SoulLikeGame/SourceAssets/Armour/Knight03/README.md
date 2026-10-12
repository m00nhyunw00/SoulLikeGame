# Knight03 — 사진 기반 백기사 방어구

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

전용 재질은 `/Game/_Assets/Armour/Materials/MI_knight_03_*`, 표면 텍스처는 `/Game/_Assets/Armour/Textures/T_knight_03_*`에 있다. 백기사 수정에서는 노출되는 겉판을 새 토폴로지로 다시 만들고 기존 장비의 아틀라스 재질을 제거한다. `Metal/Leather/Mail/Cloth`는 독립 표면이며 모든 금속 부위가 같은 은백색 재질 계열을 사용한다. 이전 `reference_material_provenance.json`은 기준 조사 기록이며 새 겉판의 재질 공급원이 아니다. 자세한 수정 기준은 `WHITE_KNIGHT_DESIGN.md`에 있다.

## 착용

기존 `SLArmour` 방식으로 BP_Player의 Body에 상대 변환 identity, `NAME_None`, `SetLeaderPoseComponent(Body)`를 사용한다. Skeletal 투구를 head 소켓에 다시 이동시키지 않는다. 영구 BP 연결과 기준 메시·공유 스켈레톤은 수정하지 않았다.

투구는 Nasim Body의 342본 기준 자세를, 나머지 네 부위는 해당 기사 장비의 기준 자세와 `SK_Mannequin_UE5`를 유지한다. 본 이름만 같다고 서로 bind pose를 교환할 수 없다. Static→Skeletal 피벗 이동은 `knight03_model_stats.json`의 각 `offset`이며 단위는 cm다.

검증 시 Body와 Face는 표시하며 Hair Groom만 숨긴다. 투구 해제 시 Hair의 기존 visibility를 복구해야 한다. Beard/Mustache/Fuzz/Eyelashes/Eyebrows의 원래 상태는 유지했다.

## 편집 및 재현

- `Knight03_Construction.blend`: 개별 겉판·옆 날개 깃털·가동판·뒤 직물 안감을 분리한 편집 소스. 머리 위 새와 발톱 장식은 제거한다.
- `SM_*.fbx`: Static 교환 파일.
- `SKM_*.fbx`: Unreal에 저장된 기준 스켈레톤·LOD0 웨이트를 포함하는 Skeletal 교환 파일. Blender에서는 FBX의 `root` 노드가 Armature 오브젝트로 표현된다.
- `*_skin.json`: 생성 좌표와 정점별 웨이트, 피벗 이동.
- `ReferenceBasis`: 실제 기준 장비의 메시·본·웨이트·텍스처 및 사용자 컨셉.

Blender 4.5 LTS에서 `build_knight03.py`를 실행하면 기준 제작 단계를 거친 뒤 `redesign_white_knight.py`로 백기사 겉판을 다시 만든다. 현재 `.blend`를 직접 수정했으면 `export_construction.py`를 사용해 재생성 없이 FBX와 스킨 데이터를 갱신한다. 전체 재생성은 현재 구성 파일을 덮으므로 수동 편집본은 먼저 따로 저장한다. `redesign_white_knight.py`의 단독 실행 입력은 영구 보존한 `ReferenceBasis/white_redesign_base.blend`이며 `Saved`의 임시 백업에 의존하지 않는다.

일반 Python에서 `create_white_knight_surfaces.py`로 은백색 금속과 직물 표면을 만든다. Unreal에서는 자기 검증용 PIE를 종료한 뒤 `setup_white_knight_materials.py`, `import_part.py` 순서로 처리한다. 이전 `setup_reference_materials.py`를 실행하면 이전 톤으로 되돌아가므로 백기사 재현에는 사용하지 않는다. `import_part.py`에는 `part`를 `helmet/knight/pants/glove/boot` 중 하나로 전달한다. 기존 에셋의 무단 덮어쓰기를 막는 작업 소유권 기록이 필요하다. 무거운 임포트·LOD·저장은 스킬의 실행 규칙에 따른 독립 globals의 일회성 Slate post-tick 콜백에서 실행한다.

`create_white_knight_ornaments.py`는 부위별 4K 음각·낮은 양각 노멀과 마모 마스크를 생성한다. `apply_white_knight_detail.py`가 기존 금속 UV0를 보존하며 두 번째 UV에 문양 영역을 배치한다. 큰 능선·판금 겹침·테두리는 실제 형상이며, 미세한 조각선은 표면 노멀맵이다. `Ornament_Mask`의 R/G/B/A는 각각 홈의 때, 마찰 광택, 음각선, 방향성 잔흠집이다. 재현 시 이 두 스크립트와 재질 설정을 함께 적용한다.

사용자의 추가 요청에 따라 음각의 명암과 깊이 표현을 강화하고, 별도 `Ornament_Inlay` 마스크로 흉갑·전완·다리의 일부 곡선 홈에만 금색 상감을 배치한다. 음각선은 3배 해상도로 그린 뒤 축소해 계단 현상을 줄인다. 노멀맵의 최대 홈 깊이는 제작용 환산치 0.075cm이며 실제 기하학적 구멍을 의미하지 않는다.

다섯 부위 임포트 후 `configure_glove_lods.py`, `verify_and_lods.py`, `verify_bind_transforms.py`, `export_skeletal.py`를 실행한다. 장갑은 전용 `LOD_knight_03_Gloves` 설정에서 내피와 손가락 경계·부피를 보존한다. 일반 자동 감소율을 적용하면 먼 거리에서 내피가 줄어 피부가 드러날 수 있으므로 이 단계를 생략하지 않는다. `check_skeletal_exchange.py`는 Blender에서 최종 Skeletal FBX의 본과 웨이트를 다시 읽는다.

새 checkout에서 `Saved` 작업 기록이 없으면 `prepare_reimport.py`를 먼저 실행한다. 영구 `asset_manifest.json`과 파일 해시가 일치하는 기존 Knight03 에셋에 한해 임포트 소유권 기록을 복원한다. 이미 사용자가 수정한 같은 이름의 에셋이 있으면 중단한다. 첫 재생성 전에 편집본을 보존하고 변경을 검토한다.

## 검증 자료

`*_verification.json`, `bind_transform_verification.json`, `skeletal_fbx_verification.json`은 수치 검사다. `Preview`에는 실제 Unreal 착용·관절·Static 및 추가 최종 검토 화면을 보존한다. 대표 자세 검증은 모든 애니메이션 프레임과 표정의 무관통을 보장하지 않는다.

`combination_validation.py`는 신발만 잠시 숨긴 상태에서 바지의 종아리·발목 길이와 무릎 굽힘을 확인하고 기존 표시 상태를 복구한다. 이 검사에서 발이 맨발로 보이는 것은 의도한 조건이며, 신발을 착용한 밑창에서 피부가 비치는 결함과 구분한다.

플레이어의 `LODSync`가 Body의 실제 LOD를 다시 설정하므로 `set_forced_lod(1)` 호출만으로 LOD0 검사라고 기록하면 안 된다. 관절 검사는 촬영 시 `get_predicted_lod_level()`을 기록한다. `ReferenceBasis/body_lod1_rest.json`은 실제 렌더 LOD1의 읽기 전용 측정이며, 새 장갑의 내피 피팅에 사용한다. 장갑은 기존 71본 계층을 유지하고 그 계층에 없는 손가락 half-angle 영향은 인접 기본 본으로 분배한다. 실제 동작과 LOD 검증 결과는 별도로 확인해야 한다.

원본 사진에 보이지 않는 등판·허리 뒤·잠금 구조는 앞면 디자인과 기준 장비의 가동 구조를 이어 설계했다.

Revision 33에서는 허리띠·하단 가동판·앞옆 태싯·뒤 덮개가 모두 `knight`(상의)에 속한다. 뒤 덮개와 짧은 안감은 각각 중앙이 연결된 한 장이며 pelvis에 고정한다. 하의에는 허리부터 발목까지의 연속 내피와 허벅지·무릎 판금이 남는다. `refine_white_chest_skirt.py`는 두 부위의 동일 bind를 검증하고 소속을 바꾸며, `refine_white_waist_coverage.py`는 실제 몸 표면을 삼각형 단위로 잘라 연속된 허리 끝단과 가랑이 커버리지를 만든다. 상하의 내피는 허리 안쪽에서 겹친다.

이미 BP에서 사용하는 Static은 삭제하지 않는다. `import_part.py`가 임시 에셋에 FBX를 읽고 기존 Static의 형상·재질 슬롯을 갱신하며, 사용자 BP 참조와 기존 BodySetup·드롭 충돌은 보존한다. 임시 임포트 에셋은 저장 후 제거한다.

`refine_white_plate_separation.py`는 서로 교차하던 등판·뒤 허벅지 겹판의 벽을 분리하고 리벳 위치를 함께 맞춘다. 렌더링·금속 재질을 바꾸지 않고 기하학적 교차를 제거한다. 표면 검수에는 기존 DevMap 조명과 기본 Lumen 설정을 사용한다. 이전의 고품질 조명 촬영만으로 이 문제의 해결을 판정하지 않는다.

Revision 37의 `refine_white_dorsal_surface.py`는 등판 겹판마다 반복되던 좁은 세로 굴곡을 없애고 완만한 중앙 곡률로 연결한다. 이 굴곡과 겹판 경계가 만나 생기던 바둑판 모양의 반사는 원래 DevMap 조명의 아래쪽 시점에서 다시 확인했다. 넓은 판금의 원본 곡면 격자는 내보낼 때 유지한다. 최신 검증 사진은 `Preview/index.json`의 `white37` 목록이며, 재질·프로젝트 렌더 설정은 이번 수정에서 변경하지 않았다.

최신 마감은 은백색 바탕에 소량의 잔흠집·모서리 마찰만 남긴다. 바지 내피는 `refine_white_runtime_knees.py`에서 실제 Body LOD1 표면과 웨이트로 다시 맞추며, 무릎은 0.65cm, 허벅지·종아리는 0.42cm의 제작 여유를 둔다. 기존 바지의 본 150개와 bind pose는 유지한다. 중앙 골반의 소량 반대편 보정 웨이트는 실제 Body의 전체 웨이트 벡터와 출처 정점을 대조해 기록하며 팔다리의 임의 좌우 혼입으로 허용하지 않는다.

`refine_white_collar_lining.py`는 승모근 내피를 실제 몸 표면에 0.40cm 여유로 맞추고 해당 표면의 웨이트를 보간한다. 목과 어깨 연결부에 새 금속판을 추가하지 않는다. 이 수치는 제작 여유이며 실제 관통 판정은 저장된 메시의 Unreal 착용 사진을 따른다.

목과 승모근에는 Face 컴포넌트의 표면도 포함된다. `refine_white_face_neck.py`는 읽기 전용으로 측정한 `ReferenceBasis/face_lod1_rest.json`을 이용해 해당 경계를 0.60cm 여유의 유연한 내피로 연결한다. `refine_white_thigh_clearance.py`는 좌우 공통 단면으로 허벅지 판금과 내피 사이를 보정한다. Body·Face를 숨기거나 기준 메시를 변형하지 않는다.

드롭용 Static에서도 내피 경계를 확인한다. `refine_white_drop_seams.py`는 목 정면 상단과 허리의 내피를 판금 안쪽으로 정리한다. 목 옆·어깨의 피부 커버리지는 보존한다. 최종 바지 내피는 `refine_white_waist_coverage.py`에서 절단 평면과 만나는 새 정점·웨이트를 보간해 허리·발목의 연속 마감선을 만든다. 착용용과 드롭용 모두 같은 형상을 사용하며 무릎 굽힘과 허리 안쪽을 다시 확인한다.
