# Nasim 평민복

## 프로젝트 경로

| 내용 | 콘텐츠 브라우저 경로 |
|---|---|
| 어셈블할 MetaHuman Character | `/Game/MetaHumans/Nasim` |
| High 어셈블 결과 BP | `/Game/MetaHumans/Nasim_High/BP_Nasim_High` |
| 의상 원본에 대응하는 재질 | `/Game/MetaHumans/Clothing/MedievalPeasant/Materials` |
| 의상 텍스처 | `/Game/MetaHumans/Clothing/MedievalPeasant/Textures` |
| Nasim에 맞춘 의상 메시 | `/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Meshes` |
| Nasim 옷장 항목 | `/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Wardrobe` |
| 옷에 가려지는 몸의 제거 마스크 | `/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Masks` |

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
4개 있고, 의상 텍스처의 최대 크기는 2048입니다. 마스크는 해당 옷을
입었을 때 가려지는 피부를 어셈블 과정에서 정리합니다.

이 의상은 현재 Nasim 체형에 맞춘 Skeletal Mesh 의상입니다.
MetaHuman의 체형을 크게 바꾸면 메시와 마스크를 다시 맞춰야 합니다.
이 작업으로 예전 Bridge BP의 `HairLODSetup` 함수가 추가되지는 않습니다.

## 검증

UE Optimized / High 어셈블, BP 컴파일, 세 의상의 4개 LOD 및 LODSync 연결,
BP 미리보기의 착용 상태를 확인했습니다. 게임 시뮬레이션에서는 달리기
애니메이션의 0.1초와 0.4초 포즈를 비교해 실제 움직임을 확인했고,
Torso / Legs / Feet의 기준 뼈와 Body의 대응 뼈 위치 오차는 모두 0cm였습니다.
이 검증이 모든 애니메이션에서의 관통 방지를 보장하지는 않습니다.

프로젝트의 의상 호환성 검증은 활성화된 상태로 어셈블을 통과했습니다.
게임용 `BP_Player`의 캐릭터 연결은 이번 의상 어셈블 작업에 포함하지 않았습니다.

## 제작 및 복구 자료

`Tools/MetaHuman/`에 원본 검사, 체형 조정, 스키닝, 마스크 생성,
언리얼 가져오기, 옷장 등록, High 어셈블 스크립트가 있습니다.
Blender 작업용 프로그램과 중간 결과물은 `Saved/Tools/Blender`와
`Saved/MetaHumanOutfitWork`에 있습니다.

작업 전 저장된 Nasim, BP_Nasim_High, BP_Player 백업은
`Saved/Backups/MetaHumanOutfit_20260914_163516/Content/`에 있습니다.

원본 제작자는 **Red_Ilya**, 라이선스는 **CC BY 4.0**입니다.
배포 시 필요한 출처와 수정 내역은
`SourceAssets/Characters/MedievalPeasant/ATTRIBUTION.md`를 참고하세요.
