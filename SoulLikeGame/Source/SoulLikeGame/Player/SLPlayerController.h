#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "Data/SLCombatStatRows.h"
#include "Data/SLStartingLoadout.h"
#include "SLDefine.h"
#include "SLPlayerController.generated.h"

class USLPlayGuideWidget;
class USLCheckpointNotificationWidget;
class USLStartMenuWidget;
class SBorder;

// 플레이 방법 팝업과 입력 모드 관리
UCLASS()
class SOULLIKEGAME_API ASLPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	ASLPlayerController();

	UFUNCTION(BlueprintCallable, Category = "Game Start")
	bool StartNormalPlay();

	UFUNCTION(BlueprintCallable, Category = "Game Start")
	bool StartBossBattle(ESLEquipmentGrade Grade, ECombatType WeaponType);

	UFUNCTION(BlueprintCallable, Category = "Game Start")
	void ReturnToStartMenu();

	bool IsBossBattleMode() const { return bBossBattleMode; }
	const FSLStartingLoadout& GetStartingLoadout() const { return StartingLoadout; }

	UFUNCTION(BlueprintCallable, Category = "UI|Play Guide")
	void TogglePlayGuide();

	UFUNCTION(BlueprintCallable, Category = "UI|Play Guide")
	void ClosePlayGuide();

	// 같은 맵에서 사용할 체크포인트 위치와 부활 연출 관리
	void SetRespawnCheckpoint(const FTransform& CheckpointTransform);
	void RequestRespawn();
	bool IsRespawning() const { return bRespawnInProgress; }

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupInputComponent() override;
	virtual void OnPossess(APawn* InPawn) override;
	virtual void OnUnPossess() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	// 디자이너에서 편집하는 플레이 방법 위젯
	UPROPERTY(EditDefaultsOnly, Category = "UI|Play Guide")
	TSoftClassPtr<USLPlayGuideWidget> PlayGuideWidgetClass;

	UPROPERTY(Transient)
	TObjectPtr<USLPlayGuideWidget> PlayGuideWidget;

	UPROPERTY(Transient)
	TObjectPtr<USLCheckpointNotificationWidget> CheckpointNotificationWidget;

	UPROPERTY(Transient)
	TObjectPtr<USLStartMenuWidget> StartMenuWidget;

	UPROPERTY(Transient)
	FSLStartingLoadout StartingLoadout;

	UPROPERTY(EditDefaultsOnly, Category = "Respawn", meta = (ClampMin = "0.1", Units = "s"))
	float RespawnFadeOutDuration = 2.f;

	UPROPERTY(EditDefaultsOnly, Category = "Respawn", meta = (ClampMin = "0.1", Units = "s"))
	float RespawnFadeInDuration = 1.5f;

	UPROPERTY(VisibleInstanceOnly, Category = "Respawn")
	FTransform RespawnTransform = FTransform::Identity;

	UPROPERTY(VisibleInstanceOnly, Category = "Respawn")
	bool bRespawnInProgress = false;

private:
	void CompleteGameStart();
	void SpawnStartingPlayer();
	void FinishGameStart();
	void RemoveStartFade();
	void ReloadForStartMenu();
	enum class EStartPhase : uint8 { None, FadeOut, Loading, FadeIn, ReturnFadeOut, MenuFadeIn };
	EStartPhase StartPhase = EStartPhase::None;
	TSharedPtr<SBorder> StartFade;
	FTransform PendingBossSpawnTransform;
	double StartPhaseTime = 0.0;
	double StreamingReadyTime = 0.0;
	double LastLoadingLogTime = 0.0;
	double LastStreamingCheckTime = 0.0;
	int32 PendingStreamingRequests = -1;
	static constexpr float StartFadeDuration = 0.75f;
	static constexpr float MinimumLoadingDuration = 1.5f;
	bool bWaitingForGameStart = false;
	bool bPausedForStartMenu = false;
	bool bBossBattleMode = false;
	bool bReturningToStartMenu = false;
	int32 RespawnPotionQuantity = 3;
	void RespawnPlayer();
	void FinishRespawn();
	bool bHasRespawnPoint = false;
	bool bHasActivatedCheckpoint = false;
	FTimerHandle RespawnTimer;
	FTimerHandle RespawnFadeInTimer;

	bool bPausedForPlayGuide = false;
	bool bPreviousMouseCursorVisible = false;
};
