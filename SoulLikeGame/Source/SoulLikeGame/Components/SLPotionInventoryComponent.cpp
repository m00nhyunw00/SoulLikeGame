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
		
		// 회복·수량 차감 후 HUD에 남은 포션 수량 전달
		BroadcastPotionUpdate();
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

void USLPotionInventoryComponent::SetPotionQuantity(int32 InQuantity)
{
	PotionQuantity = InQuantity;
	BroadcastPotionUpdate();
}

void USLPotionInventoryComponent::BroadcastPotionUpdate() const
{
	if (OnUpdatePotionAmount.IsBound())
	{
		OnUpdatePotionAmount.Broadcast(PotionQuantity);
	}
}
