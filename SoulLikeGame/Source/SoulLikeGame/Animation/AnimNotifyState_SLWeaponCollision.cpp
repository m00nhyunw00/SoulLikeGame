// Fill out your copyright notice in the Description page of Project Settings.


#include "Animation/AnimNotifyState_SLWeaponCollision.h"

#include "Components/SLCombatComponent.h"
#include "Equipments/SLWeapon.h"

UAnimNotifyState_SLWeaponCollision::UAnimNotifyState_SLWeaponCollision(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
}

void UAnimNotifyState_SLWeaponCollision::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, 
	float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);

	// 애니메이션을 재생하는 액터의 전투 컴포넌트에서 주 무기 조회
	if (const AActor* OwnerActor = MeshComp->GetOwner())
	{
		if (const USLCombatComponent* CombatComponent = OwnerActor->GetComponentByClass<USLCombatComponent>())
		{
			const ASLWeapon* Weapon = CombatComponent->GetMainWeapon();
			if (::IsValid(Weapon))
			{
				// 새 타격 구간 시작과 함께 이전 타격 기록 초기화
				Weapon->GetCollision()->TurnOnCollision();
			}
		}
	}
}

void UAnimNotifyState_SLWeaponCollision::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, 
	const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyEnd(MeshComp, Animation, EventReference);

	// 종료 시점에 등록된 주 무기의 타격 판정 중단
	if (const AActor* OwnerActor = MeshComp->GetOwner())
	{
		if (const USLCombatComponent* CombatComponent = OwnerActor->GetComponentByClass<USLCombatComponent>())
		{
			const ASLWeapon* Weapon = CombatComponent->GetMainWeapon();
			if (::IsValid(Weapon))
			{
				Weapon->GetCollision()->TurnOffCollision();
			}
		}
	}
}
