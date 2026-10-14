// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "Data/SLCombatStatRows.h"
#include "Data/SLStartingLoadout.h"
#include "SLDefine.h"
#include "SLGameModeBase.generated.h"

/**
 * 
 */
UCLASS()
class SOULLIKEGAME_API ASLGameModeBase : public AGameModeBase
{
	GENERATED_BODY()

public:
	ASLGameModeBase();
	bool ShouldShowStartMenu() const { return bShowStartMenu; }
	bool BuildBossLoadout(ESLEquipmentGrade Grade, ECombatType WeaponType, FSLStartingLoadout& OutLoadout, FText& OutError) const;
	bool FindBossSpawnTransform(FTransform& OutTransform) const;

protected:
	virtual void HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer) override;
	virtual APawn* SpawnDefaultPawnAtTransform_Implementation(AController* NewPlayer, const FTransform& SpawnTransform) override;

	UPROPERTY(EditDefaultsOnly, Category = "Game Start")
	bool bShowStartMenu = true;

	// 명시적인 클래스 참조로 패키징에도 포함되는 플레이어 장비 후보
	UPROPERTY(EditDefaultsOnly, Category = "Game Start|Boss Equipment")
	TArray<TSubclassOf<ASLWeapon>> BossWeaponClasses;

	UPROPERTY(EditDefaultsOnly, Category = "Game Start|Boss Equipment")
	TArray<TSubclassOf<ASLShield>> BossShieldClasses;

	UPROPERTY(EditDefaultsOnly, Category = "Game Start|Boss Equipment")
	TArray<TSubclassOf<ASLArmour>> BossArmourClasses;
};
