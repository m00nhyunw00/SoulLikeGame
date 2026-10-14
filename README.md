# SoulLikeGame

> 적의 움직임을 살피고, 공격할 때와 물러날 때를 판단하는 3인칭 소울라이크 액션 RPG 개인 프로젝트입니다.

이동·회피와 근접 전투를 바탕으로 **적 AI, 방어·패링, 부위별 장비, 포션 회복**을 구현하고 있습니다. 현재는 개발 맵에서 일반 적과 전투하며 기능을 개선하는 프로토타입 단계이며, 보스전과 사망 후 재도전은 다음 개발 범위입니다.

기준일: **2026-10-06** · [게임 기획서](https://app.notion.com/p/3db0478c5cd280d693f5c9f241c85be0)

## 프로젝트 소개

| 항목 | 내용 |
| --- | --- |
| 개발자 | 문현우 |
| 개발 형태 | 개인 학습 및 포트폴리오 프로젝트 |
| 장르 / 목표 플랫폼 | 3인칭 소울라이크 액션 RPG / Windows PC |
| 개발 시작 | 2026년 9월 |
| 엔진 / 언어 | Unreal Engine 5.8.2 / C++ / Blueprint |
| 개발 도구 | JetBrains Rider, Git·Git LFS, GitHub Desktop |
| 개발 보조 | Codex, Rider·Unreal MCP, GitHub Copilot |

인프런 **실전! 언리얼 소울라이크 개발: A to Z** 강의를 학습 기준으로 삼습니다. C++로 상태·전투·수치 계산을 구현하고, Blueprint로 캐릭터·애니메이션·이펙트·UI를 연결합니다. 입력부터 동작, 타격 판정, 피해 처리와 화면 피드백까지의 흐름을 이해하고 설명하는 것이 목표입니다.

목표 플레이 흐름은 **탐색 → 적 인식과 목표 고정 → 공격·회피·방어·패링 → 적 처치 → 회복·장비 정비 → 다음 전투**입니다. 제한된 스태미나와 포션을 언제 사용할지 판단하는 전투를 지향합니다.

## 현재 구현 상태

소스와 연결 에셋을 기준으로 정리했습니다. 기능 구현 상태와 전체 플레이 검증 완료는 구분합니다.

| 기능 | 구현 내용 | 남은 범위 |
| --- | --- | --- |
| 이동·시점 | 카메라 방향 기준 이동, 마우스 시점 조작, 방향별 이동 애니메이션 | 조작감과 애니메이션 전환 조정 |
| 질주·구르기 | Space 유지 시간으로 구분, 스태미나 소비·지연 회복, 행동 상태에 따른 입력 제한 | 회피 무적 프레임, 목표 고정 중 측면 구르기 정책 |
| 전투 스타일 | 맨주먹, 검·방패, 두손 무기와 스타일별 몽타주 데이터 | 무기별 수치·동작 밸런싱 |
| 공격·콤보 | 일반·강·질주·특수 공격, 콤보 입력 예약, 공격별 스태미나 비용과 피해 배율 | 자원 부족·입력 연타·공격 중단 상황 점검 |
| 타격 판정 | Notify 구간의 무기 충돌 검사, 같은 판정 구간의 중복 타격 방지 | 빠른 동작·복수 대상 상황 점검 |
| 피격·사망 | 플레이어와 적의 체력 감소, 방향별 피격 반응, 래그돌과 사망 후 무기 분리·물리 적용 | 게임 오버·재시작 흐름 |
| 목표 고정 | 대상 선택·좌우 전환, 시점 추적, 사망한 적 제외 | 장애물·대상 소실 상황 점검 |
| 장비 | 무기·방패·부위별 방어구 획득과 교체, 기존 장비 픽업 생성, 장착·보관 소켓 전환 | 장비 정보 UI와 데이터 관리 확장 |
| 방어력 | 방어구 장착·해제에 따른 방어력 증감, 방어력 기반 피해 감소 | 장비별 수치 조정 |
| 방어 | 방패·전투 스타일·공격 방향·스태미나 조건 판정, 성공 시 체력 피해 대신 스태미나 소비 | 가드 브레이크 확장 |
| 패링 | 입력과 Notify 판정 구간 연결, 성공 시 피해 방지·적 경직·지연 복구 | 판정 구간과 전투 난이도 조정 |
| 적 AI | Perception·Blackboard·Behavior Tree 기반 인식, 순찰·접근·공격·경직 행동 선택, 공격 중 회전 제어 | 추가 적 유형과 보스 패턴 |
| 피격 스턴 | 확률적 스턴, 스턴 중 공격 차단과 시간 경과 후 복구 | 무기별 스턴 확률 분리 |
| 포션 | 수량 소비와 체력 회복, 음용 동작에 맞춘 생성·소비·제거, 음용 중 공격·방어·패링·구르기 제한 | 포션 수량 UI, 반복 입력·피격 중단 경계 조건 점검 |
| 화면 정보 | 플레이어 체력·스태미나, 적 체력바, 목표 고정 표시 | 포션·장비 정보와 보스 체력바 |
| 캐릭터·맵 | MetaHuman Nasim과 중세 의상, 적 판금 갑옷 외형, DevMap과 Necropolis 에셋 | 외형·성능 개선과 완성된 진행 구간 구성 |

## 조작 방법

`IMC_DefaultMappingContext`와 Input Action 에셋을 2026-10-06 에디터에서 확인한 기본 설정입니다. 현재 기본 매핑에는 게임패드 입력이 등록되어 있지 않습니다.

| 행동 | 키보드·마우스 |
| --- | --- |
| 이동 | W / A / S / D |
| 시점 조작 | 마우스 이동 |
| 구르기 | Space를 짧게 누르고 놓기 |
| 질주 | 이동하면서 Space를 0.25초 이상 누르고 유지 |
| 장비 줍기·교체 | 장비 근처에서 C |
| 무기 꺼내기·넣기 | R |
| 일반 공격 | 마우스 왼쪽 버튼을 짧게 누르고 놓기 |
| 강공격 | 왼쪽 Shift + 마우스 왼쪽 버튼 |
| 특수 공격 | 마우스 왼쪽 버튼을 약 0.7초 이상 누르기 |
| 질주 공격 | 질주 상태에서 일반 공격 |
| 방어 | 왼쪽 Ctrl 유지 |
| 패링 | 마우스 우클릭 (누르는 즉시) |
| 포션 사용 | F (무기를 집어넣었거나 주먹인 비무장 상태에서만) |
| 목표 고정·해제 | 마우스 휠 버튼 클릭 |
| 고정 대상 변경 | Q: 왼쪽 / E: 오른쪽 |

방어·패링은 방패를 보유한 검·방패 전투 스타일에서 사용합니다. 목표 고정 중에는 시점이 적을 따라가며 수동 시점 조작이 제한됩니다.

## 구현 구조

한 번의 공격은 **입력 → 행동 가능 여부 확인 → 몽타주 재생 → Notify 구간의 타격 검사 → 피해·피격 반응 → 다음 행동 허용**으로 이어집니다.

| 담당 | 주요 역할 | 관련 코드 |
| --- | --- | --- |
| 플레이어 | 이동·전투 입력, 방어·패링·포션 사용 조건, 피격·사망 처리 | [SLCharacter](SoulLikeGame/Source/SoulLikeGame/Character/SLCharacter.cpp) |
| 행동 상태 | Gameplay Tag 기반 상태와 이동 입력 허용 여부 관리 | [SLStateComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLStateComponent.cpp) |
| 능력치 | 체력·스태미나·방어력, 피해·회복 계산과 변경 알림 | [SLAttributeComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLAttributeComponent.cpp) |
| 장비·전투 | 무기·방패·방어구 관리, 전투 모드와 공격 정보 | [SLCombatComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLCombatComponent.cpp) |
| 무기·타격 | 공격 데이터·피격 몽타주 조회, 충돌 검사와 중복 피해 방지 | [SLWeapon](SoulLikeGame/Source/SoulLikeGame/Equipments/SLWeapon.cpp), [SLWeaponCollisionComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLWeaponCollisionComponent.cpp) |
| 목표 고정·회전 | 대상 선택·전환, 록온 시점과 적 공격 중 회전 제어 | [SLTargetingComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLTargetingComponent.cpp), [SLRotationComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLRotationComponent.cpp) |
| 적·AI | 인식·타깃 갱신, 행동 선택, 피격·패링 경직·스턴·사망 처리 | [SLEnemy](SoulLikeGame/Source/SoulLikeGame/Character/SLEnemy.cpp), [SLEnemyAIController](SoulLikeGame/Source/SoulLikeGame/AI/SLEnemyAIController.cpp), [BTService_SelectBehavior](SoulLikeGame/Source/SoulLikeGame/AI/Service/BTService_SelectBehavior.cpp) |
| 포션 | 잔여 수량과 회복량 관리, 손에 부착할 포션 액터 생성·제거 | [SLPotionInventoryComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLPotionInventoryComponent.cpp), [SLPotion](SoulLikeGame/Source/SoulLikeGame/Items/SLPotion.cpp) |
| 애니메이션 | 이동 상태 계산, 장착·타격·콤보·패링·포션의 실행 시점 연결 | [Animation](SoulLikeGame/Source/SoulLikeGame/Animation) |
| UI | 능력치 변경 알림을 받아 체력·스태미나 바 갱신 | [SLPlayerHUDWidget](SoulLikeGame/Source/SoulLikeGame/UI/SLPlayerHUDWidget.cpp) |

무기별 동작은 [SLMontageActionData](SoulLikeGame/Source/SoulLikeGame/Data/SLMontageActionData.h)로 관리합니다. `DA_Fist`, `DA_SwordAndShield`, `DA_TwoHanded`와 적 전용 데이터 에셋을 구분해 캐릭터 코드와 애니메이션 구성을 분리합니다.

## 최근 개발 내용

| 기간 | 주요 작업 |
| --- | --- |
| 9월 1~4일 | 프로젝트 기반, 이동·시점, 스태미나·질주·구르기·상태 관리 |
| 9월 7~11일 | 장비 획득·교체, 장착·해제, 공격·콤보·타격 판정, 적 피격·사망, 목표 고정 |
| 9월 14~16일 | MetaHuman 적용과 의상·피부·LOD 개선, 프로젝트 문서 정리 |
| 9월 후반 | 전투 스타일 확장, 적 인식·행동 트리, 체력 UI, 방어구·방패와 방어 처리 |
| 10월 5일 | 패링 입력·판정 구간, 적 경직과 복구, AI의 경직 행동 연결 |
| 10월 6일 | 포션 소비·회복, 음용 중 행동 제한, 적 피격 스턴·사망 처리 보완, 판금 갑옷 외형과 피격 방향 처리 개선 |

최근에는 다음 문제를 중심으로 수정했습니다.

- **복수 적의 행동 오류:** 행동 선택 서비스가 적 참조를 공유하지 않도록 적별 인스턴스를 사용합니다.
- **사망 후 타깃·체력바 유지:** 사망한 플레이어·적을 타깃에서 제외하고, 적 사망 시 타깃 갱신과 체력바 표시를 정리합니다.
- **피격 방향 불일치:** 무기 액터 대신 피격 캐릭터의 위치·회전을 기준으로 방향을 계산하고 좌우 피격 몽타주 연결을 수정했습니다.
- **갑옷 밖으로 몸이 노출되는 현상:** 적의 몸 메시를 숨기되 포즈·본 갱신을 유지해 부위별 갑옷 애니메이션을 이어갑니다.

## 다음 개발 범위

- 무기별 스턴 확률과 공격력·방어력·스태미나 비용 등 전투 수치를 정리합니다.
- 포션 수량·장비 정보 UI, 회피 무적 프레임과 목표 고정 중 구르기 규칙을 보완합니다.
- 보스의 공격 패턴·페이즈·체력바와 사망 후 재시작을 연결합니다.
- 맵 진행 동선을 구성하고, VFX·SFX·BGM과 전투 중 외형·성능을 개선합니다.

질주 스태미나는 현재 입력의 `Triggered` 호출마다 차감되므로 프레임 속도에 따른 소비량 차이를 점검해야 합니다. 콤보 예약·포션 반복 입력·피격 중단처럼 여러 상태가 겹치는 상황도 검증 대상입니다.

첫 완성 버전은 **이동 → 장비 사용 → 일반 적 전투 → 회복 → 보스 도전 → 사망 또는 처치 → 재도전**이 이어지는 상태로 정합니다. 멀티플레이, 대규모 오픈 월드, 온라인 운영, 대규모 퀘스트는 현재 개발 범위에 포함하지 않습니다.

## 실행 방법

### 준비

- Unreal Engine **5.8.2** — `SoulLikeGame.uproject`의 `EngineAssociation`은 `5.8`
- Unreal C++ 프로젝트용 MSVC 빌드 도구와 Windows SDK, Rider 또는 지원되는 C++ 개발 환경
- Git 및 Git LFS — `.uasset`, `.umap`은 LFS로 관리
- 프로젝트에서 활성화한 `ModelContextProtocol`, `AllToolsets`, `MetaHumanCharacter` 등 엔진 플러그인

### 열기

1. 저장소를 복제한 뒤 저장소 루트에서 에셋을 내려받습니다.

   ```powershell
   git lfs install
   git lfs pull
   ```

2. [SoulLikeGame/SoulLikeGame.uproject](SoulLikeGame/SoulLikeGame.uproject)를 Rider에서 엽니다.
3. `Development Editor | Win64` 구성을 빌드합니다.
4. Unreal Editor에서 `/Game/_Game/Maps/DevMap`을 엽니다.
5. 실행 시작 위치를 `Default Player Start`로 확인한 뒤 Play를 누릅니다.

`DefaultEngine.ini`의 전역 게임 모드 경로에는 이전 폴더 경로가 남아 있습니다. 다른 맵을 사용할 때에는 World Settings의 GameMode Override에 `BP_SLGameMode`를 지정했는지 확인합니다. RiderLink는 저장소 제외 대상이므로 개발 도구 연동이 필요하면 해당 PC에 설치합니다.

문서 갱신 시 소스·설정·입력 에셋을 확인했으며, 전체 빌드·PIE 회귀 테스트와 새 PC 설치 검증은 별도로 수행해야 합니다.

## 폴더 안내

아래 경로는 저장소 루트 기준입니다.

| 경로 | 내용 |
| --- | --- |
| `SoulLikeGame/Source/SoulLikeGame` | 플레이어·적·AI·장비·포션·전투·UI C++ 코드 |
| `SoulLikeGame/Content/_Game` | 게임용 Blueprint, AI, 입력, 데이터, 개발 맵, UI |
| `SoulLikeGame/Content/_Assets` | 애니메이션·사운드·효과 등 연결 에셋 |
| `SoulLikeGame/Content/MetaHumans` | MetaHuman 캐릭터와 의상 |
| `SoulLikeGame/Config` | 시작 맵, 입력·충돌·렌더링 설정 |
| `SoulLikeGame/Tools/MetaHuman` | 의상 적용·외형 복구·검증 도구 |
| `SoulLikeGame/Plugins/MetaHumanWardrobeEditor` | 의상 조립을 보조하는 에디터 확장 |
| `SoulLikeGame/Docs` | 초기 기획안과 작업 기록 |
| `SoulLikeGame/SourceAssets` | 의상 원본·가공 자료와 출처 기록 |
| `.agents/skills` | 주석·커밋·노션 보고서 등 작업 스킬 |
| `.github/copilot-instructions.md` | Copilot 커밋 메시지 작성 지침 |

## 커밋 컨벤션

제목은 **`<유형>: <한국어 요약>`**, 본문은 **한국어 설명 다음에 같은 의미의 영어 설명**을 작성합니다. 유형은 아래 대소문자를 유지하며 주된 변경 목적에 맞게 하나를 선택합니다.

| 유형 | 사용 기준 | 제목 예시 |
| --- | --- | --- |
| `Add` | 새로운 기능·에셋 추가 | `Add: 포션 회복 기능 추가` |
| `Update` | 기존 기능·설정·에셋의 동작 또는 내용 변경 | `Update: 적 공격 패턴 조정` |
| `Fix` | 의도와 다르게 동작하는 오류 수정 | `Fix: 피격 방향 계산 기준 수정` |
| `Refactor` | 동작을 유지하는 코드 구조 개선 | `Refactor: 장비 교체 로직 분리` |
| `Optimize` | 성능·메모리·리소스 사용 개선 | `Optimize: 미사용 맵 리소스 정리` |
| `Remove` | 불필요한 기능·코드·에셋 제거 | `Remove: 미사용 디버그 출력 제거` |
| `Docs` | README·기획서·주석·작업 지침 등 문서 변경 | `Docs: 개발 현황과 커밋 컨벤션 정리` |
| `Test` | 테스트 추가·수정 | `Test: 스태미나 차감 검증 추가` |
| `Build` | 빌드 설정·모듈·의존성 변경 | `Build: 프로젝트 모듈 의존성 수정` |
| `Chore` | 다른 유형에 속하지 않는 저장소 유지보수 | `Chore: 생성 파일 제외 규칙 정리` |

| 구성 | 작성 규칙 |
| --- | --- |
| 제목 / Summary | 유형 뒤에 콜론과 공백을 넣고, 핵심 변경을 짧은 한국어 명사형으로 요약 |
| 한국어 본문 | 언어 제목 없이 핵심 변경 1~3개를 `- ` 목록으로 작성 |
| 영어 본문 | 빈 줄 뒤 언어 제목 없이 한국어 항목과 같은 의미·개수·순서로 작성 |
| 줄바꿈 | 제목과 본문 사이, 두 언어의 본문 사이에 빈 줄 사용 |
| 작성 범위 | 실제 커밋에 포함할 변경만 요약하고, 코드 식별자는 원문 유지 |
| 검증 결과 | 실행하지 않은 검사·테스트 결과를 추가하지 않음 |

```text
Add: 포션 회복 기능 추가

- 포션 수량 소비와 체력 회복 구현
- 음용 중 공격·방어·패링·구르기 제한

- Implement potion consumption and health recovery
- Restrict attacks, blocking, parrying, and rolling while drinking
```

GitHub Desktop에서는 첫 줄을 **Summary**, 한국어·영어 항목 전체를 **Description**에 작성합니다. `한국어:`, `English:` 같은 언어 제목은 붙이지 않습니다. 메시지 양식과 Codex의 커밋·푸시 절차는 [git-commit-push 스킬](.agents/skills/git-commit-push/SKILL.md)을 기준으로 하며, 자동 생성용 [Copilot 지침](.github/copilot-instructions.md)에도 같은 양식을 적용합니다.

## 학습·출처와 문서

핵심 게임 구조를 직접 이해하고 구현하는 것을 우선하며, AI 도구는 원리 확인·문제 분석·반복 작업·문서화에 활용합니다. 외부 에셋의 원작 제작과 이 프로젝트의 적용·수정 작업을 구분하고, 재배포 시 각 에셋의 라이선스를 따릅니다.

- 학습 자료: [인프런 — 실전! 언리얼 소울라이크 개발: A to Z](https://www.inflearn.com/course/%EC%96%B8%EB%A6%AC%EC%96%BC-%EC%86%8C%EC%9A%B8%EB%9D%BC%EC%9D%B4%ED%81%AC-%EA%B0%9C%EB%B0%9C?cid=337131)
- 캐릭터: Epic Games MetaHuman
- 중세 의상: **Red_Ilya — Medieval Peasant Outfit Free**, [출처·라이선스·수정 내역](SoulLikeGame/SourceAssets/Characters/MedievalPeasant/ATTRIBUTION.md)
- [MetaHuman 의상 작업 기록](SoulLikeGame/Docs/MetaHumanPeasantOutfit.md), [9월 15일 인수인계](SoulLikeGame/Docs/SessionHandoff_2026-09-15.md)
- [게임 기획서](https://app.notion.com/p/3db0478c5cd280d693f5c9f241c85be0), [초기 기획안 v0.1](SoulLikeGame/Docs/SoulLikeGame_기획서_v0.1.md)

저장소 루트의 이 README를 현재 구현 현황·조작법·실행 방법·커밋 컨벤션의 기준 문서로 사용합니다. 초기 기획안과 과거 작업 기록은 작성 시점의 내용으로 보존합니다.

## 문서 변경 이력

| 버전 | 날짜 | 내용 |
| --- | --- | --- |
| 0.4 | 2026-10-06 | 적 AI·장비·방어·패링·포션·스턴 반영, 실제 조작키와 질주 기준 갱신, 루트 README 통합과 커밋 컨벤션 추가 |
| 0.3 | 2026-09-16 | 장비·전투·적 피격·목표 고정·MetaHuman 작업과 조작표 반영 |
| 0.2 | 2026-09-04 | 스태미나·질주·구르기·상태·화면 표시 반영 |
| 0.1 | 2026-09-02 | 초기 기획과 개발 환경 정리 |
