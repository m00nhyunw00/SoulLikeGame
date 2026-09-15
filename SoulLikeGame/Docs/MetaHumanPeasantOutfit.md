# Nasim 평민복

## 프로젝트 경로

| 내용 | 콘텐츠 브라우저 경로 |
|---|---|
| 어셈블할 MetaHuman Character | `/Game/MetaHumans/Nasim` |
| High 어셈블 결과 BP | `/Game/MetaHumans/Nasim_High/BP_Nasim_High` |
| 게임에서 사용하는 캐릭터 | `/Game/_Game/Blueprints/BP_Player` |
| Nasim 전용 LOD 설정 | `/Game/_Game/Characters/Nasim/LOD` |
| 의상 원본에 대응하는 재질 | `/Game/MetaHumans/Clothing/MedievalPeasant/Materials` |
| 의상 텍스처 | `/Game/MetaHumans/Clothing/MedievalPeasant/Textures` |
| Nasim에 맞춘 의상 메시 | `/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Meshes` |
| Nasim 옷장 항목 | `/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Wardrobe` |
| 과거 몸 제거 마스크 — 현재 미사용 | `/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Masks` |

디스크에서는 `/Game/`이 프로젝트의 `Content/` 폴더에 해당합니다.
공급받은 원본 FBX/PNG와 Nasim용 FBX는
`SourceAssets/Characters/MedievalPeasant/`에 보관합니다.

## 다시 Assemble하기

Nasim의 Skeletal Mesh 의상 슬롯에 `WI_Nasim_Peasant_Torso`,
`WI_Nasim_Peasant_Legs`, `WI_Nasim_Peasant_Feet`가 선택되어 있어야 합니다.
어셈블은 **UE Optimized / High**, 애니메이션 시스템은 **AnimBP**,
출력 이름은 **Nasim_High**를 사용합니다.

프로젝트의 `MetaHumanWardrobeEditor` 에디터 플러그인은 어셈블 시
`SK_Nasim_Peasant_Torso`, `SK_Nasim_Peasant_Legs`, `SK_Nasim_Peasant_Feet`
메시를 인식해 컴포넌트 이름을 각각 `Torso`, `Legs`, `Feet`로 맞춥니다.
LODSync 항목도 해당 이름으로 연결합니다. 다른 이름의 의상은 변경하지 않습니다.
이 플러그인은 게임 실행 코드에 포함되지 않습니다.

상의에는 원본 Tunic과 Shoulders가 함께 들어 있습니다. 의상마다 LOD가
4개 있고, 의상 텍스처의 최대 크기는 2048입니다. 현재는 옷 안쪽의 몸을
제거하지 않습니다. 소매와 옷자락 안에서 피부가 자연스럽게 이어지도록 유지합니다.

이 의상은 현재 Nasim 체형에 맞춘 Skeletal Mesh 의상입니다.
MetaHuman의 체형을 크게 바꾸면 의상 메시를 다시 맞춰야 합니다.
이 작업으로 예전 Bridge BP의 `HairLODSetup` 함수가 추가되지는 않습니다.

### 2026-09-15 피부 및 LOD 수정

- Nasim의 `skin_settings.skin.show_top_underwear`를 꺼서 얼굴 메시의 목 아래와
  몸에 구워져 있던 회색 런닝을 제거했습니다. 표준 하체 속옷은 유지합니다.
- 세 옷장 항목의 `BodyHiddenFaceMapTexture.texture`를 비우고 다시 어셈블하여
  잘려 있던 몸을 복원했습니다. `register_outfit.py`도 마스크를 다시 적용하지 않습니다.
- 피부 복원 후 달리기에서 드러난 무릎 관통은 바지 무릎 주변을 최대 1.2cm 넓혀
  보정했습니다. 허리와 발목은 유지하고 기존 스킨 웨이트가 보존되는지 확인했습니다.
- 재어셈블로 교체된 몸·얼굴·헤어·헤어 바인딩을 BP_Player에 다시 연결했습니다.
  외부 BP가 `/Engine/Transient`의 이전 몸/얼굴을 참조하거나 헤어 참조가 비는 문제를 방지합니다.
- BP_Player와 BP_Nasim_High의 LODSync를 High 어셈블에 맞는 4단계로 통일했습니다.
  몸·얼굴·의상은 `0,1,2,3`, 헤어·눈썹·속눈썹·콧수염·수염은 `1,3,5,7`로 매핑합니다.
  High 어셈블에서 보존되는 헤어 단계에 맞춘 값입니다.
- 몸과 의상의 LOD별 뼈 제거 규칙을 맞추고 의상 LOD를 재생성했습니다.
  BP_Player의 몸 컴포넌트 이름은 `CharacterMesh0`를 사용합니다.
- Nasim 전용 화면 크기 기준은 `1.0 / 0.04 / 0.018 / 0.008`입니다.
  숫자가 작은 먼 거리에서 다음 단계로 전환합니다. 고정 LOD가 아닌 자동 전환이며,
  검증한 400cm 카메라 거리에서는 몸·얼굴·의상이 LOD 0을 사용합니다.
- 이 컴퓨터의 에디터 Scalability를 High로, 렌더 해상도를 100%로 설정했습니다.
  기존 Low 설정의 Skeletal Mesh LOD Bias 2는 0으로 바뀌었습니다.
  `Config/DefaultEditor.ini`에는 프로젝트 뷰포트의 수동 100% 기준을 저장했습니다.
  에디터 Scalability 자체는 컴퓨터별 설정입니다.

LOD 0은 **현재 Optimized High 에셋 안에서 가장 상세한 단계**입니다.
Cinematic 어셈블의 원본 전체 품질로 변경한 것은 아닙니다.

### 수정된 상태로 다시 어셈블하는 순서

에디터 Python에서 `Tools/MetaHuman`을 `sys.path`에 추가한 뒤
`run_editor_task.schedule("스크립트명.py")`으로 아래 작업을 하나씩 실행합니다.
각 단계가 완료된 다음 단계를 실행합니다. Rider의 TaskGraph 콜백 안에서
무거운 MetaHuman 작업을 직접 실행하지 않고 Slate 틱에서 실행하기 위한 스케줄러입니다.

1. `repair_skin_prepare.py`: 상체 피부와 옷장 마스크 설정. 텍스처 요청이 발생하면 완료까지 기다립니다.
2. `repair_skin_assemble.py`: UE Optimized / High 재어셈블.
3. `repair_character_lods.py`: 전용 LOD 설정과 BP_Player의 교체된 에셋 참조 복구.
4. `repair_pants_clearance.py`: 바지 무릎 간격 보정. 이미 적용된 메시에는 중복 적용하지 않습니다.

작업 상태는 `Saved/MetaHumanOutfitWork/*_status.json`, 결과는
`Saved/MetaHumanRepair/`에 저장합니다. 어셈블 버튼만 사용한 경우에도 3단계는 필요합니다.
일반 어셈블이 BP_Player의 외부 참조와 프로젝트 전용 LOD 설정까지 관리하지 않기 때문입니다.

## 검증

UE Optimized / High 어셈블, BP 컴파일, 세 의상의 4개 LOD 및 LODSync 연결,
BP 미리보기의 착용 상태를 확인했습니다. 게임 시뮬레이션에서는 달리기
애니메이션의 0.1초와 0.4초 포즈를 비교해 실제 움직임을 확인했고,
Torso / Legs / Feet의 기준 뼈와 Body의 대응 뼈 위치 오차는 모두 0cm였습니다.
이 검증이 모든 애니메이션에서의 관통 방지를 보장하지는 않습니다.

프로젝트의 의상 호환성 검증은 활성화된 상태로 어셈블을 통과했습니다.
2026-09-15 수정에서는 게임용 `BP_Player`까지 연결 및 플레이 검증 대상으로 포함했습니다.

이번 수정 후 실제 PIE에서 확인한 결과:

| 조건 | 확인 결과 |
|---|---|
| 옷을 일시적으로 숨김 | 몸통·팔·다리·발 피부 복원, 상체 런닝 제거, 하체 속옷 유지 |
| 자동 LOD, 카메라 암 400cm | 몸·얼굴·세 의상 모두 LOD 0 |
| 자동 LOD, 얼굴 근접 85cm | LOD 0 유지, 머리카락 표시 확인 |
| 달리기 0.1초/0.4초, LOD 0 및 2 | 자세와 의상 변형을 화면에서 비교, 확인한 무릎 관통 제거 |
| LOD 0·1·2·3 | 몸/얼굴/의상 단계 일치, 의상의 기준 뼈 오차 0cm |
| 에셋 참조 | 몸·얼굴의 `/Game/` 경로, 다섯 헤어 및 바인딩 유효 |

검증 기록은 `Saved/MetaHumanRepair/player_validation.json`, 무릎 보정 기록은
`Saved/MetaHumanRepair/pants_clearance.json`에 있습니다. 뼈 위치 일치 검사는
스키닝된 표면 전체의 관통 검사와는 다릅니다. 모든 전투 애니메이션을 검사한 것은 아닙니다.
검증용 카메라·입력 잠금·옷 숨김·강제 LOD는 PIE 안에서만 적용했고, 검증 후 PIE를 종료했습니다.

## 제작 및 복구 자료

`Tools/MetaHuman/`에 원본 검사, 체형 조정, 스키닝, 마스크 생성,
언리얼 가져오기, 옷장 등록, High 어셈블 스크립트가 있습니다.
Blender 작업용 프로그램과 중간 결과물은 `Saved/Tools/Blender`와
`Saved/MetaHumanOutfitWork`에 있습니다.

작업 전 저장된 Nasim, BP_Nasim_High, BP_Player 백업은
이전 제작 컴퓨터의 `Saved/Backups/MetaHumanOutfit_20260914_163516/Content/`에 기록되어 있습니다.
이번 컴퓨터에서 피부/LOD 수정 전 백업한 118개 에셋은
`Saved/Backups/MetaHumanRepair_20260915/Content/`에 있습니다.

원본 제작자는 **Red_Ilya**, 라이선스는 **CC BY 4.0**입니다.
배포 시 필요한 출처와 수정 내역은
`SourceAssets/Characters/MedievalPeasant/ATTRIBUTION.md`를 참고하세요.
