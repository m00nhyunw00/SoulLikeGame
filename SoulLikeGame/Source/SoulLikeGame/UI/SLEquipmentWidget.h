#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Data/SLCombatStatRows.h"
#include "SLEquipmentWidget.generated.h"

class UBorder;
class UImage;
class UTexture2D;

UCLASS()
class SOULLIKEGAME_API USLEquipmentWidget : public UUserWidget
{
	GENERATED_BODY()

protected:
	// 장비 아이콘
	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	UImage* WeaponImage;

	// 장비 등급 표시용 테두리
	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	UBorder* GradeBorder;

	// HUD에서 슬롯마다 지정할 기본 아이콘
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment|Icon")
	UTexture2D* DefaultIcon = nullptr;

	virtual void NativePreConstruct() override;

public:
	void SetWeaponImage(UTexture2D* InTexture) const;
	void SetEquipmentDisplay(UTexture2D* InTexture, ESLEquipmentGrade InGrade) const;

private:
	static FLinearColor GetGradeColor(ESLEquipmentGrade InGrade);
};
