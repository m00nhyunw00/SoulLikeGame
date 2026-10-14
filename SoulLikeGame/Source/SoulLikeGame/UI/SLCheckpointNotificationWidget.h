#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "SLCheckpointNotificationWidget.generated.h"

// 체크포인트 활성화 문구의 표시 및 페이드 연출
UCLASS()
class SOULLIKEGAME_API USLCheckpointNotificationWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void ShowNotification();

protected:
	virtual void NativeOnInitialized() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	float ElapsedTime = 0.f;
	static constexpr float FadeInDuration = 0.5f;
	static constexpr float HoldDuration = 3.f;
	static constexpr float FadeOutDuration = 0.75f;
};
