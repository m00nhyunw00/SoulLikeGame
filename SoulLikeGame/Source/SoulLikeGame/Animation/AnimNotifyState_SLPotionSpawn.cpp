#include "Animation/AnimNotifyState_SLPotionSpawn.h"

#include "Components/SLPotionInventoryComponent.h"

void UAnimNotifyState_SLPotionSpawn::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
                                                 float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);

	if (const AActor* OwnerActor = MeshComp->GetOwner())
	{
		if (USLPotionInventoryComponent* PotionInventory = OwnerActor->GetComponentByClass<USLPotionInventoryComponent>())
		{
			PotionInventory->SpawnPotion();
		}
	}
}

void UAnimNotifyState_SLPotionSpawn::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
	if (const AActor* OwnerActor = MeshComp->GetOwner())
	{
		if (USLPotionInventoryComponent* PotionInventory = OwnerActor->GetComponentByClass<USLPotionInventoryComponent>())
		{
			PotionInventory->DespawnPotion();
		}
	}

	Super::NotifyEnd(MeshComp, Animation, EventReference);
}
