#include "Animation/AnimNotify_SLPotionDrink.h"

#include "Components/SLPotionInventoryComponent.h"

void UAnimNotify_SLPotionDrink::Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
	Super::Notify(MeshComp, Animation, EventReference);

	if (AActor* OwnerActor = MeshComp->GetOwner())
	{
		if (USLPotionInventoryComponent* PotionInventory = OwnerActor->GetComponentByClass<USLPotionInventoryComponent>())
		{
			PotionInventory->DrinkPotion();
		}
	}
}
