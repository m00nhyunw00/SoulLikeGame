#include "UI/SLPlayerHUDWidget.h"

#include "SLStatBarWidget.h"
#include "Components/SLAttributeComponent.h"

USLPlayerHUDWidget::USLPlayerHUDWidget(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	
}

void USLPlayerHUDWidget::NativeConstruct()
{
	Super::NativeConstruct();
	
	// 소유 Pawn의 AttributeComponent 탐색
	if (APawn* OwningPawn = GetOwningPlayerPawn())
	{
		if (USLAttributeComponent* Attribute = OwningPawn->GetComponentByClass<USLAttributeComponent>())
		{
			// Attribute 변경 알림 구독
			Attribute->OnAttributeChanged.AddUObject(this, &ThisClass::OnAttributeChanged);
			// HUD 생성 직후 현재 스태미나, 체력 값으로 초기화
			Attribute->BroadcastAttributeChanged(ESLAttributeType::Stamina);
			Attribute->BroadcastAttributeChanged(ESLAttributeType::Health);

		}
	}
}

void USLPlayerHUDWidget::OnAttributeChanged(ESLAttributeType AttributeType, float InValue)
{
	// 변경된 Attribute에 대응하는 HUD 요소 선택
	switch (AttributeType)
	{
		case ESLAttributeType::Stamina:
			// 정규화된 스태미나 비율을 ProgressBar에 적용
			StaminaBarWidget->SetRatio(InValue);
			break;
		case ESLAttributeType::Health:
			HealthBarWidget->SetRatio(InValue);
			break;
	}
}
