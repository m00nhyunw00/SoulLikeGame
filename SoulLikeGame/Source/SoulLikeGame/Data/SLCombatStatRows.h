#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "GameplayTagContainer.h"
#include "SLCombatStatRows.generated.h"

// 장비 등급; 기존 BP에 등급 정보가 없는 장비는 미지정
UENUM(BlueprintType)
enum class ESLEquipmentGrade : uint8
{
	Unspecified UMETA(DisplayName = "Unspecified"),
	Normal UMETA(DisplayName = "Normal"),
	Rare UMETA(DisplayName = "Rare"),
	Epic UMETA(DisplayName = "Epic"),
	Legendary UMETA(DisplayName = "Legendary"),
};

// 무기별 기본 공격력·등급·공격 태그별 배율과 스태미나 비용
USTRUCT(BlueprintType)
struct SOULLIKEGAME_API FSLWeaponStatRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon", meta = (ClampMin = "0.0"))
	float BaseDamage = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon")
	ESLEquipmentGrade Grade = ESLEquipmentGrade::Unspecified;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon")
	TMap<FGameplayTag, float> DamageMultiplierMap;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon")
	TMap<FGameplayTag, float> StaminaCostMap;
};

// 방패·방어구 테이블에서 공유하는 방어력·등급
USTRUCT(BlueprintType)
struct SOULLIKEGAME_API FSLDefenceStatRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Defence", meta = (ClampMin = "0.0"))
	float DefenseAmount = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Defence")
	ESLEquipmentGrade Grade = ESLEquipmentGrade::Unspecified;
};

// 플레이어·적·보스 테이블에서 공유하는 초기 스태미나 설정
USTRUCT(BlueprintType)
struct SOULLIKEGAME_API FSLStaminaStatRow : public FTableRowBase
{
	GENERATED_BODY()

	// 생성 시 적용할 초기 현재 스태미나
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stamina", meta = (ClampMin = "0.0"))
	float BaseStamina = 100.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stamina", meta = (ClampMin = "0.001"))
	float MaxStamina = 100.f;

	// 현재 회복 타이머 호출 1회당 회복량; 초당 회복량이 아님
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stamina", meta = (ClampMin = "0.0"))
	float StaminaRegenRate = 0.2f;
};
