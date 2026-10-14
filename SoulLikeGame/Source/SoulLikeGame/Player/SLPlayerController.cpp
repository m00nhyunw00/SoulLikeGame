#include "Player/SLPlayerController.h"

#include "Components/InputComponent.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "UI/SLPlayGuideWidget.h"

ASLPlayerController::ASLPlayerController()
{
	PlayGuideWidgetClass = TSoftClassPtr<USLPlayGuideWidget>(FSoftObjectPath(TEXT("/Game/_Game/UI/WBP_PlayGuide.WBP_PlayGuide_C")));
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
	if (!IsLocalController())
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
	ClosePlayGuide();
	Super::EndPlay(EndPlayReason);
}
