#include "Components/SLPotionInventoryComponent.h"

#include "SLAttributeComponent.h"
#include "GameFramework/Character.h"
#include "Items/SLPotion.h"

USLPotionInventoryComponent::USLPotionInventoryComponent()
{
	PrimaryComponentTick.bCanEverTick = false;

}



void USLPotionInventoryComponent::DrinkPotion()
{
	if (PotionQuantity <= 0)
	{
		return;
	}

	// 체력을 회복할 능력치 컴포넌트가 있는 경우에만 포션 소비
	if (USLAttributeComponent* AttributeComp = GetOwner()->GetComponentByClass<USLAttributeComponent>())
	{
		PotionQuantity--;

		AttributeComp->HealPlayer(PotionHealAmount);
	}
}

void USLPotionInventoryComponent::SpawnPotion()
{
	PotionActor = GetWorld()->SpawnActor<ASLPotion>(PotionClass, GetOwner()->GetActorTransform());
	if (PotionActor)
	{
		if (const ACharacter* Character = Cast<ACharacter>(GetOwner()))
		{
			// 포션을 지정 소켓에 정렬해 캐릭터 애니메이션에 따라 이동
			PotionActor->AttachToComponent(Character->GetMesh(), FAttachmentTransformRules(EAttachmentRule::SnapToTarget, true), PotionSocketName);
		}
	}
}

void USLPotionInventoryComponent::DespawnPotion()
{
	if (IsValid(PotionActor))
	{
		PotionActor->Destroy();
	}
}

void USLPotionInventoryComponent::SetPotionQunatity(int32 InQuantity)
{
	PotionQuantity = InQuantity;
}
