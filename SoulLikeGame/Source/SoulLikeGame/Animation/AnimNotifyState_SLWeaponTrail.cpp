#include "Animation/AnimNotifyState_SLWeaponTrail.h"

#include "Components/SkeletalMeshComponent.h"
#include "Components/SLCombatComponent.h"
#include "Equipments/SLWeapon.h"
#include "GameFramework/Actor.h"

namespace
{
	// 애니메이션 소유 캐릭터의 현재 주 무기 조회
	ASLWeapon* FindTrailWeapon(USkeletalMeshComponent* MeshComp)
	{
		if (!IsValid(MeshComp))
		{
			return nullptr;
		}

		AActor* OwnerActor = MeshComp->GetOwner();
		if (!IsValid(OwnerActor))
		{
			return nullptr;
		}

		USLCombatComponent* CombatComponent = OwnerActor->GetComponentByClass<USLCombatComponent>();

		return IsValid(CombatComponent) ? CombatComponent->GetMainWeapon() : nullptr;
	}
}

void UAnimNotifyState_SLWeaponTrail::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);

	ASLWeapon* Weapon = FindTrailWeapon(MeshComp);
	if (IsValid(Weapon))
	{
		Weapon->BeginWeaponTrail();
	}
}

void UAnimNotifyState_SLWeaponTrail::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyEnd(MeshComp, Animation, EventReference);

	ASLWeapon* Weapon = FindTrailWeapon(MeshComp);
	if (IsValid(Weapon))
	{
		Weapon->EndWeaponTrail();
	}
}
