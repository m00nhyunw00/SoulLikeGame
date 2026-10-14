#pragma once

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Blueprint/UserWidget.h"
#include "SLPlayerHUDWidget.generated.h"

class USLCombatComponent;
class USLEquipmentWidget;
class USLPotionWidget;
class USLStatBarWidget;

UCLASS()
class SOULLIKEGAME_API USLPlayerHUDWidget : public UUserWidget
{
	GENERATED_BODY()

protected:
	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLStatBarWidget* StaminaBarWidget;

	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLStatBarWidget* HealthBarWidget;

	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLPotionWidget* PotionWidget;

	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLEquipmentWidget* ShieldWidget;

	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLEquipmentWidget* WeaponWidget;

	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLEquipmentWidget* HelmetWidget;

	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLEquipmentWidget* ChestWidget;

	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLEquipmentWidget* PantsWidget;

	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLEquipmentWidget* GlovesWidget;

	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLEquipmentWidget* BootsWidget;

	// 장비 변경 알림을 구독한 컴포넌트
	UPROPERTY(Transient)
	TWeakObjectPtr<USLCombatComponent> BoundCombatComponent;

public:
	USLPlayerHUDWidget(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());

	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;

protected:
	void OnAttributeChanged(ESLAttributeType AttributeType, float InValue);
	void OnPotionQuantityChanged(int32 InAmount);

	void OnWeaponChanged();
	void OnArmourChanged();

	void UpdateArmourSlot(USLEquipmentWidget* SlotWidget, EArmourType ArmourType);
	void UnbindEquipmentDelegates();
};
