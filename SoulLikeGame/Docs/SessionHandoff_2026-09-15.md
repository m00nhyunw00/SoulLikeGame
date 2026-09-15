# SoulLikeGame 작업 인수인계 — 2026-09-15

이 문서는 기존 대화의 작업 기록이다. 새로운 사용자 지시와 실제 파일/에디터 상태를 우선하며,
완료된 수정을 다시 실행하거나 분석 단계의 제안을 이미 구현한 것으로 취급하지 않는다.

## 다음 대화의 목적과 사용자 요청

- 사용자는 Rider의 Codex에 Notion MCP를 연결하여 개발 일일 보고서를 작성하려고 한다.
- 우선 새 대화에서 Notion의 실제 읽기 접근 여부를 확인한다. 아직 보고서 저장 대상 링크는 받지 않았다.
- 사용자는 MetaHuman 결과물에는 만족했지만 프레임 끊김과 PlayerStart 스폰 문제를 제기했다.
  이 두 후속 문제는 **직접 수정하지 말고 분석만 하라**고 명시했다. 추가 지시 없이 최적화/스폰 수정을 진행하지 않는다.
- 한국어로 원인, 실제 수정, 검증, 남은 일을 구분하여 쉽게 설명한다.

## 환경과 주요 위치

- 프로젝트: `C:/GitHub/SoulLikeGame/SoulLikeGame`, Unreal Engine 5.8, Rider 2026.2.
- 플레이어: `/Game/_Game/Blueprints/BP_Player`.
- MetaHuman 원본: `/Game/MetaHumans/Nasim`.
- 어셈블 결과: `/Game/MetaHumans/Nasim_High/BP_Nasim_High`.
- 몸/얼굴: `Nasim_High/Body/SKM_Nasim_BodyMesh`, `Nasim_High/Face/SKM_Nasim_FaceMesh`.
- 의상: `/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/` 아래 Meshes, Wardrobe.
- 테스트 맵: `/Game/_Game/Maps/DevMap`.
- 관련 C++: `Source/SoulLikeGame/Character/SLCharacter.cpp`.
- 상세 구현 문서: [MetaHumanPeasantOutfit.md](MetaHumanPeasantOutfit.md).

## 완료한 피부/의상 수정

사용자는 옷 안쪽이 빈 형태로 보이는 문제, 머리 메시 목 아래와 몸의 회색 런닝을 제거해 달라고 요청했다.
생식기/엉덩이 부위의 별도 구현은 필요 없다고 했다.

1. Nasim의 `skin_settings.skin.show_top_underwear=False`로 설정했다.
2. Torso/Legs/Feet의 옷장 항목에서 `BodyHiddenFaceMapTexture.texture`를 비웠다.
   기존 마스크로 잘려 나갔던 몸을 복원하기 위해 UE Optimized / High, AnimBP로 재어셈블했다.
3. 상체 런닝을 제거하고 몸통/팔/다리/발 피부를 복원했다. 표준 하체 속옷은 유지했다.
4. 재어셈블 후 BP_Player가 이전 `/Engine/Transient` 몸/얼굴을 계속 참조하고 헤어 참조가 비는 문제가 나타났다.
   몸·얼굴·다섯 헤어·바인딩을 실제 `/Game/` 에셋으로 다시 연결했다.
5. 피부 복원 후 발견한 달리기 중 무릎 관통을 보정했다. 바지의 무릎 주변을 최대 1.2cm 넓혔다.
   기준 무릎 높이 z=47.876cm, 위아래 18cm 범위의 부드러운 감쇠이며 허리/발목은 유지했다.
   기존 스킨 웨이트가 보존되는지 비교했다. 실제 저장된 지오메트리의 해시로 중복 보정을 방지한다.

## 완료한 LOD/헤어 수정

- 초기 조사에서 BP_Player의 `Mesh`라는 LODSync 이름과 실제 네이티브 컴포넌트명
  `CharacterMesh0`가 맞지 않았고, 몸 LOD 2에서 제거된 보정 뼈를 의상이 사용해 변형되는 문제가 있었다.
  바인드 포즈의 342개 뼈 위치는 일치했고 Leader Pose 연결 자체는 맞았다.
- 현재 BP_Player와 BP_Nasim_High는 Optimized High 결과에 맞춘 4단계 LODSync를 사용한다.
- 몸·얼굴·Torso·Legs·Feet 매핑: `0,1,2,3`.
- Hair·Eyebrows·Eyelashes·Mustache·Beard 매핑: `1,3,5,7`.
  이 어셈블에 보존되는 헤어 단계에 맞춘 값이다. Hair LOD 1은 Strands, LOD 3은 Cards이다.
- `Forced LOD=-1`로 자동 전환한다. 몸·의상의 LOD별 뼈 제거 규칙을 일치시키고 의상 LOD를 재생성했다.
- 전용 LOD 설정은 `/Game/_Game/Characters/Nasim/LOD`의 Body/Face/Clothing 세 에셋이다.
- 화면 크기 기준: `1.0 / 0.04 / 0.018 / 0.008`. 기본 카메라 거리 400cm에서도 LOD 0이 유지되도록 조정했다.
- 몸 컴포넌트 애니메이션 틱은 `ALWAYS_TICK_POSE_AND_REFRESH_BONES`이다.
- 에디터 Scalability를 기존 Low에서 High로 올렸고, Skeletal Mesh LOD Bias는 2에서 0이 됐다.
- 렌더 해상도를 50%에서 100%로 변경했다. `Config/DefaultEditor.ini`에
  `EditorPerformanceProjectSettings`, `RealtimeScreenPercentageMode=Manual`, `ManualScreenPercentage=100`을 저장했다.
  Scalability 자체는 컴퓨터별 에디터 설정이다.
- 이 작업은 기존 Optimized High 에셋의 품질을 조정한 것이며 Cinematic 어셈블로 바꾼 것은 아니다.

## 검증과 저장

- PIE에서 옷을 잠시 숨겨 전체 피부, 런닝 제거, 하체 속옷 유지를 화면으로 확인했다.
- 카메라 암 400cm 및 근접 85cm에서 몸·얼굴·세 의상 모두 LOD 0이었으며 근접 머리카락이 보였다.
- `Run_Combat_Forward_MH`의 0.1초/0.4초 자세를 LOD 0과 2에서 화면 비교했다.
  확인한 무릎 관통은 보정 후 사라졌다.
- LOD 0/1/2/3에서 몸·얼굴·옷의 단계가 일치했고 Torso/Legs/Feet 기준 뼈 오차는 0cm였다.
  이는 모든 표면/전투 애니메이션의 관통이 없다는 보장은 아니다.
- BP 컴파일과 관련 에셋 저장을 완료했고 당시 관련 dirty package 수는 0이었다.
- 검증용 입력 잠금, 카메라 변경, 옷 숨김, 강제 LOD는 PIE에서만 적용했다. 검증 후 PIE를 종료했다.
- 이 피부/LOD 수정 작업에서 SLCharacter.cpp의 동작은 변경하지 않았다.

결과 자료:

- `Saved/MetaHumanRepair/player_validation.json`
- `Saved/MetaHumanRepair/pants_clearance.json`
- `Saved/MetaHumanRepair/lod_repair.json`
- `Saved/MetaHumanRepair/changed_assets.json`
- 수정 전 118개 에셋 백업: `Saved/Backups/MetaHumanRepair_20260915/Content/`
- 피부 확인 이미지: `Saved/Screenshots/WindowsEditor/RiderMCP/20260915-095419_viewport.jpg`
- 근접 헤어 확인 이미지: `Saved/Screenshots/WindowsEditor/RiderMCP/20260915-100306_viewport.jpg`

## 재어셈블 시 주의점

`Tools/MetaHuman/run_editor_task.py`로 Slate post-tick에 작업을 예약한다.
무거운 MetaHuman 작업을 Rider TaskGraph 콜백 안에서 직접 실행하면 재진입 assertion으로 에디터가
종료될 수 있다. 이번 작업 초기에 실제로 한 번 발생했고 에디터를 재실행한 뒤 스케줄러 방식으로 완료했다.

필요할 때에만 아래 순서로 실행한다. 완료된 상태를 읽기 위해 재실행하지 않는다.

1. `repair_skin_prepare.py`
2. `repair_skin_assemble.py`
3. `repair_character_lods.py`
4. `repair_pants_clearance.py`

생성된 재질/텍스처/헤어 등의 의존 에셋도 저장해야 한다.
`assemble_high.py`와 `repair_skin_assemble.py`에는 결과 폴더 저장을 추가했다.
일반 Assemble만 수행하면 BP_Player의 외부 참조와 전용 LOD를 다시 적용해야 한다.
`register_outfit.py`는 과거 몸 제거 마스크를 다시 적용하지 않도록 수정했다.
검증 도구는 `validate_player_appearance.py`, 별도 저장 도구는 `save_repaired_character.py`이다.

## 후속 성능 분석 — 최적화 미실시

사용자는 High 설정의 단순 테스트 맵에서도 끊긴다고 보고했다.

확인된 상황:

- GPU: RTX 4060 Laptop 8GB, 시스템 RAM 약 32GB.
- 100% 해상도는 이전 50%에 비해 같은 뷰포트에서 픽셀 수가 약 4배다.
- 기본 거리의 LOD 0 유지, Strands 헤어, 복원된 몸 지오메트리도 이전 대비 비용을 늘린다.
- Lumen, 하드웨어 레이 트레이싱, Virtual Shadow Maps, TSR이 활성화되어 있었다.
- 플레이 중 GPU 전체 메모리 사용량은 약 7.2GB였다. 동일 에디터 세션에 MetaHuman 메모리 부족 로그가 있었다.
  단, 메모리 부족이 사용자가 말한 끊김의 직접 원인이라고 확정하지 않았다.
- `bThrottleCPUWhenNotForeground=True`. 비활성 창에서 약 333ms/frame, 즉 3FPS 제한을 실제 확인했다.
  이 값을 정상 플레이 성능으로 취급하면 안 된다.

언리얼 창을 활성화한 정지 화면의 600프레임 캡처에서 처음 10/마지막 5를 제외한 585프레임:

| 지표 | 결과 |
|---|---:|
| 평균 프레임 시간 | 16.710ms, 약 60FPS |
| 중앙값 | 16.668ms |
| 95번째 백분위 | 16.861ms |
| 최대 프레임 시간 | 23.381ms |
| 33.333ms 초과 프레임 | 0 |
| Game Thread 평균 | 11.370ms |
| Render Thread 평균 | 12.224ms |
| GPU 평균 | 10.313ms |

스레드/GPU 시간은 서로 겹쳐 실행되므로 합산하지 않는다. 짧은 정지 화면에서의 결과이며,
실제 이동/카메라 회전 시 끊김을 해소하거나 재현했다고 주장하지 않는다.

- 활성 창 캡처: `Saved/Profiling/CSV/Profile(20260915_192028).csv`
- 비활성 창 캡처: `Saved/Profiling/CSV/Profile(20260915_191747).csv`
- CSV는 끝부분에 최종 헤더가 있다. 메타데이터 행을 제외하고 짧은 데이터 행의 누락 열을 처리해야 한다.
- 측정 시 `r.GPUCsvStatsEnabled`만 일시적으로 1로 켰다가 원래 0으로 복구했다. PIE도 종료했다.
- 사용자에게 플레이 창을 직접 조작할 때도 끊기는지 질문했지만 이 대화에서 명확한 답은 받지 않았다.

제안만 한 조치: 깨끗한 에디터 세션에서 이동/회전 측정 → 해상도 75%와 TSR 비교 →
얼굴과 몸/옷/헤어의 LOD 전환 분리 검토 → 기본 거리의 Hair Cards 품질/성능 비교.
**아직 이 최적화 제안은 적용하지 않았다.**

## 후속 스폰 분석 — 에이전트 수정 미실시

진단 당시 `Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini`에
`LastExecutedPlayModeLocation=PlayLocation_CurrentCameraLocation`이 저장되어 있었다.

- 정상 PlayerStart: 대략 (0, 0, 302.01).
- PIE 실행 시 임시 PlayerStartPIE: 대략 (-140.91, 747.07, 137.16).
- 플레이어 X/Y는 임시 시작점과 일치했다. 엔진은 PlayerStartPIE를 일반 PlayerStart보다 우선한다.
- Rider의 `ue_play` 도구는 실행 옵션을 PIE 설정에 SaveConfig한다.
  지난 검증에서 에이전트가 `spawnAtPlayerStart`를 명시하지 않았고, 종료 시 시작 위치 설정을 점검하지 못했다.
- 재발 방지를 위해 앞으로 PlayerStart 실행이 목적이면 `spawnAtPlayerStart=true`를 명시해야 한다.
  단, 이번 후속 요청에서는 사용자가 분석만 원했으므로 설정을 고치지 않았다.
- 사용자에게 상단 초록 Play 버튼 오른쪽 `⋮` → `SPAWN PLAYER AT…` → `Default Player Start`를 안내했다.
  메뉴를 열어 보여 주었지만 선택은 에이전트가 변경하지 않았다. 이후 사용자가 직접 바꿨는지는 다시 확인해야 한다.

관련 코드 근거:

- `Plugins/Developer/RiderLink/Source/RiderGameControl/Private/RiderGameControl.cpp`: UpdateSettings/SaveConfig.
- 엔진 `GameModeBase.cpp`: PlayerStartPIE 우선 선택.
- 엔진 `PlayLevel.cpp`: 카메라 시작 요청에서 임시 PlayerStartPIE 생성.

## Notion 연결 진행 상태

- 사용자는 일일 개발 보고서 작성을 위해 Notion 연결을 진행했다.
- 일반 Rider 터미널에는 `codex`가 PATH에 없어 CommandNotFound 오류가 났다.
- 실제 설치된 Codex CLI 0.153.4의 직접 경로를 확인하고 아래 방식으로 안내했다.

```powershell
$codexExe = 'C:\Users\MHW\AppData\Local\JetBrains\Rider2026.2\acp-agents\codex-acp\1.11.0\node_modules\@openai\codex-win32-x64\vendor\x86_64-pc-windows-msvc\bin\codex.exe'
& $codexExe mcp add notion --url https://mcp.notion.com/mcp
& $codexExe mcp login notion
& $codexExe mcp list
```

마지막 실제 확인 결과:

- 이름 `notion`, enabled `true`.
- transport `streamable_http`, URL `https://mcp.notion.com/mcp`.
- CLI auth_status는 `unknown`이었다. 이것만으로 로그인 성공/실패를 확정하지 않았다.
- 기존 대화의 사용 가능한 도구 목록에는 Notion 도구가 없어 실제 페이지 읽기는 확인하지 못했다.
- 새 대화에서 도구를 다시 확인하고 사용자 워크스페이스/페이지를 읽을 수 있는지 검사할 예정이다.
- Notion 플러그인도 검색하여 설치를 제안했지만 설치/연결 완료는 확인하지 않았다.
- Notion 페이지 생성/수정, 일일 보고서 게시, 정기 자동화는 아직 수행하지 않았다.
- 토큰이나 비밀번호를 대화/보고서에 기록하지 않는다. 인증은 사용자가 브라우저에서 완료한다.

## 다음 대화 시작 문구

> Docs/SessionHandoff_2026-09-15.md와 Docs/MetaHumanPeasantOutfit.md를 읽고 이전 작업을 이어가줘.
> 완료한 MetaHuman 수정을 다시 실행하지 말고, 성능과 스폰 문제는 추가 지시 전까지 분석 상태로 유지해.
> 우선 Notion MCP의 실제 읽기 접근 가능 여부만 확인해줘.

이 문서는 대화 전문의 복사본이 아니라 구현/검증/제약을 중심으로 한 인수인계 기록이다.
`Saved/` 자료와 컴퓨터별 경로는 다른 PC에 없을 수 있으므로 실제 존재 여부를 확인한다.
