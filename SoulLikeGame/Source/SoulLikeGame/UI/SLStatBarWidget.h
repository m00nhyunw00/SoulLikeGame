#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "SLStatBarWidget.generated.h"

class UProgressBar;
/**
 * 
 */
UCLASS()
class SOULLIKEGAME_API USLStatBarWidget : public UUserWidget
{
	GENERATED_BODY()
	
	
protected:
	UPROPERTY(meta=(BindWidget),BlueprintReadWrite)
	UProgressBar* StatBar;
	
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="StatBar")
	FLinearColor FillColorAndOpacity = FLinearColor::Red;
	
public:
	USLStatBarWidget(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());
	
public:
	virtual void NativePreConstruct() override;
	
public:
	void SetRatio(float Ratio) const;
};
