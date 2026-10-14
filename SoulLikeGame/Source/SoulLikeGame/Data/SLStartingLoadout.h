#pragma once

#include "CoreMinimal.h"
#include "SLStartingLoadout.generated.h"

class ASLArmour;
class ASLWeapon;
class ASLShield;

// 캐릭터 생성 전에 확정할 보스전 시작 장비와 포션
USTRUCT()
struct FSLStartingLoadout
{
	GENERATED_BODY()

	UPROPERTY()
	TArray<TSubclassOf<ASLArmour>> ArmourClasses;

	UPROPERTY()
	TSubclassOf<ASLWeapon> WeaponClass;

	UPROPERTY()
	TSubclassOf<ASLShield> ShieldClass;

	UPROPERTY()
	int32 PotionQuantity = 3;
};
