# THE KNIGHT — SoulLikeGame

> 적의 공격을 읽고, 제한된 스태미나와 회복 기회 안에서 대응을 선택하는 3인칭 소울라이크 액션 게임입니다.

**Unreal Engine 5 · C++ / Blueprint · Windows PC · 1인 개발 포트폴리오**

Necropolis를 탐색하며 장비를 얻고 일반 적과 싸운 뒤, 예배당의 보스에 도전합니다. **시작 메뉴 → 탐색·전투 → 장비·회복 → 보스전 → 사망 후 재도전**까지 이어지는 게임을 완성했으며, Windows Shipping 빌드와 패키징을 마쳤습니다.

[게임 기획서](https://app.notion.com/p/3db0478c5cd280d693f5c9f241c85be0) · [클래스 구조와 정보](https://app.notion.com/p/3db0478c5cd28053b830fa094e4510ce) · [시퀀스 다이어그램](https://app.notion.com/p/3db0478c5cd280519d88ed76234530b3) · [게임 워크플로우](https://app.notion.com/p/3db0478c5cd280558ca2c3e562b7396b)

## 프로젝트 소개

| 항목 | 내용 |
| --- | --- |
| 개발자 | 문현우 |
| 개발 형태 / 기간 | 1인 학습·포트폴리오 프로젝트 / 2026년 9월~10월 |
| 장르 / 플랫폼 | 3인칭 소울라이크 액션 / Windows PC, 싱글플레이 |
| 엔진 / 언어 | Unreal Engine 5.8 / C++ / Blueprint |
| 주요 기술 | Enhanced Input, Gameplay Tags, Animation Montage·Notify, AI Perception, Behavior Tree·Blackboard, Data Asset·Data Table, UMG |
| 제작·개발 도구 | JetBrains Rider, Unreal Editor, Blender, Git·Git LFS, GitHub Desktop |
| 개발 보조 | Codex, Rider·Unreal MCP, GitHub Copilot |
| 완성 범위 | Necropolis 플레이 구역, 일반 적·보스 전투, 장비·회복, 시작 메뉴, 체크포인트·리스폰, Windows 패키징 |
| 문서 기준일 | 2026-10-16 |

이 프로젝트에서는 **애니메이션에 맞는 전투 판정**, **상태가 겹칠 때의 행동 제어**, **사망과 재도전 시의 상태 복구**를 중심으로 게임플레이를 구현했습니다. C++는 규칙·상태·수치·생명주기를 담당하고, Blueprint와 데이터 에셋은 캐릭터·동작·장비·효과·UI를 연결합니다.

인프런 **실전! 언리얼 소울라이크 개발: A to Z**를 학습 기반으로 사용했습니다. 학습한 전투 구조를 바탕으로 장비 등급과 수치 데이터, 상자 상호작용, 시작 메뉴와 보스전 선택, 체크포인트·리스폰, 전장 결계와 오디오 등을 프로젝트에 맞게 확장·통합했습니다. 외부 에셋과 AI 도구의 사용 범위는 아래 [학습·출처와 제작 범위](#credits)에 정리했습니다.

## 플레이 구성

### 처음부터 플레이

시작 지점에서 이동과 전투를 익힌 뒤 Necropolis를 탐색합니다. 상자를 열어 무기·방패·방어구를 교체하고 포션을 보충하며, 순찰하는 적을 지나 예배당의 보스에 도전합니다.

- **공격과 생존의 선택:** 일반·강·질주·특수 공격, 구르기, 방어, 패링이 스태미나를 공유합니다. 공격 이후에도 대응할 자원을 남기는 것이 중요합니다.
- **장비 선택:** 주먹, 검·방패, 두손 무기의 동작을 구분하고, 무기·방패·방어구의 Normal·Rare·Epic·Legendary 등급을 수치와 HUD 색상으로 표시합니다.
- **회복의 위험:** F를 누르면 필요한 경우 무기를 먼저 넣은 뒤 포션을 마십니다. 회복과 수량 차감은 음용 애니메이션의 지정 시점에 일어나며, 그 전에 동작이 중단되면 회복되지 않습니다.
- **재도전:** 체크포인트를 통과하면 부활 위치가 갱신됩니다. 사망 후 화면 페이드와 함께 같은 캐릭터·장비를 유지한 채 체력·스태미나와 포션 3개를 복구합니다. 교전했던 살아 있는 적은 위치·능력치·감지 상태를 초기화합니다.
- **보스전 마무리:** 보스 처치 시 결계를 해제하고 보스 체력바·전투 음악을 종료합니다. Backspace로 맵을 초기화하고 시작 메뉴로 돌아갈 수 있습니다.

### 보스전 바로 시작

시작 메뉴에서 **주먹 / 검·방패 / 두손 무기**와 난이도를 선택하면 지정 장비를 갖추고 예배당 앞에서 시작합니다. 난이도는 지급 장비 등급과 포션 수량으로 구성하며, 사망 후에도 같은 시작 위치와 난이도별 포션 수량을 사용합니다.

| 난이도 | 지급 장비 등급 | 시작·부활 포션 |
| --- | --- | --- |
| 최상 | Normal | 1개 |
| 상 | Rare | 2개 |
| 중 | Epic | 3개 |
| 하 | Legendary | 4개 |

조건에 맞는 장비 후보 중에서 무기·방패·부위별 방어구를 선택합니다. 주먹은 공용 주먹 무기를 사용하며, Normal 등급의 기본 복장은 상의·바지·신발로 구성합니다.

## 현재 구현 상태

| 시스템 | 구현 내용 |
| --- | --- |
| 이동·카메라 | 카메라 기준 이동, 질주·방향별 구르기, 목표 고정·좌우 대상 전환, 대상 사망·거리 이탈 시 고정 해제 |
| 전투 | 전투 스타일별 몽타주, 일반·강·질주·특수 공격, 콤보 입력 예약, 타격 구간별 중복 피해 방지 |
| 방어·피격 | 방패·방향·스태미나에 따른 방어, Notify 기반 패링·회피 무적 구간, 방향별 피격·넉백·스턴, 사망 래그돌과 무기 분리 |
| 장비·수치 | 무기·방패·방어구 5부위 획득과 교체, 장착·보관 소켓 전환, 등급·공격 배율·비용·방어력·초기 스태미나 데이터 관리 |
| 상호작용·회복 | 상자 열기 우선 처리, 장비·포션 공용 픽업, 포션 음용·중단 처리와 수량 표시 |
| 일반 적·보스 AI | 감지·순찰·접근·공격·경직 행동, 무기별 공격 거리, 보스의 스태미나에 따른 측면 이동, 공격 종료·실패 처리 |
| 게임 진행 | 일반 플레이·보스전 선택, 로딩 대기와 페이드, 체크포인트 알림, 사망 후 자동 리스폰, 시작 메뉴 복귀 |
| UI | 체력·스태미나·포션 HUD, 무기·방패·방어구 아이콘과 등급색, 적·보스 체력바, 목표 고정 표시, I키 플레이 가이드 |
| 레벨·연출 | Necropolis의 전투·장비 동선, 보스 입구 결계·종소리, 상황별 BGM, 공격·장착 효과음, 등급별 무기 잔상과 방어·패링 불꽃 |
| 캐릭터·에셋 | MetaHuman 캐릭터, 부위별 방어구와 Leader Pose 연결, 메시·스킨 웨이트·LOD·천 충돌 조정, 에셋 원본·제작 스크립트 관리 |

## 조작 방법

키보드·마우스 기준입니다. 플레이 중 **I**를 누르면 게임을 일시정지하고 조작 안내를 확인할 수 있습니다.

| 행동 | 입력 |
| --- | --- |
| 이동 / 시점 | W · A · S · D / 마우스 이동 |
| 구르기 | Space를 짧게 누르고 놓기 |
| 질주 | 이동하면서 Space 길게 유지 |
| 상자 열기·장비 획득·포션 줍기 | 가까이에서 C |
| 무기 꺼내기·넣기 | R |
| 일반 공격 | 마우스 왼쪽 버튼을 짧게 누르고 놓기 |
| 강공격 | 왼쪽 Shift + 마우스 왼쪽 버튼 |
| 특수 공격 | 마우스 왼쪽 버튼 길게 누르기 |
| 질주 공격 | 질주 중 일반 공격 |
| 방어 | 왼쪽 Ctrl 유지 |
| 패링 | 마우스 오른쪽 버튼, 누르는 즉시 실행 |
| 포션 사용 | F — 무장 중에는 무기를 넣은 뒤 음용 |
| 목표 고정·해제 | 마우스 휠 버튼 클릭 |
| 고정 대상 변경 | Q: 왼쪽 / E: 오른쪽 |
| 플레이 가이드 | I로 열기·닫기, 열린 가이드는 Esc로도 닫기 |
| 시작 메뉴로 돌아가기 | Backspace — 현재 맵을 초기화 |

방어·패링은 검·방패 스타일의 무기와 방패를 보유한 상태에서 사용합니다. 무기를 넣은 상태의 공격 입력은 무기를 꺼내는 동작으로 연결되며, 목표 고정 중에는 카메라가 적을 따라갑니다.

## 구현 구조

### 입력부터 타격까지

**Enhanced Input → 행동 상태·스태미나 확인 → 공격 몽타주 → Notify 타격 구간 → 무기 소켓 트레이스 → 피해·피격 반응 → 종료 또는 다음 콤보**

`Gameplay Tag`로 행동 상태와 공격 종류를 표현하고, `USLMontageActionData`로 전투 스타일별 몽타주를 조회합니다. 타격·콤보·패링·무적·장착·포션의 시점은 각각의 Notify에서 연결해 화면에 보이는 동작과 실제 규칙을 맞춥니다. 무기 충돌 컴포넌트는 활성 구간에만 두 소켓 사이를 검사하며, 이미 맞은 액터를 기록해 한 구간의 중복 피해를 막습니다.

### 책임 분리

| 담당 | 역할 | 코드 |
| --- | --- | --- |
| 플레이어 | 입력, 행동 조건·콤보, 피격·사망·리스폰 복구 | [SLCharacter](SoulLikeGame/Source/SoulLikeGame/Character/SLCharacter.cpp) |
| 진행·메뉴 | 시작 모드·장비 구성, 플레이어 생성, 페이드·가이드·재도전 | [SLGameModeBase](SoulLikeGame/Source/SoulLikeGame/GameModes/SLGameModeBase.cpp), [SLPlayerController](SoulLikeGame/Source/SoulLikeGame/Player/SLPlayerController.cpp), [SLMenuTransitionSubsystem](SoulLikeGame/Source/SoulLikeGame/UI/SLMenuTransitionSubsystem.cpp) |
| 상태·능력치 | Gameplay Tag 상태, 체력·스태미나·방어력 계산과 변경 알림 | [SLStateComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLStateComponent.cpp), [SLAttributeComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLAttributeComponent.cpp) |
| 장비·타격 | 장비 슬롯·전투 모드, 공격 데이터, 트레이스와 무기 잔상 | [SLCombatComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLCombatComponent.cpp), [SLWeapon](SoulLikeGame/Source/SoulLikeGame/Equipments/SLWeapon.cpp), [SLWeaponCollisionComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLWeaponCollisionComponent.cpp) |
| 목표·회전 | 유효한 적 선택·전환, 록온 카메라와 공격 중 방향 제어 | [SLTargetingComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLTargetingComponent.cpp), [SLRotationComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLRotationComponent.cpp) |
| 적·AI | 인식·타깃·행동 트리, 공격·경직·사망, 교전 초기화 | [SLEnemy](SoulLikeGame/Source/SoulLikeGame/Character/SLEnemy.cpp), [SLBoss](SoulLikeGame/Source/SoulLikeGame/Character/SLBoss.cpp), [SLEnemyAIController](SoulLikeGame/Source/SoulLikeGame/AI/SLEnemyAIController.cpp), [AI](SoulLikeGame/Source/SoulLikeGame/AI) |
| 월드·상호작용 | 체크포인트, 보스 결계·종소리, 상자와 공용 픽업 | [World](SoulLikeGame/Source/SoulLikeGame/World), [SLChest](SoulLikeGame/Source/SoulLikeGame/Items/SLChest.cpp), [SLPickupItem](SoulLikeGame/Source/SoulLikeGame/Items/SLPickupItem.cpp) |
| 회복·UI | 포션 수량·음용 액터, 변경 알림을 구독하는 능력치·장비 HUD | [SLPotionInventoryComponent](SoulLikeGame/Source/SoulLikeGame/Components/SLPotionInventoryComponent.cpp), [SLPlayerHUDWidget](SoulLikeGame/Source/SoulLikeGame/UI/SLPlayerHUDWidget.cpp) |

### 동작과 수치의 데이터 분리

- **몽타주 데이터:** [SLMontageActionData](SoulLikeGame/Source/SoulLikeGame/Data/SLMontageActionData.h)와 `DA_Fist`, `DA_SwordAndShield`, `DA_TwoHanded`, 적·보스용 Data Asset으로 공격 태그와 동작을 연결합니다.
- **전투 수치:** [SLCombatStatRows](SoulLikeGame/Source/SoulLikeGame/Data/SLCombatStatRows.h)와 `DT_WeaponStats`, `DT_ShieldStats`, `DT_ArmourStats`, `DT_CharacterStats`, `DT_EnemyStats`, `DT_BossStats`로 장비 수치와 초기 스태미나를 관리합니다.
- **시작 장비:** [SLStartingLoadout](SoulLikeGame/Source/SoulLikeGame/Data/SLStartingLoadout.h)에 선택 결과를 담고, 보스전 캐릭터의 `BeginPlay` 이전에 전달해 기본 장비 생성 과정에 반영합니다.
- **화면 갱신:** 능력치·포션·장비 변경 델리게이트를 HUD가 구독합니다. UI는 변경 통지를 통해 현재 상태를 표시합니다.

## 주요 문제 해결

### 사망 후 장비·입력·AI 상태가 남는 문제

캐릭터의 래그돌만 해제하면 무기의 물리 상태, 이전 콤보·타이머, 이동 제한과 적의 감지 기억이 남을 수 있었습니다. 플레이어 복구를 `RespawnAt`으로 모아 메시의 부착·충돌·물리 상태와 입력·능력치를 복원하고, 동일한 장비 액터를 다시 소켓에 연결했습니다. AI는 감지 기록과 Blackboard를 정리한 뒤 교전했던 살아 있는 적의 위치·능력치를 복구하고 행동 트리를 다시 시작합니다. 보스 체력바와 음악도 함께 초기화합니다.

관련 코드: [SLCharacter::RespawnAt](SoulLikeGame/Source/SoulLikeGame/Character/SLCharacter.cpp), [SLEnemyAIController::ResetForPlayerDeath](SoulLikeGame/Source/SoulLikeGame/AI/SLEnemyAIController.cpp)

### 애니메이션 중단과 비동기 종료 처리

AI 공격 몽타주가 재생되지 않았는데 종료 콜백을 기다리면 행동 트리가 진행되지 않을 수 있었습니다. `PerformAttack`의 시작 성공 여부를 반환해 실패 시 태스크를 즉시 종료하고, 재생에 성공한 경우에만 종료 콜백을 기다리도록 했습니다. 포션은 무장 해제의 **정상 종료** 이후에만 음용으로 이어지게 하여 피격·사망으로 중단된 요청이 뒤늦게 실행되는 것을 막았습니다.

관련 코드: [BTTask_PerformAttack](SoulLikeGame/Source/SoulLikeGame/AI/Task/BTTask_PerformAttack.cpp), [SLCharacter::Consume](SoulLikeGame/Source/SoulLikeGame/Character/SLCharacter.cpp)

### 여러 적이 공유하는 행동 트리의 참조 관리

공유 서비스 노드에 특정 적의 참조를 보관하면 다른 적의 판단에 잘못 사용될 수 있습니다. 행동 서비스는 `TickNode`에서 해당 `OwnerComp`의 AI Controller와 Pawn을 조회하고, 그 적과 Blackboard를 `UpdateBehavior`에 전달하도록 구성했습니다. 경직 상태는 거리·공격 판단보다 먼저 검사합니다.

관련 코드: [BTService_SelectBehavior](SoulLikeGame/Source/SoulLikeGame/AI/Service/BTService_SelectBehavior.cpp)

### 전투 동선과 상호작용의 순서

상자와 내부 아이템이 동시에 감지되는 상황에서는 상자를 우선 탐색하고 열기 중 중복 입력을 막았습니다. 거리는 상자 중심 대신 표면을 기준으로 계산합니다. 보스가 입구 밖의 플레이어를 먼저 감지하더라도 캐릭터 캡슐이 문을 완전히 통과한 뒤 결계를 활성화해 입장이 막히는 문제를 보완했습니다.

관련 코드: [SLChest](SoulLikeGame/Source/SoulLikeGame/Items/SLChest.cpp), [SLBossArena](SoulLikeGame/Source/SoulLikeGame/World/SLBossArena.cpp)

### 외형·오디오와 리소스 조정

부위별 방어구를 MetaHuman의 포즈에 연결하고, 대표 이동·공격·방어·구르기 자세에서 메시 형상과 스킨 웨이트·천 충돌을 조정했습니다. 오디오는 캐릭터 위치를 거리 감쇠 기준으로 사용하면서 카메라의 방향감을 유지하도록 보완했습니다. 텍스처 최대 해상도와 Lumen 품질·노출을 조정한 기록은 [10월 3주차 보고서](https://app.notion.com/p/3f70478c5cd28128b578f365f24d47fd)에 정리했습니다.

## 실행 방법

### 개발 환경에서 실행

1. Unreal Engine **5.8**, Unreal C++용 MSVC 빌드 도구·Windows SDK, Git LFS를 준비합니다.
2. 저장소를 복제하고 루트에서 LFS 에셋을 내려받습니다.

   ```powershell
   git clone https://github.com/m00nhyunw00/SoulLikeGame.git
   cd SoulLikeGame
   git lfs install
   git lfs pull
   ```

3. [SoulLikeGame.uproject](SoulLikeGame/SoulLikeGame.uproject)를 Rider 등 Unreal C++ 개발 환경에서 열고 `SoulLikeGameEditor / Development / Win64`를 빌드합니다.
4. Unreal Editor에서 기본 맵 **`/Game/_Game/Maps/Necropolis`**를 엽니다. [DefaultEngine.ini](SoulLikeGame/Config/DefaultEngine.ini)에 시작 맵과 `BP_SLGameMode`가 지정되어 있습니다.
5. 기본 Player Start에서 Play를 실행하고 시작 메뉴에서 **처음부터 플레이** 또는 **보스전**을 선택합니다.

`.uproject`에서 활성화한 `ModelContextProtocol`, `AllToolsets`, `MetaHumanCharacter` 등 플러그인을 사용할 수 있는 엔진 환경이 필요합니다. `RiderLink`는 저장소에 포함하지 않습니다. `.uasset`, `.umap`, `.blend`는 Git LFS로 관리하므로 포인터 파일만 받은 상태에서는 에셋을 열 수 없습니다.

### Windows 패키징

프로젝트의 패키징 설정은 **Shipping / Win64**, `Necropolis` 맵, **Pak·Io Store**, 필수 구성 요소 포함을 기준으로 합니다. 에디터의 **Platforms → Windows → Package Project**에서 저장소 밖의 출력 폴더를 선택합니다. 패키징 후에는 출력된 Windows 폴더 전체를 유지하고 `SoulLikeGame.exe`를 실행합니다.

Windows Shipping 빌드·패키징 성공과 주요 플레이 점검은 [10월 3주차 보고서](https://app.notion.com/p/3f70478c5cd28128b578f365f24d47fd)에 기록되어 있습니다. 상세 절차와 확인 항목은 [Windows 패키징 체크리스트](SoulLikeGame/Docs/Windows_Packaging_Checklist.txt)를 참고합니다.

<details>
<summary>기술 회고와 추가 검증 항목</summary>

- 질주 스태미나는 현재 Enhanced Input의 `Triggered` 호출마다 차감합니다. 서로 다른 프레임 속도에서 동일한 소비량을 유지하려면 시간 기반 계산으로 개선할 여지가 있습니다.
- 장비·천의 착용 검사는 대표 자세와 표본 프레임을 기준으로 했습니다. 모든 애니메이션 조합의 관통 여부는 별도 검증 대상입니다.
- 텍스처·조명 리소스를 조정했지만 하드웨어별 프레임 시간·메모리의 전후 비교 벤치마크는 제시하지 않습니다.

</details>

## 폴더 안내

아래 경로는 저장소 루트 기준입니다.

| 경로 | 내용 |
| --- | --- |
| [Source/SoulLikeGame](SoulLikeGame/Source/SoulLikeGame) | 캐릭터·전투·AI·장비·아이템·월드·UI C++ 구현 |
| [Content/_Game](SoulLikeGame/Content/_Game) | 게임용 Blueprint, 입력, AI, 데이터, 맵, UI |
| [Content/_Assets](SoulLikeGame/Content/_Assets) | 게임에 연결한 장비·애니메이션·사운드·효과 등 |
| [Content/Necropolis](SoulLikeGame/Content/Necropolis) | Necropolis 배경 에셋 |
| [Content/_Assets/Characters/MetaHumans](SoulLikeGame/Content/_Assets/Characters/MetaHumans) | MetaHuman 캐릭터와 의상 |
| [Config](SoulLikeGame/Config) | 시작 맵, 입력·충돌·렌더링·패키징 설정 |
| [SourceAssets](SoulLikeGame/SourceAssets) | 장비·의상·UI·효과 원본, 제작 스크립트, 검증·출처 기록 |
| [Tools/MetaHuman](SoulLikeGame/Tools/MetaHuman) | 의상 적용·외형 복구·검증 도구 |
| [Plugins/MetaHumanWardrobeEditor](SoulLikeGame/Plugins/MetaHumanWardrobeEditor) | 의상 조립을 보조하는 에디터 확장 |
| [Docs](SoulLikeGame/Docs) | 초기 기획안, 작업 기록, 패키징 체크리스트 |
| [.agents/skills](.agents/skills) | 코드 주석·Git·문서·에셋 작업 절차 |

<a id="credits"></a>

## 학습·출처와 제작 범위

게임플레이 구현·수정, Blueprint·데이터 연결, 레벨 구성, UI·연출 조정과 패키징을 개인 프로젝트로 진행했습니다. 아래와 같이 학습 자료, 외부 원작 에셋, 프로젝트에서의 적용·가공과 AI 보조 작업을 구분합니다.

| 구분 | 사용·작업 범위 |
| --- | --- |
| 학습 기반 | [인프런 — 실전! 언리얼 소울라이크 개발: A to Z](https://www.inflearn.com/course/%EC%96%B8%EB%A6%AC%EC%96%BC-%EC%86%8C%EC%9A%B8%EB%9D%BC%EC%9D%B4%ED%81%AC-%EA%B0%9C%EB%B0%9C?cid=337131)의 전투·AI 구조 학습과 프로젝트 확장 |
| 외부 에셋 | Epic Games MetaHuman, Necropolis 배경, 기존 애니메이션·사운드·장비 에셋을 각 원본의 이용 조건에 따라 활용 |
| 의상 출처 | **Red_Ilya — Medieval Peasant Outfit Free**, CC BY 4.0. Nasim 체형 피팅·스킨 웨이트·부위 분리·LOD 조정. [원작 링크·라이선스·수정 내역](SoulLikeGame/SourceAssets/Characters/MedievalPeasant/ATTRIBUTION.md) |
| 에셋 가공·추가 | 프로젝트 규격에 맞춘 무기·방패·방어구 형상·재질·스킨·LOD 조정, 장비 아이콘·전투 효과 제작. [방어구 제작 기록](SoulLikeGame/SourceAssets/Armour/Knight03/README.md), [무기 제작 기록](SoulLikeGame/SourceAssets/Weapons/Polearm/README_Polearms45.md), [장비 아이콘](SoulLikeGame/SourceAssets/UI/WeaponIcons/README.md), [패링 효과](SoulLikeGame/SourceAssets/Effects/ParrySparks/README.md) |
| AI 보조 | Codex·GitHub Copilot과 Rider·Unreal 연동을 코드 분석·구현 보조·오류 수정, 에셋 제작·가공 스크립트, 반복 검증·문서화에 활용. 일부 장비 제작은 AI 보조 모델링과 참고 이미지 가공을 포함하며 편집 원본과 작업 기록을 `SourceAssets`에 보존 |

개발 과정과 판단 근거는 [10월 15일 개발 노트](https://velog.io/@m00nhyunw00/2026.10.15-%EB%94%94%EB%B2%A8%EB%A1%9C%EC%BC%93-%EC%96%B8%EB%A6%AC%EC%96%BC5-%EA%B0%9C%EC%9D%B8-%ED%94%84%EB%A1%9C%EC%A0%9D%ED%8A%B8-%EA%B0%9C%EB%B0%9C-%EB%85%B8%ED%8A%B8)와 [주간보고서](https://app.notion.com/p/3f70478c5cd28128b578f365f24d47fd)에서 확인할 수 있습니다. [초기 기획안 v0.1](SoulLikeGame/Docs/SoulLikeGame_기획서_v0.1.md)과 과거 작업 기록은 작성 당시의 자료로 보존합니다.

## 커밋 컨벤션

<details>
<summary>저장소 운영 규칙: 한국어 제목과 한국어·영어 본문</summary>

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

</details>

## 문서 변경 이력

| 버전 | 날짜 | 내용 |
| --- | --- | --- |
| 1.0 | 2026-10-16 | 완성 버전 포트폴리오 정리: 일반·보스전 흐름, 재도전·메뉴·전장 시스템, 주요 문제 해결, 현재 조작·실행 방법과 제작 범위 반영 |
| 0.4 | 2026-10-06 | 적 AI·장비·방어·패링·포션·스턴, 실제 조작키, 루트 README 통합과 커밋 컨벤션 추가 |
| 0.3 | 2026-09-16 | 장비·전투·적 피격·목표 고정·MetaHuman 작업과 조작표 반영 |
| 0.2 | 2026-09-04 | 스태미나·질주·구르기·상태·화면 표시 반영 |
| 0.1 | 2026-09-02 | 초기 기획과 개발 환경 정리 |
