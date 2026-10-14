#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "SLMenuTransitionSubsystem.generated.h"

class SBorder;
class UGameViewportClient;

// 맵 재진입 중에도 유지하는 시작 화면 복귀 페이드
UCLASS()
class SOULLIKEGAME_API USLMenuTransitionSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	void HoldFade(const TSharedPtr<SBorder>& InFade, UGameViewportClient* InViewport);
	TSharedPtr<SBorder> TakeFade();
	virtual void Deinitialize() override;

private:
	TSharedPtr<SBorder> Fade;
	TWeakObjectPtr<UGameViewportClient> Viewport;
};
