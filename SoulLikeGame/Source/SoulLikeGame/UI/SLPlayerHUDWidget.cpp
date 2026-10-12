#include "UI/SLPlayerHUDWidget.h"

#include "SLPotionWidget.h"
#include "SLStatBarWidget.h"
#include "Components/SLAttributeComponent.h"
#include "Components/SLCombatComponent.h"
#include "Components/SLPotionInventoryComponent.h"
#include "Equipments/SLShield.h"
#include "Equipments/SLWeapon.h"
#include "SLWeaponWidget.h"

USLPlayerHUDWidget::USLPlayerHUDWidget(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	
}

void USLPlayerHUDWidget::NativeConstruct()
{
	Super::NativeConstruct();
	
	// 소유 Pawn의 능력치·포션 인벤토리 변경 알림 구독
	if (APawn* OwningPawn = GetOwningPlayerPawn())
	{
		if (USLAttributeComponent* Attribute = OwningPawn->GetComponentByClass<USLAttributeComponent>())
		{
			// Attribute 변경 알림 구독
			Attribute->OnAttributeChanged.AddUObject(this, &ThisClass::OnAttributeChanged);
			// HUD 생성 직후 현재 스태미나, 체력 값으로 초기화
			Attribute->BroadcastAttributeChanged(ESLAttributeType::Stamina);
			Attribute->BroadcastAttributeChanged(ESLAttributeType::Health);
		}
		if (USLPotionInventoryComponent* PotionInventory = OwningPawn->GetComponentByClass<USLPotionInventoryComponent>())
		{
			// 포션 수량 변경 알림을 HUD 갱신 콜백에 연결
			PotionInventory->OnUpdatePotionAmount.AddUObject(this, &ThisClass::OnPotionQuantityChanged);
			// 구독 직후 현재 보유량으로 포션 수량 표시 초기화
			PotionInventory->BroadcastPotionUpdate();
		}
		
		if (USLCombatComponent* CombatComponent = OwningPawn->GetComponentByClass<USLCombatComponent>())
		{
			CombatComponent->OnChangedWeapon.AddUObject(this, &ThisClass::OnWeaponChanged);
			CombatComponent->OnChangedWeapon.Broadcast();
		}
	}
}

void USLPlayerHUDWidget::OnAttributeChanged(ESLAttributeType AttributeType, float InValue)
{
	// 변경된 Attribute에 대응하는 HUD 요소 선택
	switch (AttributeType)
	{
		case ESLAttributeType::Stamina:
			// 정규화된 스태미나 비율을 ProgressBar에 적용
			StaminaBarWidget->SetRatio(InValue);
			break;
		case ESLAttributeType::Health:
			HealthBarWidget->SetRatio(InValue);
			break;
	}
}

void USLPlayerHUDWidget::OnPotionQuantityChanged(int32 InAmount)
{
	if (PotionWidget)
	{
		PotionWidget->SetPotionQuantity(InAmount);
	}
}

void USLPlayerHUDWidget::OnWeaponChanged()
{
	if (const APawn* OwningPawn = GetOwningPlayerPawn())
	{
		if (const USLCombatComponent* CombatComponent = OwningPawn->GetComponentByClass<USLCombatComponent>())
		{
			UTexture2D* WeaponIconTexture = BlankIcon;
			UTexture2D* ShieldIconTexture = BlankIcon;
			
			// 무기의 아이콘 선택
			if (const ASLWeapon* MainWeapon = CombatComponent->GetMainWeapon())
			{
				if (MainWeapon->GetCombatType() != ECombatType::MeleeFists)
				{
					// 무기 아이콘
					WeaponIconTexture = MainWeapon->GetEquipmentIcon();
				}
			}
			
			// 방패 아이콘 선택
			if (const ASLShield* Shield = CombatComponent->GetShield())
			{
				ShieldIconTexture = Shield->GetEquipmentIcon();
			}
			
			// 무기 아이콘 적용
			if (::IsValid(WeaponWidget))
			{
				WeaponWidget->SetWeaponImage(WeaponIconTexture);
			}
			
			// 방패 아이콘 적용
			if (::IsValid(WeaponWidget))
			{
				ShieldWidget->SetWeaponImage(ShieldIconTexture);
			}
		}
	}
}
