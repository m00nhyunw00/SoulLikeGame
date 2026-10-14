#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "SLPlayerController.generated.h"

class USLPlayGuideWidget;
class USLCheckpointNotificationWidget;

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

	// 같은 맵에서 사용할 체크포인트 위치와 부활 연출 관리
	void SetRespawnCheckpoint(const FTransform& CheckpointTransform);
	void RequestRespawn();
	bool IsRespawning() const { return bRespawnInProgress; }

protected:
	virtual void SetupInputComponent() override;
	virtual void OnPossess(APawn* InPawn) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	// 디자이너에서 편집하는 플레이 방법 위젯
	UPROPERTY(EditDefaultsOnly, Category = "UI|Play Guide")
	TSoftClassPtr<USLPlayGuideWidget> PlayGuideWidgetClass;

	UPROPERTY(Transient)
	TObjectPtr<USLPlayGuideWidget> PlayGuideWidget;

	UPROPERTY(Transient)
	TObjectPtr<USLCheckpointNotificationWidget> CheckpointNotificationWidget;

	UPROPERTY(EditDefaultsOnly, Category = "Respawn", meta = (ClampMin = "0.1", Units = "s"))
	float RespawnFadeOutDuration = 2.f;

	UPROPERTY(EditDefaultsOnly, Category = "Respawn", meta = (ClampMin = "0.1", Units = "s"))
	float RespawnFadeInDuration = 1.5f;

	UPROPERTY(VisibleInstanceOnly, Category = "Respawn")
	FTransform RespawnTransform = FTransform::Identity;

	UPROPERTY(VisibleInstanceOnly, Category = "Respawn")
	bool bRespawnInProgress = false;

private:
	void RespawnPlayer();
	void FinishRespawn();
	bool bHasRespawnPoint = false;
	bool bHasActivatedCheckpoint = false;
	FTimerHandle RespawnTimer;
	FTimerHandle RespawnFadeInTimer;

	bool bPausedForPlayGuide = false;
	bool bPreviousMouseCursorVisible = false;
};
