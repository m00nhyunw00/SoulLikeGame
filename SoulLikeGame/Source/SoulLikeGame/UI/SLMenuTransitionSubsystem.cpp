#include "UI/SLMenuTransitionSubsystem.h"

#include "Engine/GameViewportClient.h"
#include "Widgets/Layout/SBorder.h"

void USLMenuTransitionSubsystem::HoldFade(const TSharedPtr<SBorder>& InFade, UGameViewportClient* InViewport)
{
	Fade = InFade;
	Viewport = InViewport;
}

TSharedPtr<SBorder> USLMenuTransitionSubsystem::TakeFade()
{
	TSharedPtr<SBorder> Result = Fade;
	Fade.Reset();
	Viewport.Reset();
	return Result;
}

void USLMenuTransitionSubsystem::Deinitialize()
{
	if (Fade.IsValid() && Viewport.IsValid())
	{
		Viewport->RemoveViewportWidgetContent(Fade.ToSharedRef());
	}
	Fade.Reset();
	Viewport.Reset();
	Super::Deinitialize();
}
