#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "SLPlayGuideWidget.generated.h"

class UButton;

// 플레이 방법 팝업의 닫기 입력 처리
UCLASS()
class SOULLIKEGAME_API USLPlayGuideWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	USLPlayGuideWidget(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());

protected:
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual FReply NativeOnPreviewKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> CloseButton;

private:
	UFUNCTION()
	void CloseGuide();
};
