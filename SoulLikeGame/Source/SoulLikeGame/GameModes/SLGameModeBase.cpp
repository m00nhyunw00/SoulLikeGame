// Fill out your copyright notice in the Description page of Project Settings.


#include "GameModes/SLGameModeBase.h"

#include "Character/SLCharacter.h"
#include "Engine/TargetPoint.h"
#include "EngineUtils.h"
#include "Equipments/SLArmour.h"
#include "Equipments/SLFistWeapon.h"
#include "Equipments/SLShield.h"
#include "Equipments/SLWeapon.h"
#include "Player/SLPlayerController.h"
#include "UObject/ConstructorHelpers.h"

ASLGameModeBase::ASLGameModeBase()
{
	// 적·보스 전용 무기를 제외한 플레이어 장비만 후보로 등록
	const TCHAR* WeaponNames[] = { TEXT("BP_Fist"), TEXT("BP_Sword1"), TEXT("BP_Sword2"), TEXT("BP_Sword3"), TEXT("BP_Sword4"), TEXT("BP_Sword5"), TEXT("BP_Sword6"), TEXT("BP_Polearm1"), TEXT("BP_Polearm2"), TEXT("BP_Polearm3"), TEXT("BP_Polearm4") };
	for (const TCHAR* Name : WeaponNames)
	{
		ConstructorHelpers::FClassFinder<ASLWeapon> Asset(*FString::Printf(TEXT("/Game/_Game/Blueprints/Equipments/Player/%s"), Name));
		if (Asset.Succeeded()) BossWeaponClasses.Add(Asset.Class);
	}
	for (int32 Index = 1; Index <= 4; ++Index)
	{
		ConstructorHelpers::FClassFinder<ASLShield> Asset(*FString::Printf(TEXT("/Game/_Game/Blueprints/Equipments/Player/BP_Shield%d"), Index));
		if (Asset.Succeeded()) BossShieldClasses.Add(Asset.Class);
	}
	const TCHAR* Parts[] = { TEXT("Boots"), TEXT("Chest"), TEXT("Pants"), TEXT("Helmet"), TEXT("Gloves") };
	for (int32 PartIndex = 0; PartIndex < UE_ARRAY_COUNT(Parts); ++PartIndex)
	{
		// Normal 등급에는 기존 기본 복장인 상의·바지·신발만 존재
		for (int32 Index = PartIndex < 3 ? 1 : 2; Index <= 4; ++Index)
		{
			ConstructorHelpers::FClassFinder<ASLArmour> Asset(*FString::Printf(TEXT("/Game/_Game/Blueprints/Equipments/Armour/BP_%s%d"), Parts[PartIndex], Index));
			if (Asset.Succeeded()) BossArmourClasses.Add(Asset.Class);
		}
	}
}

void ASLGameModeBase::HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer)
{
	// 시작 버튼을 누르기 전에는 플레이어 캐릭터 생성 보류
	if (!bShowStartMenu || !Cast<ASLPlayerController>(NewPlayer))
	{
		Super::HandleStartingNewPlayer_Implementation(NewPlayer);
	}
}

bool ASLGameModeBase::BuildBossLoadout(ESLEquipmentGrade Grade, ECombatType WeaponType, FSLStartingLoadout& OutLoadout, FText& OutError) const
{
	OutLoadout = FSLStartingLoadout();
	if (Grade < ESLEquipmentGrade::Normal || Grade > ESLEquipmentGrade::Legendary || (WeaponType != ECombatType::MeleeFists && WeaponType != ECombatType::SwordShield && WeaponType != ECombatType::TwoHanded))
	{
		OutError = FText::FromString(TEXT("난이도와 무기 종류를 선택해 주세요."));
		return false;
	}

	TArray<TSubclassOf<ASLWeapon>> Weapons;
	for (const TSubclassOf<ASLWeapon>& WeaponClass : BossWeaponClasses)
	{
		const ASLWeapon* Weapon = WeaponClass ? WeaponClass.GetDefaultObject() : nullptr;
		if (!Weapon || Weapon->GetCombatType() != WeaponType) continue;
		if (WeaponType == ECombatType::MeleeFists ? Weapon->IsA<ASLFistWeapon>() : Weapon->GetConfiguredGrade() == Grade)
		{
			Weapons.AddUnique(WeaponClass);
		}
	}
	TArray<TSubclassOf<ASLShield>> Shields;
	for (const TSubclassOf<ASLShield>& ShieldClass : BossShieldClasses)
	{
		if (ShieldClass && ShieldClass.GetDefaultObject()->GetConfiguredGrade() == Grade) Shields.AddUnique(ShieldClass);
	}
	if (Weapons.IsEmpty() || Shields.IsEmpty())
	{
		OutError = FText::FromString(TEXT("선택한 등급·종류에 맞는 무기 또는 방패가 없습니다."));
		return false;
	}

	for (EArmourType Part : { EArmourType::Helmet, EArmourType::Chest, EArmourType::Pants, EArmourType::Boots, EArmourType::Gloves })
	{
		TArray<TSubclassOf<ASLArmour>> Candidates;
		for (const TSubclassOf<ASLArmour>& ArmourClass : BossArmourClasses)
		{
			const ASLArmour* Armour = ArmourClass ? ArmourClass.GetDefaultObject() : nullptr;
			if (Armour && Armour->GetArmourType() == Part && Armour->GetConfiguredGrade() == Grade) Candidates.AddUnique(ArmourClass);
		}
		if (Candidates.IsEmpty())
		{
			if (Grade == ESLEquipmentGrade::Normal && (Part == EArmourType::Helmet || Part == EArmourType::Gloves)) continue;
			OutError = FText::FromString(TEXT("선택한 등급에 필요한 방어구가 없습니다."));
			return false;
		}
		OutLoadout.ArmourClasses.Add(Candidates[FMath::RandRange(0, Candidates.Num() - 1)]);
	}

	OutLoadout.WeaponClass = Weapons[FMath::RandRange(0, Weapons.Num() - 1)];
	OutLoadout.ShieldClass = Shields[FMath::RandRange(0, Shields.Num() - 1)];
	OutLoadout.PotionQuantity = static_cast<int32>(Grade); // Normal 1 / Rare 2 / Epic 3 / Legendary 4
	return true;
}

bool ASLGameModeBase::FindBossSpawnTransform(FTransform& OutTransform) const
{
	for (TActorIterator<ATargetPoint> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("BossBattleSpawn")))
		{
			OutTransform = FTransform(FRotator(0.f, It->GetActorRotation().Yaw, 0.f), It->GetActorLocation());
			return true;
		}
	}
	return false;
}

APawn* ASLGameModeBase::SpawnDefaultPawnAtTransform_Implementation(AController* NewPlayer, const FTransform& SpawnTransform)
{
	const ASLPlayerController* PlayerController = Cast<ASLPlayerController>(NewPlayer);
	if (!PlayerController || !PlayerController->IsBossBattleMode())
	{
		return Super::SpawnDefaultPawnAtTransform_Implementation(NewPlayer, SpawnTransform);
	}

	UClass* PawnClass = GetDefaultPawnClassForController(NewPlayer);
	if (!PawnClass || !PawnClass->IsChildOf(ASLCharacter::StaticClass())) return nullptr;
	FActorSpawnParameters Params;
	Params.Instigator = GetInstigator();
	Params.ObjectFlags |= RF_Transient;
	Params.bDeferConstruction = true;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
	ASLCharacter* PlayerCharacter = GetWorld()->SpawnActor<ASLCharacter>(PawnClass, SpawnTransform, Params);
	if (PlayerCharacter)
	{
		// BeginPlay의 기존 DefaultArmourClasses 생성 루프에서 선택 장비 사용
		PlayerCharacter->ConfigureStartingLoadout(PlayerController->GetStartingLoadout());
		PlayerCharacter->FinishSpawning(SpawnTransform);
	}
	return PlayerCharacter;
}

