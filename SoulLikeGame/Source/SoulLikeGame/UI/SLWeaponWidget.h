#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "SLWeaponWidget.generated.h"

class UImage;
/**
 * 
 */
UCLASS()
class SOULLIKEGAME_API USLWeaponWidget : public UUserWidget
{
	GENERATED_BODY()
	
protected:
	UPROPERTY(meta=(BindWidget), BlueprintReadWrite)
	UImage* WeaponImage;
	
public:
	void SetWeaponImage(UTexture2D* InTexture) const;
};
