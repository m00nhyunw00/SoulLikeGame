#include "UI/SLBossHealthBarWidget.h"
#include "SLStatBarWidget.h"
#include "Components/SLAttributeComponent.h"

void USLBossHealthBarWidget::Init(USLAttributeComponent* AttributeComponent)
{
	if (AttributeComponent)
	{
		// 능력치 변경 알림을 보스 체력바 갱신에 연결
		AttributeComponent->OnAttributeChanged.AddUObject(this, &ThisClass::OnAttributeChanged);
		// 구독 직후 현재 체력 비율을 전달해 피격 전에도 게이지 초기화
		AttributeComponent->BroadcastAttributeChanged(ESLAttributeType::Health);
	}
}

void USLBossHealthBarWidget::OnAttributeChanged(ESLAttributeType AttributeType, float InValue)
{
	// 스태미나 등 다른 능력치를 제외하고 체력 비율만 반영
	if (AttributeType == ESLAttributeType::Health)
	{
		HealthBarWidget->SetRatio(InValue);
	}
}
