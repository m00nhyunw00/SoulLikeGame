#include "Player/SLPlayerController.h"

#include "Components/InputComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Character/SLCharacter.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "UI/SLPlayGuideWidget.h"
#include "UI/SLCheckpointNotificationWidget.h"
#include "UI/SLStartMenuWidget.h"
#include "GameModes/SLGameModeBase.h"

ASLPlayerController::ASLPlayerController()
{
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
}

bool ASLPlayerController::StartNormalPlay()
{
	ASLGameModeBase* GameMode = GetWorld()->GetAuthGameMode<ASLGameModeBase>();
	if (!bWaitingForGameStart || !GameMode) return false;
	bBossBattleMode = false;
	RespawnPotionQuantity = 3;
	GameMode->RestartPlayer(this);
	if (!IsValid(GetPawn()))
	{
		StartMenuWidget->ShowError(FText::FromString(TEXT("플레이어를 생성하지 못했습니다. PlayerStart를 확인해 주세요.")));
		return false;
	}
	CompleteGameStart();
	return true;
}

bool ASLPlayerController::StartBossBattle(ESLEquipmentGrade Grade, ECombatType WeaponType)
{
	ASLGameModeBase* GameMode = GetWorld()->GetAuthGameMode<ASLGameModeBase>();
	if (!bWaitingForGameStart || !GameMode) return false;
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
	GameMode->RestartPlayerAtTransform(this, BossSpawnTransform);
	if (!IsValid(GetPawn()))
	{
		bBossBattleMode = false;
		StartMenuWidget->ShowError(FText::FromString(TEXT("보스전 플레이어를 생성하지 못했습니다.")));
		return false;
	}
	// 보스전에서는 정문 앞 시작 위치를 고정 부활 지점으로 사용
	RespawnTransform = FTransform(GetPawn()->GetActorRotation(), GetPawn()->GetActorLocation());
	bHasRespawnPoint = true;
	CompleteGameStart();
	return true;
}

void ASLPlayerController::CompleteGameStart()
{
	bWaitingForGameStart = false;
	if (IsValid(StartMenuWidget)) StartMenuWidget->RemoveFromParent();
	StartMenuWidget = nullptr;
	bShowMouseCursor = false;
	SetInputMode(FInputModeGameOnly());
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
}

void ASLPlayerController::TogglePlayGuide()
{
	if (!IsLocalController() || bRespawnInProgress || bWaitingForGameStart)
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
	// 시작 메뉴 이후 스폰은 BeginPlay보다 Possess가 늦으므로 Pawn 지정 후 HUD 연결
	if (ASLCharacter* PlayerCharacter = Cast<ASLCharacter>(InPawn)) PlayerCharacter->CreatePlayerHUD();
	if (!bHasRespawnPoint && IsValid(InPawn))
	{
		// 체크포인트에 도달하기 전에는 최초 시작 위치 사용
		RespawnTransform = FTransform(InPawn->GetActorRotation(), InPawn->GetActorLocation());
		bHasRespawnPoint = true;
	}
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
