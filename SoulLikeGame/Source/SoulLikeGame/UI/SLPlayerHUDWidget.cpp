#include "UI/SLPlayerHUDWidget.h"

#include "UI/SLEquipmentWidget.h"
#include "UI/SLPotionWidget.h"
#include "UI/SLStatBarWidget.h"
#include "Components/SLAttributeComponent.h"
#include "Components/SLCombatComponent.h"
#include "Components/SLPotionInventoryComponent.h"
#include "Equipments/SLArmour.h"
#include "Equipments/SLShield.h"
#include "Equipments/SLWeapon.h"
#include "GameFramework/Pawn.h"

USLPlayerHUDWidget::USLPlayerHUDWidget(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
}

void USLPlayerHUDWidget::NativeConstruct()
{
	Super::NativeConstruct();

	// 위젯 재사용 시 장비 알림 중복 구독 방지
	UnbindEquipmentDelegates();

	if (APawn* OwningPawn = GetOwningPlayerPawn())
	{
		if (USLAttributeComponent* Attribute = OwningPawn->GetComponentByClass<USLAttributeComponent>())
		{
			Attribute->OnAttributeChanged.AddUObject(this, &ThisClass::OnAttributeChanged);
			Attribute->BroadcastAttributeChanged(ESLAttributeType::Stamina);
			Attribute->BroadcastAttributeChanged(ESLAttributeType::Health);
		}

		if (USLPotionInventoryComponent* PotionInventory = OwningPawn->GetComponentByClass<USLPotionInventoryComponent>())
		{
			PotionInventory->OnUpdatePotionAmount.AddUObject(this, &ThisClass::OnPotionQuantityChanged);
			PotionInventory->BroadcastPotionUpdate();
		}

		if (USLCombatComponent* CombatComponent = OwningPawn->GetComponentByClass<USLCombatComponent>())
		{
			BoundCombatComponent = CombatComponent;

			CombatComponent->OnChangedWeapon.AddUObject(this, &ThisClass::OnWeaponChanged);
			CombatComponent->OnChangedArmour.AddUObject(this, &ThisClass::OnArmourChanged);
		}
	}

	// 현재 장비 또는 빈 슬롯 상태로 초기화
	OnWeaponChanged();
	OnArmourChanged();
}

void USLPlayerHUDWidget::NativeDestruct()
{
	UnbindEquipmentDelegates();

	Super::NativeDestruct();
}

void USLPlayerHUDWidget::UnbindEquipmentDelegates()
{
	if (USLCombatComponent* CombatComponent = BoundCombatComponent.Get())
	{
		CombatComponent->OnChangedWeapon.RemoveAll(this);
		CombatComponent->OnChangedArmour.RemoveAll(this);
	}

	BoundCombatComponent.Reset();
}

void USLPlayerHUDWidget::OnAttributeChanged(ESLAttributeType AttributeType, float InValue)
{
	switch (AttributeType)
	{
		case ESLAttributeType::Stamina:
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
	UTexture2D* WeaponIconTexture = nullptr;
	UTexture2D* ShieldIconTexture = nullptr;

	// 빈 슬롯의 기본 등급과 회색 테두리
	ESLEquipmentGrade WeaponGrade = ESLEquipmentGrade::Unspecified;
	ESLEquipmentGrade ShieldGrade = ESLEquipmentGrade::Unspecified;

	if (USLCombatComponent* CombatComponent = BoundCombatComponent.Get())
	{
		const ASLWeapon* MainWeapon = CombatComponent->GetMainWeapon();

		// 기존 주먹 상태의 빈 무기 슬롯 표시 유지
		if (IsValid(MainWeapon) && MainWeapon->GetCombatType() != ECombatType::MeleeFists)
		{
			if (UTexture2D* EquipmentIcon = MainWeapon->GetEquipmentIcon())
			{
				WeaponIconTexture = EquipmentIcon;
			}

			WeaponGrade = MainWeapon->GetGrade();
		}

		const ASLShield* Shield = CombatComponent->GetShield();

		if (IsValid(Shield))
		{
			if (UTexture2D* EquipmentIcon = Shield->GetEquipmentIcon())
			{
				ShieldIconTexture = EquipmentIcon;
			}

			ShieldGrade = Shield->GetGrade();
		}
	}

	if (IsValid(WeaponWidget))
	{
		WeaponWidget->SetEquipmentDisplay(WeaponIconTexture, WeaponGrade);
	}

	if (IsValid(ShieldWidget))
	{
		ShieldWidget->SetEquipmentDisplay(ShieldIconTexture, ShieldGrade);
	}
}

void USLPlayerHUDWidget::OnArmourChanged()
{
	UpdateArmourSlot(HelmetWidget, EArmourType::Helmet);
	UpdateArmourSlot(ChestWidget, EArmourType::Chest);
	UpdateArmourSlot(PantsWidget, EArmourType::Pants);
	UpdateArmourSlot(GlovesWidget, EArmourType::Gloves);
	UpdateArmourSlot(BootsWidget, EArmourType::Boots);
}

void USLPlayerHUDWidget::UpdateArmourSlot(USLEquipmentWidget* SlotWidget, EArmourType ArmourType)
{
	if (!IsValid(SlotWidget))
	{
		return;
	}

	UTexture2D* ArmourIconTexture = nullptr;
	ESLEquipmentGrade ArmourGrade = ESLEquipmentGrade::Unspecified;

	if (USLCombatComponent* CombatComponent = BoundCombatComponent.Get())
	{
		const ASLArmour* Armour = CombatComponent->GetArmour(ArmourType);

		if (IsValid(Armour))
		{
			if (UTexture2D* EquipmentIcon = Armour->GetEquipmentIcon())
			{
				ArmourIconTexture = EquipmentIcon;
			}

			ArmourGrade = Armour->GetGrade();
		}
	}

	SlotWidget->SetEquipmentDisplay(ArmourIconTexture, ArmourGrade);
}
