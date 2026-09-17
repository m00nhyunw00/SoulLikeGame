// Fill out your copyright notice in the Description page of Project Settings.


#include "Animation/AnimNotifyState_SLWeaponCollision.h"

#include "Components/SLCombatComponent.h"
#include "Equipments/SLWeapon.h"
#include "Interfaces/SLCombatInterface.h"

UAnimNotifyState_SLWeaponCollision::UAnimNotifyState_SLWeaponCollision(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
}

void UAnimNotifyState_SLWeaponCollision::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, 
	float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);

	// 전투 컴포넌트 직접 조회 대신 소유 액터의 인터페이스로 판정 시작 요청
	if (AActor* OwnerActor = MeshComp->GetOwner())
	{
		// if (const USLCombatComponent* CombatComponent = OwnerActor->GetComponentByClass<USLCombatComponent>())
		// {
		// 	const ASLWeapon* Weapon = CombatComponent->GetMainWeapon();
		// 	if (::IsValid(Weapon))
		// 	{
		// 		// 새 타격 구간 시작과 함께 이전 타격 기록 초기화
		// 		Weapon->GetCollision()->TurnOnCollision();
		// 	}
		// }
		
		if (ISLCombatInterface* CombatInterface = Cast<ISLCombatInterface>(OwnerActor))
		{
			CombatInterface->ActivateWeaponCollision(CollisionType);
		}
	}
}

void UAnimNotifyState_SLWeaponCollision::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, 
	const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyEnd(MeshComp, Animation, EventReference);

	// 구간 시작 때와 같은 판정 타입으로 소유 액터에 판정 종료 요청
	if (AActor* OwnerActor = MeshComp->GetOwner())
	{
		// if (const USLCombatComponent* CombatComponent = OwnerActor->GetComponentByClass<USLCombatComponent>())
		// {
		// 	const ASLWeapon* Weapon = CombatComponent->GetMainWeapon();
		// 	if (::IsValid(Weapon))
		// 	{
		// 		Weapon->GetCollision()->TurnOffCollision();
		// 	}
		// }
		
		if (ISLCombatInterface* CombatInterface = Cast<ISLCombatInterface>(OwnerActor))
		{
			CombatInterface->DeactivateWeaponCollision(CollisionType);
		}
	}
}
