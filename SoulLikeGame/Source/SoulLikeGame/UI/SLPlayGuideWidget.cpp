#include "UI/SLPlayGuideWidget.h"

#include "Components/Button.h"
#include "InputCoreTypes.h"
#include "Player/SLPlayerController.h"

USLPlayGuideWidget::USLPlayGuideWidget(const FObjectInitializer& ObjectInitializer) : Super(ObjectInitializer)
{
	SetIsFocusable(true);
}

void USLPlayGuideWidget::NativeConstruct()
{
	Super::NativeConstruct();
	CloseButton->OnClicked.AddUniqueDynamic(this, &ThisClass::CloseGuide);
}

void USLPlayGuideWidget::NativeDestruct()
{
	CloseButton->OnClicked.RemoveDynamic(this, &ThisClass::CloseGuide);
	Super::NativeDestruct();
}

FReply USLPlayGuideWidget::NativeOnPreviewKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (InKeyEvent.GetKey() == EKeys::BackSpace)
	{
		if (!InKeyEvent.IsRepeat())
		{
			if (ASLPlayerController* Controller = Cast<ASLPlayerController>(GetOwningPlayer()))
			{
				Controller->ReturnToStartMenu();
			}
		}
		return FReply::Handled();
	}

	if (InKeyEvent.GetKey() == EKeys::I || InKeyEvent.GetKey() == EKeys::Escape)
	{
		if (!InKeyEvent.IsRepeat())
		{
			CloseGuide();
		}

		return FReply::Handled();
	}

	return Super::NativeOnPreviewKeyDown(InGeometry, InKeyEvent);
}

void USLPlayGuideWidget::CloseGuide()
{
	if (ASLPlayerController* Controller = Cast<ASLPlayerController>(GetOwningPlayer()))
	{
		Controller->ClosePlayGuide();
	}
}
