#include "UI/SLCheckpointNotificationWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"

void USLCheckpointNotificationWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();

	// 전체 화면 캔버스의 정중앙에 문구 배치
	UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("NotificationRoot"));
	WidgetTree->RootWidget = Root;
	UTextBlock* Message = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("CheckpointMessage"));
	Message->SetText(NSLOCTEXT("Checkpoint", "Activated", "체크 포인트가 활성화되었습니다."));
	Message->SetJustification(ETextJustify::Center);
	Message->SetColorAndOpacity(FSlateColor(FLinearColor::White));
	Message->SetShadowOffset(FVector2D(2.f, 2.f));
	Message->SetShadowColorAndOpacity(FLinearColor::Black);
	FSlateFontInfo Font = Message->GetFont();
	Font.Size = 30;
	Font.OutlineSettings.OutlineSize = 2;
	Font.OutlineSettings.OutlineColor = FLinearColor::Black;
	Message->SetFont(Font);

	UCanvasPanelSlot* MessageSlot = Root->AddChildToCanvas(Message);
	MessageSlot->SetAnchors(FAnchors(0.5f, 0.5f));
	MessageSlot->SetAlignment(FVector2D(0.5f, 0.5f));
	MessageSlot->SetPosition(FVector2D::ZeroVector);
	MessageSlot->SetAutoSize(true);

	SetIsFocusable(false);
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

void USLCheckpointNotificationWidget::ShowNotification()
{
	ElapsedTime = 0.f;
	SetRenderOpacity(0.f);
	if (!IsInViewport())
	{
		AddToViewport(50);
	}
}

void USLCheckpointNotificationWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	ElapsedTime += InDeltaTime;

	const float FadeOutStart = FadeInDuration + HoldDuration;
	if (ElapsedTime >= FadeOutStart + FadeOutDuration)
	{
		SetRenderOpacity(0.f);
		RemoveFromParent();
		return;
	}

	const float Opacity = ElapsedTime < FadeInDuration ? ElapsedTime / FadeInDuration : 1.f - FMath::Max(0.f, ElapsedTime - FadeOutStart) / FadeOutDuration;
	SetRenderOpacity(FMath::Clamp(Opacity, 0.f, 1.f));
}
