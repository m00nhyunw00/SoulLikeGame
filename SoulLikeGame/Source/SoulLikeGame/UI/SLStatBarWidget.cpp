#include "UI/SLStatBarWidget.h"

#include "Components/ProgressBar.h"

USLStatBarWidget::USLStatBarWidget(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	
}

void USLStatBarWidget::NativePreConstruct()
{
	Super::NativePreConstruct();
	
	// 에디터 미리보기와 런타임에 지정 색상 적용
	if (StatBar)
	{
		StatBar->SetFillColorAndOpacity(FillColorAndOpacity);
	}
}

void USLStatBarWidget::SetRatio(float Ratio) const
{
	if (StatBar)
	{
		// UProgressBar가 요구하는 정규화된 Percent 값 설정
		StatBar->SetPercent(Ratio);
	}
}
