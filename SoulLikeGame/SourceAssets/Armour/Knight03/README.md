# Knight03 — 사진 기반 백기사 방어구

작업 상태와 최종 검증 판정은 `quality_review.json`에 기록한다. 이 문서만으로 품질 통과를 뜻하지 않는다.

## 최신 Revision 44 — 앞뒤 허리 관절과 겨드랑이 마감

상의 `SM_knight_03`와 `SKM_knight_03`를 함께 수정했다. 앞쪽 3 cm 가죽 허리띠를 뒤쪽까지 이어 붙이고, 등판을 몸통 상부와 골반을 따르는 하부 판금으로 나눴다. 허리 안쪽에는 7.4 cm의 숨은 겹침을 두고 끝을 안으로 넣었다. 앞뒤 상부 판금은 동일한 몸통 웨이트를 사용하며, 허리 아래 판금·띠는 전면 허리판과 같은 pelvis를 따른다. 허리 이음부를 가로지르던 금색 장식도 각 판금에 맞춰 분리했다.

겨드랑이 곡선을 따라 폭 4 mm의 금색 마감과 반지름 1.15 mm의 둥근 가장자리를 붙였다. 몸통 판금이 팔·허벅지 보정 본에 끌려가던 영향을 정리하고, 등판 아래의 내피를 같은 움직임과 안쪽 여유에 맞췄다. 가동을 위해 열려 있는 겨드랑이 부분은 유연한 내피를 유지한다. 기존 은백색·금색 재질, 다른 네 부위, 2번 기준 장비, Body, 공유 스켈레톤, BP와 맵은 변경하지 않았다.

실제 BP_Player 착용 화면에서 정지 앞·뒤·옆, 달리기, 걷기, 한손/양손 공격, 방어, 구르기를 재확인했다. 7개 애니메이션의 63개 자세 표본으로 허리 겹침과 판금 아래 후면 내피를 검사했다. Static/Skeletal LOD0 형상 차이는 0.000003 cm 미만이며, 본 계층·bind pose·정규화 웨이트·재질 슬롯·UV·탄젠트·4단계 LOD 및 Skeletal FBX 재열기를 검증했다. 표본 검사 결과이며 모든 애니메이션 프레임을 보증하지 않는다.

최신 결과는 `Preview/Paladin44`, 구조 변경 기록은 `paladin_waist_articulation_revision.json`, 판정은 `quality_review.json`에 있다. 재현 스크립트는 `refine_paladin_waist_articulation.py`이며 `-- <revision43.blend> <출력 폴더>`를 인자로 받는다. 이번 작업의 원본 백업은 `Saved/AssetEditSessions/20261014_Knight03_Waist/Before`에 보존했다. 최종 편집 원본과 두 FBX는 이 폴더의 기존 파일명으로 갱신했다.

## Revision 43 — Chest2 기준 몸통과 밀착형 허벅지, 길어진 뒤 천

상의는 Chest2의 실제 단면과 웨이트를 기준으로 등·옆구리·허리를 하나의 연속 판금으로 다시 만들었다. 견갑부의 볼륨과 들어간 허리선을 유지하고, 이전 등판 사이의 세로 틈 및 허리의 중복 가로 마감을 제거했다. 가슴 위쪽 입구는 몸에 가깝게 조정했다. 바지는 세 장의 햄스트링 덮개를 허벅지 전체를 감싸는 판금으로 교체하고 다리와의 여유를 줄였다. 세로 각짐과 가로 굴곡을 정리했으며, 금색 장식과 얕은 양각을 유지했다. 뒤쪽 보호 길이를 2.4 cm 늘리되 무릎 뒤는 비워 둔다.

허벅지 크기를 먼저 줄인 뒤 엉덩이 천의 노출 길이를 4 cm 늘려 다시 맞췄다. 천의 위쪽은 등갑옷 안에 들어가고 아래쪽은 Pants1과 Pants3 및 새 허벅지 판금 바깥을 따른다. 내피는 기존 `T_knight_03_Mail_D/N/ORM`과 `MI_knight_03_Mail` 경로에서 어두운 회색 사슬 표면으로 교체했다. 변위나 내피 메시 확장은 사용하지 않는다.

실제 DevMap의 BP_Player Body/Face를 표시한 채 LeaderPose로 착용하고 정지, 걷기, 맨손·한손·양손 달리기/공격, 방어, 깊은 구르기를 확인했다. 1번 바지 조합도 정면·후면과 걷기·달리기를 촬영했다. 총 82개 자세 표본의 허벅지 내피/천 검사와 Static/Skeletal 일치, 원본 bind, 웨이트, 탄젠트, 4단계 LOD, 내보낸 Skeletal FBX 검사를 수행했다. 기록한 대표 자세의 통과이며 모든 애니메이션 프레임을 보증하지 않는다. 기존 부츠 밑창에서 일부 자세에 피부가 노출되는 별도 문제는 `quality_review.json`에 기록했다.

최신 사진과 검사 결과는 `Preview/Paladin43`에 있다. 메시 재현은 Blender 5.0.1에서 `refine_paladin_reference_fit.py`를 실행한다. 기본 입력은 보존한 `ReferenceBasis/paladin42_fit_base.blend`이며 Pants1 측정값도 `ReferenceBasis`에 포함했다. 생성물은 `Saved/AssetEditSessions/20261013_Knight03_Fit/Draft`에 출력하므로 검증 후 정식 소스에 반영한다. 사슬 표면은 `refine_chainmail_surface.py`로 재현한다. 다른 장비의 메시, 기준 2번 장비, 공유 스켈레톤, BP와 맵은 보존했다.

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


### Revision 38 — 성기사 폴리싱 (2026-10-12)

현재 편집본은 `Knight03_Construction.blend`와 `refine_paladin_polish.py`다. 투구·상의·바지·장갑의 Static/Skeletal FBX를 함께 갱신했다. 상의 전후 깊이를 줄이고 Body와 Face의 실제 등 표면을 측정했다. 별도 상의 목 보호판과 금색 고리·관련 리벳은 제거했다. 투구 뒤쪽 목 덮개는 원래 형태와 소속을 유지한다. 등판 윗단은 그 아래 곡선으로 맞추고 추가 칼라나 연결 고리를 만들지 않았다. 등판 아래쪽은 별도 뒤 허리 띠 없이 천 부착부까지 이어지는 연속 곡면으로 연장했다. 기존 뒤 허리 판금·벨트의 중복 구간은 제거하고 앞·옆 가동 판금은 유지했다. 하단 깊이는 중앙 약 12.2cm로 절제하며 몸통에서 골반으로 웨이트를 연결했다. 상의 앞뒤 윗단은 폭 약 0.68cm의 밀착형 금색 마감으로 감쌌다. 흉갑 앞쪽 윗단은 중앙 최대 2.4cm 낮추고 어깨 쪽으로 부드럽게 연결했다. 얼굴 가리개는 기존 챙 아래로 날렵한 중앙 능선이 나오도록 다듬었다. 방패·십자 문장이나 반복 빗살 대신, 등에는 최대 2.6mm 높이의 곡선 양각 능선 한 쌍과 은백색 중앙 능선을 넣었다. 판금 겹침과 하단은 현재 표면에 밀착한 폭 6.2mm의 금색 띠로 마감하고 이전의 떠 있는 가는 테두리는 제거했다. 어깨 윗부분은 실제 Body/Face 움직임에 맞춰 웨이트를 보정하고 최대 4.2mm만 국소적으로 여유를 더했다. 어깨 아래부터 등 중앙·허리까지 번갈아 들어가고 나오는 깊이 변화를 자연스러운 완만한 곡률로 정리했다. 등 중앙 Z135 깊이는 약 13.1cm이며 하단에는 일관된 골반 웨이트를 적용해 가운데가 따로 당겨지는 현상을 줄였다. 시험한 하단 세로 양각은 제거했다. 윗등 겨드랑이 부근 장식의 흐름을 잇는 폭 약 7.8mm 금색 곡선을 두 번째 가로 절단선 아래부터 아랫단까지 배치했다. 두 가로 절단선 사이의 중앙 면은 비워 두고, 금색 마감은 같은 판금의 표면과 웨이트를 따른다.

투구 깃털은 넓고 곡선적인 겹침을 유지한다. 뿌리에는 두꺼운 연결 능선과 투구 곡면에 맞춘 받침, 리벳을 추가했다. 서 있는 새는 없다. 전 부위의 반복 빗살 무늬는 제거하고 은백색 면을 주조색으로 유지하며 무릎 일부와 가장자리 금속에 금색을 배치했다.

무릎 판금은 실제 바지 내피의 corrective bone 웨이트를 보간해 굽힘을 따른다. 종아리와 충돌하던 뒤 허벅지 겹판은 제거하고 앞·옆 판금은 유지했다. 각 허벅지에는 폭 3.5cm의 유연한 고정 밴드 한 줄, 바깥쪽 판금 체결부와 버클을 추가했다. 안쪽 끝은 판금 밑으로 들어가며 무릎 뒤에는 가동 여유를 남긴다. 밴드와 체결부는 같은 쪽 다리 표면의 웨이트를 따른다.

`refine_paladin_side_closure.py`는 앞판과 등판 사이를 감싸는 은백색 옆구리 판금을 만든다. 둥근 겨드랑이 절개와 앞뒤 판금 밑으로 들어가는 연결부를 사용하고, 등판의 사각형으로 돌출되던 옆 끝은 동일 곡면으로 정리했다. 기존 앞·뒤 판금의 실제 웨이트를 보간하며 공용 스켈레톤은 변경하지 않는다.

뒤 덮개는 금색 가장자리를 두른 짧은 흰색 천 한 장이다. 천 윗단은 이어진 허리 판금의 웨이트에 고정하고 아래쪽은 실제 바지 좌면의 웨이트로 전환한다. 별도 천 시뮬레이션은 없다. 좌면 내피의 여유를 보정했고, 어깨·겨드랑이·승모근은 Body와 Face의 실제 표면/웨이트를 따르는 유연한 내피로 연결했다. Body나 Face를 숨기지 않는다.

금속은 `create_paladin_worn_metal.py`로 생성한 전용 2K D/N/ORM과 `apply_paladin_worn_metal.py`의 네 금속 인스턴스 설정을 사용한다. 은백색/금색을 유지하면서 불균일한 광택, 잔흠집, 얕은 마찰 자국과 절제된 얼룩을 넣었다. 초안의 강한 얼룩 대비는 실제 화면 검사 후 줄였다. 최종 거칠기와 파라미터는 `paladin_worn_metal.json`, `paladin_worn_material_parameters.json`에 기록한다. 장갑은 전완의 가는 금색 선 장식 16개를 제거하고 넓은 금색 띠는 유지했다. 전완 깃털 판금은 기존 사용감 있는 금색 재질로 바꾸고 얇은 은색 가장자리 하이라이트를 남겼다. 신발은 형상을 유지하고 공유 장식·금속 재질을 갱신했다.

재현은 revision 37 construction(커밋 `9f682c7e30e173c807dbb6028162091f7d5af62c`의 LFS 실파일)을 별도 경로에 복구해 Blender에 `--python refine_paladin_polish.py -- <revision37.blend>`로 전달한다. 이미 38이 적용된 편집본에 중복 적용하지 않는다. `create_white_knight_ornaments.py`로 장식 아틀라스를 생성하고 기존 기본 재질 설정 후 `create_paladin_worn_metal.py`, Unreal의 `apply_paladin_worn_metal.py`로 최종 금속을 적용한다. 개별 메시 임포트·LOD·검증·Skeletal FBX 내보내기는 위 절차를 따른다.

최신 실제 사진은 `Preview/index.json`의 `latest_actual_images`, 검증은 `paladin_polish_validation.json`을 따른다. 같은 DevMap 조명과 카메라에서 2번 갑옷과 비교했다. 두손 자세 사진에는 무기를 임시 장착하지 않았다. 검사한 걷기·달리기·공격·방어·구르기 표본 외 모든 애니메이션 프레임의 무관통을 보장하지 않는다. 이전 단계를 촬영한 사진은 최종 목록과 구분한다.

에셋 경로는 기존 `/Game/_Assets/Armour/Meshes/{SM,SKM}_{helmet,knight,pants,glove,boot}_03`이다. 기존 BP 참조·공유 스켈레톤·드롭 충돌은 보존하며 투구는 Face 표시/Hair 숨김 기준이다. 커밋과 push는 사용자가 직접 진행한다.

## Revision 39 — 금색 손등과 햄스트링 보호판과 구두코 포인트

손등의 겹침 판금 8개만 사용감 있는 금색 재질로 변경했다. 손가락 보호구·손목·기존 전완 장식은 유지한다. 허벅지 끈 중앙에는 양쪽 각각 약 15.6×22cm의 은백색 보호판을 얹었다. 거의 사각형인 윤곽과 작은 모서리 라운딩, 2.4mm 두께, 약 7.8–11mm 금색 테두리와 끈 높이의 리벳 2개를 적용했다. 윗등과 같은 단조 양각 단면을 세로로 세 줄 배치했다. 은색 능선은 약 3.4mm 높이로 실제 판금에 밀착되며, 전면 허벅지 판금으로 이어 붙이지 않으며 끈의 양옆과 무릎 뒤 굽힘 공간을 남긴다.

재현: 완성된 revision38 construction에 Blender의 `refine_paladin_hand_hamstring.py`를 실행한다. 선택적으로 `-- <revision38.blend>`를 전달할 수 있다. 중복 적용은 차단한다. `-- --guard-update` 옵션은 기존 revision39 뒤 보호판만 교체하면서 손등·신발 등 나머지 변경을 보존한다. 기존 메시 478개의 형상·웨이트·재질이 동일함을 검사했으며 손등 8개만 재질 변경 대상으로 제외했다. 새 보호판은 해당 다리 내피의 표면과 웨이트를 따르고 기존 바지 스켈레톤과 bind pose를 보존한다.

갱신 에셋: `/Game/_Assets/Armour/Meshes/{SM,SKM}_glove_03`, `{SM,SKM}_pants_03`, `{SM,SKM}_boot_03`. 동일 형상의 Static/Skeletal, 4개 LOD, 노멀·탄젠트, 정규화 웨이트, FBX 교환 파일을 확인했다. 실제 착용은 기존 Body의 LeaderPose를 사용하며 Body/Face 표시, Hair 숨김 조건이다. 걷기·달리기·공격·방어·구르기 대표 자세, 주먹과 깊은 무릎 굽힘을 확인했다. 새 보호판과 내피는 검사한 13개 표본에서 교차하지 않았다. 전체 애니메이션 프레임을 보장하는 검사는 아니다.

양쪽 신발은 구두코와 바로 뒤 한 마디만 금색으로 바꾸었다. 나머지 발등·정강이·밑창은 유지하며, 신발 형상과 스킨은 변경하지 않았다. 이 색상 변경은 `refine_paladin_boot_accents.py`를 revision39 제작 뒤에 실행해 재현한다.

실제 사진은 `Preview/Paladin39`, 상세 검증은 `paladin_hand_hamstring_validation.json`에 저장한다. 기존 BP와 공용 스켈레톤을 변경하지 않았고, 자신의 PIE·카메라를 복구했다. 커밋·push는 수행하지 않았다.

## Revision 40 — 엉덩이 굴곡 아래의 밀착형 햄스트링 판금

Revision39의 뒤 보호판을 교체했다. 기존 손등·구두코 금색, 손가락 은색, 허벅지 끈과 엉덩이 천은 유지한다. 보호판은 엉덩이 굴곡이 시작되기 전에 끝나며, 약 15×17cm의 사각 윤곽을 허벅지 뒤 곡면에 맞췄다. 모서리 라운딩과 세로 양각은 제거하고, 2.4mm 벽 두께와 약 6mm 금색 테두리, 끈 위치의 리벳을 유지한다. 윗부분이 엉덩이 곡면을 따라 급격하게 꺾이던 면을 제거해 검은 가로 띠 음영을 없앴다. 내보내기에서 새 판금의 격자를 보존해 금색 경계가 들쭉날쭉해지는 것도 수정했다.

재현: Blender에서 `refine_paladin_hamstring_fit.py` 실행. 기존 revision39 또는40의 뒤 보호판만 교체하며, 다른486개 메시의 형상·재질·웨이트 동일성을 검사한다. 대상은 `/Game/_Assets/Armour/Meshes/SM_pants_03`과 `SKM_pants_03`이며 동일 형상의 Static/Skeletal, 4단계 LOD, 원본 bind와 웨이트·탄젠트 및 FBX를 확인했다. 기존 LeaderPose 연결을 사용한다. BP와 공유 스켈레톤은 변경하지 않는다.

실제 Unreal 뒤·측면·전신·Static와 걷기/달리기/공격/방어/구르기 대표 자세를 확인했다. 정지와 구르기 중간값 등을 포함한14개 표본에서 새 판금과 내피·엉덩이 천의 삼각형 교차는 없었다. 모든 애니메이션 프레임을 보장하지 않는다. 실제 사진 `Preview/Paladin40`, 상세 검사 `paladin_hamstring_fit_validation.json`. 자신의 PIE와 카메라를 복구하고 다른 미저장 작업을 유지했다. 커밋·push하지 않았다.

## Revision 41 — 삼두근 보호대 방식의 햄스트링 마디와 갈색 끈

엉덩이 굴곡 아래에서 끝나는 revision40의 높이와 허벅지 곡면을 유지하며, 좌우 뒤 판금을 각각 3장의 가로 겹침 판금으로 교체했다. 약 5.5mm씩 겹치며 2.2mm 벽 두께와 금색 마감을 적용했다. 단순한 가로선 텍스처가 아닌 실제 분리된 판금이다. 허벅지 연결 끈과 전면 부착 탭만 전용 `MI_knight_03_TanLeather`의 밝은 갈색으로 바꾸고, 금색 버클과 혀를 허벅지 바깥쪽 두 보호대 사이로 옮겼다. 다른 부위의 가죽 재질은 유지한다.

편집 소스 `Knight03_Construction.blend`, 생성 스크립트 `refine_paladin_hamstring_lames.py`, 재질 스크립트 `setup_paladin_tan_straps.py`. 메시 대상은 기존 `/Game/_Assets/Armour/Meshes/SM_pants_03` 및 `SKM_pants_03`이고 기존 Body LeaderPose/공유 스켈레톤을 유지한다. 현재 모델에서 해당 뒤 판금·끈·버클 외 478개 메시의 형상·재질·웨이트 동일성을 확인했다. 새 재질은 추가 슬롯을 사용하며 기존 슬롯은 유지했다. 기존 revision40 검증 범위에 더해 새 형상을 재검사했다. 실제 사진과 이번 검증 결과는 `Preview/Paladin41` 및 `paladin_hamstring_lames_validation.json`을 참고한다. 커밋·push는 수행하지 않았다.

## Revision 42 — 사진 기준 갈색과 얇은 금색 양각 마감

연결 끈은 사용자가 제공한 사진 배경의 대표 sRGB `#6D473C`를 기준으로 주황 기를 줄인 갈색으로 수정했다. 가죽 베이스 맵의 중앙값 `[76,76,76]`을 선형 색 공간에서 보정해 전용 재질 `Tint=[2.115985,0.8718473,0.62522551,1]`로 적용했다. 조명에 따라 화면의 색은 달라지며 기존 가죽 표면·거칠기와 다른 부위 재질은 유지한다.

햄스트링 3단 판금의 넓은 금색 면을 제거하고, 양옆 약3.4mm/가로 약2.8mm 폭의 금색 테두리를 실제 입체 형상으로 만들었다. 가운데는 판금에서0.8mm 솟고 양끝은 판금에 밀착되도록 완만하게 마감했다. 원래 판금의 곡률·높이·마디·웨이트는 유지한다. `refine_paladin_hamstring_gilt_rims.py`와 갱신된 `setup_paladin_tan_straps.py`로 재현한다. 편집 Blender, Static/Skeletal 메시와 FBX를 함께 저장했다. 실제 최종 사진은 `Preview/Paladin42`, 검증은 `paladin_hamstring_gilt_rims_validation.json`에 기록했다. 커밋·push하지 않았다.
