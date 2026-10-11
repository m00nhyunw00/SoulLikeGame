# 청동 사자 문장 방패

`/Game/_Assets/Weapons/Mesh/Weapons/Shields/SM_Shield_4`

사용자 사진의 굽은 히터형 실루엣, 층을 이룬 사자 갈기, 이마의 마름모, 가장자리 음각과 세 개의 원형 고정 장식을 재현했다. 앞면은 전용 청동 재질, 후면은 기존 방패의 철판·가죽 재질을 사용한다. 원본 공유 재질은 수정하지 않는다.

승인된 사자 부조를 유지하면서 상단 모서리의 잎·곡선 장식, 연속된 이중 테두리와 반복 음각, 갈기 아래의 꺾인 장식과 끝부분 곡선을 보강했다. 사용자의 최종 요청에 따라 상단의 검은 문장판과 내부 문양을 제거하고 청동 바탕과 연속된 상단 테두리로 마감했다. 주변 판에는 세로 연마 흔적과 가장자리 산화 변주를 추가했다. 사자 형상·문양과 후면 파지 구조는 유지한다.

## 편집 소스와 재생성

1. NumPy/Pillow가 있는 Python으로 `bake_shield4_relief.py`를 실행한다. 큰 부조용 깊이 필드와 잔여 노멀, 음각·마모·산화 마스크를 생성한다.
2. Blender 4.5에서 `blender --background --python build_shield4.py`를 실행한다. 결과는 `SM_Shield_4.blend`와 `SM_Shield_4.fbx`다.
3. PIE가 종료된 Unreal Python에서 `../import_lion_pair.py`를 실행한다. `setup_shield4_materials.py`와 `import_shield4.py`를 순서대로 사용하며 자동 저장하지 않는다. 소스 FBX 경로는 이 영구 폴더다.

`shield4_macro_height.npy`는 재생성 가능한 중간 데이터이므로 Git에서 제외한다. `Shield_ReferenceGeometry.json`과 `Shield_ReferenceComponents.json`은 기존 Shield 1의 손잡이·팔 고정대 좌표와 UV를 재사용하는 측정 자료다.

## 장착·구조

폭 64cm, 높이 104cm, 전체 깊이 약 11.26cm. 앞면 +Y, 위쪽 +Z이며 기존 Shield 1의 피벗과 후면 파지 구조를 유지한다. 사자 큰 부조는 곡면 패널과 연결된 실제 형상, 가는 음각은 잔여 노멀 맵으로 표현한다. 후면 손잡이·팔 고정대는 원본의 좌표와 UV를 유지한다.

96,770개 삼각형과 3개 재질 슬롯(LionFace/GildedFittings/ReferenceBacking)을 사용한다. 원본 Shield 1~2보다 형상 비용이 크며, 가까이 보이는 부조를 위한 밀도를 유지했다. 원본에서 확인한 LOD 1개·볼록 충돌체 1개 정책을 적용하되 충돌체는 새 방패 크기에 맞춰 생성한다. 충돌 정점·자동 질량이 원본과 같다는 의미는 아니다.

## 참고 이미지 출처

원본은 사용자 첨부 `사진 1.jpg`이다. `Shield4_Lion_HeightSource.png`는 사진의 사자 장식을 참고해 ImageGen으로 만든 회색조 조각 가이드다. 원본 사진에 없거나 불명확한 작은 선은 읽을 수 있는 문양으로 정리했다. 사진의 조명과 색을 그대로 표면에 투영하지 않고 큰 깊이·잔여 노멀·재질 마스크를 분리했다. 테두리 곡선, 산화·연마 변주는 bake 스크립트에서 작성한다.

실제 화면과 검증 기록은 프로젝트 로컬 `Saved/AssetEditSessions/20261011_LionSwordShield/`에 보관한다. 장비 BP·캐릭터 소켓·애니메이션·레벨의 영구 변경은 포함하지 않는다.
