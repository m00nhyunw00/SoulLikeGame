#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "SLPlayerController.generated.h"

class USLPlayGuideWidget;

// 플레이 방법 팝업과 입력 모드 관리
UCLASS()
class SOULLIKEGAME_API ASLPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	ASLPlayerController();

	UFUNCTION(BlueprintCallable, Category = "UI|Play Guide")
	void TogglePlayGuide();

	UFUNCTION(BlueprintCallable, Category = "UI|Play Guide")
	void ClosePlayGuide();

protected:
	virtual void SetupInputComponent() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	// 디자이너에서 편집하는 플레이 방법 위젯
	UPROPERTY(EditDefaultsOnly, Category = "UI|Play Guide")
	TSoftClassPtr<USLPlayGuideWidget> PlayGuideWidgetClass;

	UPROPERTY(Transient)
	TObjectPtr<USLPlayGuideWidget> PlayGuideWidget;

private:
	bool bPausedForPlayGuide = false;
	bool bPreviousMouseCursorVisible = false;
};
