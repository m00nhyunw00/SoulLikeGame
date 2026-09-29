#include "Components/SLCombatComponent.h"

#include "Character/SLCharacter.h"
#include "Equipments/SLArmour.h"
#include "Equipments/SLWeapon.h"
#include "Items/SLPickupItem.h"

USLCombatComponent::USLCombatComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}


void USLCombatComponent::BeginPlay()
{
	Super::BeginPlay();

	
}


void USLCombatComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

}

void USLCombatComponent::SetWeapon(ASLWeapon* NewWeapon)
{
	// 기존 주 무기가 유효하면 월드의 픽업 아이템으로 전환
	if (::IsValid(MainWeapon))
	{
		if (ASLCharacter* OwnerCharacter = Cast<ASLCharacter>(GetOwner()))
		{
			// OnConstruction 전에 장비 클래스를 주입하기 위한 지연 스폰
			ASLPickupItem* PickupItem = GetWorld()->SpawnActorDeferred<ASLPickupItem>(ASLPickupItem::StaticClass(), OwnerCharacter->GetActorTransform(), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
			// 기존 무기의 클래스로 픽업 구성; 개별 인스턴스 상태는 복사하지 않음
			PickupItem->SetEquipmentClass(MainWeapon->GetClass());
			// OnConstruction에서 장비 메시를 반영하고 스폰 완료
			PickupItem->FinishSpawning(GetOwner()->GetActorTransform());
			
			// 픽업으로 대체된 기존 장착 무기 제거
			MainWeapon->Destroy();
		}
	}
	
	// 이후 전투 처리에서 사용할 주 무기 참조 저장
	MainWeapon = NewWeapon;
}

void USLCombatComponent::SetArmour(ASLArmour* NewArmour)
{
	const EArmourType ArmourType = NewArmour->GetArmourType();
	
	// 이미 같은 부위에 장착된 방어구가 있으면 PickupItem으로 드랍함
	if (ASLArmour* EquippedArmourPart = GetArmour(ArmourType))
	{
		if (IsValid(EquippedArmourPart))
		{
			// 기존 방어구 클래스로 픽업 외형을 구성하기 위한 지연 스폰
			if (const AActor* OwnerActor = GetOwner())
			{
				ASLPickupItem* PickupItem = GetWorld()->SpawnActorDeferred<ASLPickupItem>(ASLPickupItem::StaticClass(), OwnerActor->GetActorTransform(), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
				PickupItem->SetEquipmentClass(EquippedArmourPart->GetClass());
				PickupItem->FinishSpawning(OwnerActor->GetActorTransform());
			}
			
			// 기존 방어구의 포즈 연동과 부착 해제 후 액터 제거
			EquippedArmourPart->UnequipItem();
			EquippedArmourPart->Destroy();
		}
		
		ArmourMap[ArmourType] = NewArmour;
	}
	else
	{
		ArmourMap.Add(ArmourType, NewArmour);
	}
}

void USLCombatComponent::SetCombatEnabled(const bool bEnabled)
{
	bCombatEnabled = bEnabled;
	// 전투 모드 값을 구독 중인 AnimInstance 등에 전달
	if (OnChangedCombat.IsBound())
	{
		OnChangedCombat.Broadcast(bCombatEnabled);
	}
}

