#include "Components/SLCombatComponent.h"

#include "Character/SLCharacter.h"
#include "Equipments/SLArmour.h"
#include "Equipments/SLShield.h"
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
		if (const AActor* OwnerActor = GetOwner())
		{
			SpawnPickupItem(OwnerActor,MainWeapon->GetClass());
			
			// 픽업으로 대체된 기존 장착 무기 제거
			MainWeapon->Destroy();
		}
	}
	
	// 이후 전투 처리에서 사용할 주 무기 참조 저장
	MainWeapon = NewWeapon;
	
	// 구독자가 새 주 무기를 조회할 수 있도록 참조 갱신 후 알림
	if (OnChangedWeapon.IsBound())
	{
		OnChangedWeapon.Broadcast();
	}
}

void USLCombatComponent::SetArmour(ASLArmour* NewArmour)
{
	if (!IsValid(NewArmour))
	{
		return;
	}

	const EArmourType ArmourType = NewArmour->GetArmourType();
	ASLArmour* EquippedArmourPart = GetArmour(ArmourType);

	if (EquippedArmourPart == NewArmour)
	{
		return;
	}

	// 기존 방어구 드랍 및 장착 해제
	if (IsValid(EquippedArmourPart))
	{
		if (const AActor* OwnerActor = GetOwner())
		{
			SpawnPickupItem(OwnerActor, EquippedArmourPart->GetClass());
		}

		EquippedArmourPart->UnequipItem();
		EquippedArmourPart->Destroy();
	}

	// 해당 부위의 방어구 등록 또는 교체
	ArmourMap.Add(ArmourType, NewArmour);

	// 등록 완료 후 HUD 갱신 알림
	OnChangedArmour.Broadcast();
}

void USLCombatComponent::SetShield(ASLShield* NewShield)
{
	// 기존 방패가 유효하면 월드의 픽업 아이템으로 전환
	if (::IsValid(Shield))
	{
		if (const AActor* OwnerActor = GetOwner())
		{
			SpawnPickupItem(OwnerActor,Shield->GetClass());
			
			// 픽업으로 대체된 기존 방패 제거
			Shield->Destroy();
		}
	}
	
	// 소켓 배치 갱신에 사용할 새 방패 참조 저장
	Shield = NewShield;
	
	// 방패 교체도 같은 무기 변경 델리게이트로 알림
	if (OnChangedWeapon.IsBound())
	{
		OnChangedWeapon.Broadcast();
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

void USLCombatComponent::SpawnPickupItem(const AActor* OwnerActor, const TSubclassOf<ASLEquipment>& NewEquipmentClass) const
{
	// OnConstruction 전에 장비 클래스를 전달하기 위한 지연 스폰
	ASLPickupItem* PickupItem = GetWorld()->SpawnActorDeferred<ASLPickupItem>(ASLPickupItem::StaticClass(), OwnerActor->GetActorTransform(), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
	if (!IsValid(PickupItem))
	{
		return;
	}

	PickupItem->SetItemClass(NewEquipmentClass);
	// 지정한 장비 클래스의 기본 메시로 픽업 외형 구성
	PickupItem->FinishSpawning(OwnerActor->GetActorTransform());
}

