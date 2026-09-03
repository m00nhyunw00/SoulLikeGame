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
	
	if (APawn* OwningPawn = GetOwningPlayerPawn())
	{
		if (USLAttributeComponent* Attribute = OwningPawn->GetComponentByClass<USLAttributeComponent>())
		{
			Attribute->OnAttributeChanged.AddUObject(this, &ThisClass::OnAttributeChanged);
			Attribute->BroadcastAttributeChanged(ESLAttributeType::Stamina);
		}
	}
}

// TODO : HUD 위젯 생성 코드 작성
void USLPlayerHUDWidget::OnAttributeChanged(ESLAttributeType AttributeType, float InValue)
{
	switch (AttributeType)
	{
		case ESLAttributeType::Stamina:
			StaminaBarWidget->SetRatio(InValue);
			break;
		case ESLAttributeType::Health:
			break;
	}
}
