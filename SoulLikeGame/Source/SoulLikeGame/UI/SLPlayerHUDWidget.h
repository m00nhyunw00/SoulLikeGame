#pragma once

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Blueprint/UserWidget.h"
#include "SLPlayerHUDWidget.generated.h"

/**
 * 
 */
UCLASS()
class SOULLIKEGAME_API USLPlayerHUDWidget : public UUserWidget
{
	GENERATED_BODY()
	
protected:
	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLStatBarWidget* StaminaBarWidget;
	
public:
	USLPlayerHUDWidget(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());

public:
		virtual void NativeConstruct() override;
	
protected:
	void OnAttributeChanged(ESLAttributeType AttributeType, float InValue);
};
