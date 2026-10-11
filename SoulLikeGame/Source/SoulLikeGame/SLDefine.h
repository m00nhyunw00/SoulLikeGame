#pragma once

// 프로젝트의 Interaction 오브젝트 채널을 코드에서 참조할 별칭
#define COLLISION_OBJECT_INTERACTION ECC_GameTraceChannel1
// 프로젝트의 Targeting 오브젝트 채널을 코드에서 참조할 별칭
#define COLLISION_OBJECT_TARGETING ECC_GameTraceChannel2

// 능력치 변경 알림과 UI 갱신 대상을 구분하는 타입
UENUM(BlueprintType)
enum class ESLAttributeType : uint8
{
	Stamina,
	Health,
};

// 피격 캐릭터의 정면을 기준으로 구분한 공격자 방향
UENUM(BlueprintType)
enum class EHitDirection : uint8
{
	Front,
	Back,
	Left,
	Right,
};

// LockOn 후보 선택 방향; None은 좌우 조건 없이 탐색
UENUM(BlueprintType)
enum class ESwitchingDirection : uint8
{
	None,
	Left,
	Right,
};

// 무기별 애니메이션 선택에 사용할 전투 스타일; 전투 모드 활성 여부와는 별개
UENUM(BlueprintType)
enum class ECombatType : uint8
{
	None,
	SwordShield,
	TwoHanded,
	MeleeFists
};

// 활성화·비활성화할 무기 타격 판정 선택; None은 판정 변경 없음
UENUM(BlueprintType)
enum class EWeaponCollisionType : uint8
{
	None,
	MainCollision,
	SecondCollision,
};

// AI 행동 패턴
UENUM(BlueprintType)
enum class EAIBehavior : uint8
{
	Idle,
	Patrol,
	MeleeAttack,
	Approach,
	Stunned,
	Strafe,
};

// 방어구 타입
UENUM(BlueprintType)
enum class EArmourType : uint8
{
	Helmet,
	Chest,
	Pants,
	Boots,
	Gloves,
};

// 장비 타입
UENUM(BlueprintType)
enum class EEquipmentType : uint8
{
	Weapon,
	Shield,
	Armour,
};

// 일반 피격과 넉백 몽타주 선택용 반응 구분
UENUM(BlueprintType)
enum class EDamageType : uint8
{
	HitBack,
	KnockBack,
};
