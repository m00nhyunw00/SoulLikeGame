#include "Player/SLPlayerController.h"

#include "Components/InputComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Character/SLCharacter.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "UI/SLPlayGuideWidget.h"
#include "UI/SLCheckpointNotificationWidget.h"
#include "UI/SLStartMenuWidget.h"
#include "UI/SLMenuTransitionSubsystem.h"
#include "GameModes/SLGameModeBase.h"
#include "AI/SLEnemyAIController.h"
#include "ContentStreaming.h"
#include "Engine/GameViewportClient.h"
#include "Engine/GameInstance.h"
#include "Engine/LevelStreaming.h"
#include "EngineUtils.h"
#include "HAL/PlatformTime.h"
#include "Styling/CoreStyle.h"
#include "UObject/UObjectGlobals.h"
#include "Widgets/Layout/SBorder.h"

ASLPlayerController::ASLPlayerController()
{
	PrimaryActorTick.bTickEvenWhenPaused = true;
	bShouldPerformFullTickWhenPaused = true;
	PlayGuideWidgetClass = TSoftClassPtr<USLPlayGuideWidget>(FSoftObjectPath(TEXT("/Game/_Game/UI/WBP_PlayGuide.WBP_PlayGuide_C")));
}

void ASLPlayerController::BeginPlay()
{
	Super::BeginPlay();
	const ASLGameModeBase* GameMode = GetWorld()->GetAuthGameMode<ASLGameModeBase>();
	if (!IsLocalController() || !GameMode || !GameMode->ShouldShowStartMenu()) return;

	StartMenuWidget = CreateWidget<USLStartMenuWidget>(this, USLStartMenuWidget::StaticClass());
	if (!IsValid(StartMenuWidget)) return;
	bWaitingForGameStart = true;
	bPausedForStartMenu = !UGameplayStatics::IsGamePaused(this) && SetPause(true);
	StartMenuWidget->AddToViewport(200);
	bShowMouseCursor = true;
	FInputModeUIOnly InputMode;
	InputMode.SetWidgetToFocus(StartMenuWidget->TakeWidget());
	InputMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
	SetInputMode(InputMode);

	// 이전 맵의 검은 화면을 이어받아 시작 메뉴 위에서 페이드인
	if (USLMenuTransitionSubsystem* Transition = GetGameInstance()->GetSubsystem<USLMenuTransitionSubsystem>())
	{
		StartFade = Transition->TakeFade();
		if (StartFade.IsValid())
		{
			StartMenuWidget->SetIsEnabled(false);
			StartPhase = EStartPhase::MenuFadeIn;
			StartPhaseTime = FPlatformTime::Seconds();
		}
	}
}

bool ASLPlayerController::StartNormalPlay()
{
	ASLGameModeBase* GameMode = GetWorld()->GetAuthGameMode<ASLGameModeBase>();
	if (!bWaitingForGameStart || StartPhase != EStartPhase::None || !GameMode || !GetWorld()->GetGameViewport()) return false;
	bBossBattleMode = false;
	RespawnPotionQuantity = 3;
	CompleteGameStart();
	return true;
}

bool ASLPlayerController::StartBossBattle(ESLEquipmentGrade Grade, ECombatType WeaponType)
{
	ASLGameModeBase* GameMode = GetWorld()->GetAuthGameMode<ASLGameModeBase>();
	if (!bWaitingForGameStart || StartPhase != EStartPhase::None || !GameMode || !GetWorld()->GetGameViewport()) return false;
	FText Error;
	FTransform BossSpawnTransform;
	if (!GameMode->FindBossSpawnTransform(BossSpawnTransform))
	{
		StartMenuWidget->ShowError(FText::FromString(TEXT("현재 맵에 보스전 시작 위치가 없습니다.")));
		return false;
	}
	if (!GameMode->BuildBossLoadout(Grade, WeaponType, StartingLoadout, Error))
	{
		StartMenuWidget->ShowError(Error);
		return false;
	}
	bBossBattleMode = true;
	RespawnPotionQuantity = StartingLoadout.PotionQuantity;
	PendingBossSpawnTransform = BossSpawnTransform;
	CompleteGameStart();
	return true;
}

void ASLPlayerController::CompleteGameStart()
{
	// 메뉴 위에 덮는 페이드로 HUD까지 가리고 중복 시작 입력 차단
	StartMenuWidget->SetIsEnabled(false);
	bShowMouseCursor = false;
	SetIgnoreMoveInput(true);
	SetIgnoreLookInput(true);
	StartFade = SNew(SBorder)
		.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
		.BorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 0.f));
	GetWorld()->GetGameViewport()->AddViewportWidgetContent(StartFade.ToSharedRef(), 10000);
	StartPhase = EStartPhase::FadeOut;
	StartPhaseTime = FPlatformTime::Seconds();
}

void ASLPlayerController::SpawnStartingPlayer()
{
	ASLGameModeBase* GameMode = GetWorld()->GetAuthGameMode<ASLGameModeBase>();
	if (GameMode)
	{
		if (bBossBattleMode) GameMode->RestartPlayerAtTransform(this, PendingBossSpawnTransform);
		else GameMode->RestartPlayer(this);
	}
	if (!IsValid(GetPawn()))
	{
		bBossBattleMode = false;
		RemoveStartFade();
		StartPhase = EStartPhase::None;
		SetIgnoreMoveInput(false);
		SetIgnoreLookInput(false);
		bShowMouseCursor = true;
		StartMenuWidget->SetIsEnabled(true);
		StartMenuWidget->ShowError(FText::FromString(TEXT("플레이어를 생성하지 못했습니다. 시작 위치를 확인해 주세요.")));
		return;
	}
	GetPawn()->DisableInput(this);
	// Possess 과정에서 초기화된 입력 차단을 새 Pawn에 다시 적용
	SetIgnoreMoveInput(true);
	SetIgnoreLookInput(true);
	if (bBossBattleMode)
	{
		RespawnTransform = FTransform(GetPawn()->GetActorRotation(), GetPawn()->GetActorLocation());
		bHasRespawnPoint = true;
	}
	StartMenuWidget->RemoveFromParent();
	StartMenuWidget = nullptr;
	SetViewTarget(GetPawn());
	if (PlayerCameraManager) PlayerCameraManager->UpdateCamera(0.f);
	StartPhase = EStartPhase::Loading;
	StartPhaseTime = FPlatformTime::Seconds();
	StreamingReadyTime = 0.0;
	LastLoadingLogTime = StartPhaseTime;
	LastStreamingCheckTime = 0.0;
	PendingStreamingRequests = -1;
}

void ASLPlayerController::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (StartPhase == EStartPhase::None || !StartFade.IsValid()) return;
	const double Now = FPlatformTime::Seconds();
	const float Elapsed = static_cast<float>(Now - StartPhaseTime);
	if (StartPhase == EStartPhase::ReturnFadeOut)
	{
		StartFade->SetBorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, FMath::Clamp(Elapsed / StartFadeDuration, 0.f, 1.f)));
		if (Elapsed >= StartFadeDuration) ReloadForStartMenu();
	}
	else if (StartPhase == EStartPhase::MenuFadeIn)
	{
		StartFade->SetBorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 1.f - FMath::Clamp(Elapsed / StartFadeDuration, 0.f, 1.f)));
		if (Elapsed >= StartFadeDuration)
		{
			RemoveStartFade();
			StartPhase = EStartPhase::None;
			StartMenuWidget->SetIsEnabled(true);
			FInputModeUIOnly InputMode;
			InputMode.SetWidgetToFocus(StartMenuWidget->TakeWidget());
			InputMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
			SetInputMode(InputMode);
		}
	}
	else if (StartPhase == EStartPhase::FadeOut)
	{
		StartFade->SetBorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, FMath::Clamp(Elapsed / StartFadeDuration, 0.f, 1.f)));
		if (Elapsed >= StartFadeDuration) SpawnStartingPlayer();
	}
	else if (StartPhase == EStartPhase::Loading)
	{
		// 월드는 일시정지한 채 실제 플레이 카메라 기준으로 텍스처 스트리밍 진행
		auto& Streaming = IStreamingManager::Get();
		FVector ViewLocation;
		FRotator ViewRotation;
		GetPlayerViewPoint(ViewLocation, ViewRotation);
		int32 Width = 0, Height = 0;
		GetViewportSize(Width, Height);
		const float ScreenSize = FMath::Max(Width, 1);
		const float FOV = PlayerCameraManager ? PlayerCameraManager->GetFOVAngle() : 90.f;
		Streaming.AddViewInformation(ViewLocation, ScreenSize, ScreenSize / FMath::Tan(FMath::DegreesToRadians(FOV * 0.5f)), 1.f, false, 0.f, GetPawn(), GetWorld());
		bool bLevelsReady = !GetWorld()->IsVisibilityRequestPending();
		for (const ULevelStreaming* Level : GetWorld()->GetStreamingLevels())
		{
			if (Level && Level->IsStreamingStatePending()) bLevelsReady = false;
		}
		// 실제 카메라의 전체 요청 계산 후 미완료 I/O 확인; 검은 화면에서만 짧게 대기
		if (Elapsed >= MinimumLoadingDuration && Now - LastStreamingCheckTime >= 0.25)
		{
			PendingStreamingRequests = Streaming.StreamAllResources(0.005f);
			LastStreamingCheckTime = Now;
		}
		const bool bReady = Elapsed >= MinimumLoadingDuration && bLevelsReady
			&& !IsAsyncLoading() && PendingStreamingRequests == 0;
		if (Now - LastLoadingLogTime >= 5.0)
		{
			UE_LOG(LogTemp, Log, TEXT("Game start loading: requests=%d, levels=%d, async=%d"), PendingStreamingRequests, bLevelsReady, IsAsyncLoading());
			LastLoadingLogTime = Now;
		}
		if (!bReady) StreamingReadyTime = 0.0;
		else if (StreamingReadyTime == 0.0) StreamingReadyTime = Now;
		else if (Now - StreamingReadyTime >= 0.5)
		{
			StartPhase = EStartPhase::FadeIn;
			StartPhaseTime = Now;
		}
	}
	else if (StartPhase == EStartPhase::FadeIn)
	{
		StartFade->SetBorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 1.f - FMath::Clamp(Elapsed / StartFadeDuration, 0.f, 1.f)));
		if (Elapsed >= StartFadeDuration) FinishGameStart();
	}
}

void ASLPlayerController::RemoveStartFade()
{
	if (StartFade.IsValid() && GetWorld() && GetWorld()->GetGameViewport())
	{
		GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(StartFade.ToSharedRef());
	}
	StartFade.Reset();
}

void ASLPlayerController::FinishGameStart()
{
	RemoveStartFade();
	StartPhase = EStartPhase::None;
	bWaitingForGameStart = false;
	bShowMouseCursor = false;
	SetInputMode(FInputModeGameOnly());
	SetIgnoreMoveInput(false);
	SetIgnoreLookInput(false);
	if (GetPawn()) GetPawn()->EnableInput(this);
	if (bPausedForStartMenu)
	{
		SetPause(false);
		bPausedForStartMenu = false;
	}
}

void ASLPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	// 캐릭터의 이동·전투 매핑과 독립적인 가이드 단축키
	FInputKeyBinding& GuideBinding = InputComponent->BindKey(EKeys::I, IE_Pressed, this, &ThisClass::TogglePlayGuide);
	GuideBinding.bExecuteWhenPaused = true;
	FInputKeyBinding& ReturnBinding = InputComponent->BindKey(EKeys::BackSpace, IE_Pressed, this, &ThisClass::ReturnToStartMenu);
	ReturnBinding.bExecuteWhenPaused = true;
}

void ASLPlayerController::ReturnToStartMenu()
{
	if (!IsLocalController() || bWaitingForGameStart || bReturningToStartMenu || !GetWorld()->GetGameViewport()) return;
	bReturningToStartMenu = true;
	ClosePlayGuide();
	GetWorldTimerManager().ClearTimer(RespawnTimer);
	GetWorldTimerManager().ClearTimer(RespawnFadeInTimer);
	SetPause(true);
	SetIgnoreMoveInput(true);
	SetIgnoreLookInput(true);
	bShowMouseCursor = false;
	SetInputMode(FInputModeGameOnly());
	StartFade = SNew(SBorder)
		.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
		.BorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 0.f));
	GetWorld()->GetGameViewport()->AddViewportWidgetContent(StartFade.ToSharedRef(), 10000);
	StartPhase = EStartPhase::ReturnFadeOut;
	StartPhaseTime = FPlatformTime::Seconds();
}

void ASLPlayerController::ReloadForStartMenu()
{
	if (USLMenuTransitionSubsystem* Transition = GetGameInstance()->GetSubsystem<USLMenuTransitionSubsystem>())
	{
		Transition->HoldFade(StartFade, GetWorld()->GetGameViewport());
		StartFade.Reset();
	}
	StartPhase = EStartPhase::None;
	SetPause(false);
	// 맵 재진입으로 적·장비·아이템·체크포인트와 시작 메뉴 초기화
	const FName LevelName(*UGameplayStatics::GetCurrentLevelName(this, true));
	UGameplayStatics::OpenLevel(this, LevelName, true);
}

void ASLPlayerController::TogglePlayGuide()
{
	if (!IsLocalController() || bRespawnInProgress || bWaitingForGameStart || bReturningToStartMenu)
	{
		return;
	}

	if (IsValid(PlayGuideWidget))
	{
		ClosePlayGuide();
		return;
	}

	UClass* GuideClass = PlayGuideWidgetClass.LoadSynchronous();
	if (!GuideClass)
	{
		return;
	}

	PlayGuideWidget = CreateWidget<USLPlayGuideWidget>(this, GuideClass);
	if (!IsValid(PlayGuideWidget))
	{
		return;
	}

	bPreviousMouseCursorVisible = bShowMouseCursor;
	bPausedForPlayGuide = !UGameplayStatics::IsGamePaused(this) && SetPause(true);
	PlayGuideWidget->AddToViewport(100);
	bShowMouseCursor = true;

	// 가이드를 읽는 동안 게임 조작 차단 및 키보드 포커스 전달
	FInputModeUIOnly InputMode;
	InputMode.SetWidgetToFocus(PlayGuideWidget->TakeWidget());
	InputMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
	SetInputMode(InputMode);
}

void ASLPlayerController::ClosePlayGuide()
{
	if (!IsValid(PlayGuideWidget))
	{
		return;
	}

	PlayGuideWidget->RemoveFromParent();
	PlayGuideWidget = nullptr;
	bShowMouseCursor = bPreviousMouseCursorVisible;
	SetInputMode(FInputModeGameOnly());

	// 가이드가 요청한 일시정지만 해제
	if (bPausedForPlayGuide)
	{
		SetPause(false);
		bPausedForPlayGuide = false;
	}
}

void ASLPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	ClearAudioListenerAttenuationOverride();
	RemoveStartFade();
	if (IsValid(StartMenuWidget)) StartMenuWidget->RemoveFromParent();
	StartMenuWidget = nullptr;
	GetWorldTimerManager().ClearTimer(RespawnTimer);
	GetWorldTimerManager().ClearTimer(RespawnFadeInTimer);
	if (IsValid(CheckpointNotificationWidget))
	{
		CheckpointNotificationWidget->RemoveFromParent();
		CheckpointNotificationWidget = nullptr;
	}
	ClosePlayGuide();
	Super::EndPlay(EndPlayReason);
}

void ASLPlayerController::OnPossess(APawn* InPawn)
{
	Super::OnPossess(InPawn);
	// 거리별 음량은 캐릭터 위치를 따르고 소리 방향은 기본 카메라 기준 유지
	if (IsLocalController() && IsValid(InPawn))
	{
		SetAudioListenerAttenuationOverride(InPawn->GetRootComponent(), FVector::ZeroVector);
	}
	// 시작 메뉴 이후 스폰은 BeginPlay보다 Possess가 늦으므로 Pawn 지정 후 HUD 연결
	if (ASLCharacter* PlayerCharacter = Cast<ASLCharacter>(InPawn)) PlayerCharacter->CreatePlayerHUD();
	if (!bHasRespawnPoint && IsValid(InPawn))
	{
		// 체크포인트에 도달하기 전에는 최초 시작 위치 사용
		RespawnTransform = FTransform(InPawn->GetActorRotation(), InPawn->GetActorLocation());
		bHasRespawnPoint = true;
	}
}

void ASLPlayerController::OnUnPossess()
{
	ClearAudioListenerAttenuationOverride();
	Super::OnUnPossess();
}

void ASLPlayerController::SetRespawnCheckpoint(const FTransform& CheckpointTransform)
{
	if (bRespawnInProgress || bBossBattleMode || bWaitingForGameStart)
	{
		return;
	}
	const FTransform NewRespawnTransform(FRotator(0.f, CheckpointTransform.Rotator().Yaw, 0.f), CheckpointTransform.GetLocation());
	const bool bCheckpointChanged = !bHasActivatedCheckpoint || !RespawnTransform.Equals(NewRespawnTransform);
	RespawnTransform = NewRespawnTransform;
	bHasRespawnPoint = true;
	bHasActivatedCheckpoint = true;

	// 최초 활성화 또는 다른 체크포인트로 변경된 경우에만 알림
	if (bCheckpointChanged && IsLocalController())
	{
		if (!IsValid(CheckpointNotificationWidget))
		{
			CheckpointNotificationWidget = CreateWidget<USLCheckpointNotificationWidget>(this, USLCheckpointNotificationWidget::StaticClass());
		}
		if (IsValid(CheckpointNotificationWidget))
		{
			CheckpointNotificationWidget->ShowNotification();
		}
	}
}

void ASLPlayerController::RequestRespawn()
{
	ASLCharacter* PlayerCharacter = Cast<ASLCharacter>(GetPawn());
	if (bRespawnInProgress || !IsValid(PlayerCharacter))
	{
		return;
	}

	ClosePlayGuide();
	bRespawnInProgress = true;
	for (TActorIterator<ASLEnemyAIController> It(GetWorld()); It; ++It)
	{
		It->ResetForPlayerDeath(PlayerCharacter);
	}
	if (IsValid(CheckpointNotificationWidget))
	{
		CheckpointNotificationWidget->RemoveFromParent();
	}
	SetIgnoreMoveInput(true);
	SetIgnoreLookInput(true);
	PlayerCharacter->DisableInput(this);
	const float FadeDuration = FMath::Max(0.1f, RespawnFadeOutDuration);
	if (PlayerCameraManager)
	{
		PlayerCameraManager->StartCameraFade(0.f, 1.f, FadeDuration, FLinearColor::Black, false, true);
	}
	GetWorldTimerManager().SetTimer(RespawnTimer, this, &ThisClass::RespawnPlayer, FadeDuration, false);
}

void ASLPlayerController::RespawnPlayer()
{
	if (ASLCharacter* PlayerCharacter = Cast<ASLCharacter>(GetPawn()))
	{
		PlayerCharacter->RespawnAt(RespawnTransform, RespawnPotionQuantity);
		SetControlRotation(RespawnTransform.Rotator());
	}

	const float FadeDuration = FMath::Max(0.1f, RespawnFadeInDuration);
	if (PlayerCameraManager)
	{
		PlayerCameraManager->StartCameraFade(1.f, 0.f, FadeDuration, FLinearColor::Black, false, false);
	}
	GetWorldTimerManager().SetTimer(RespawnFadeInTimer, this, &ThisClass::FinishRespawn, FadeDuration, false);
}

void ASLPlayerController::FinishRespawn()
{
	bRespawnInProgress = false;
	SetIgnoreMoveInput(false);
	SetIgnoreLookInput(false);
	if (APawn* PlayerPawn = GetPawn())
	{
		PlayerPawn->EnableInput(this);
	}
}
