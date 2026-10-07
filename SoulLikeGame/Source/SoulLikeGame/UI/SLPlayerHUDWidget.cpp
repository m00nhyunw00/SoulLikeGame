#include "UI/SLPlayerHUDWidget.h"

#include "SLPotionWidget.h"
#include "SLStatBarWidget.h"
#include "Components/SLAttributeComponent.h"
#include "Components/SLPotionInventoryComponent.h"

USLPlayerHUDWidget::USLPlayerHUDWidget(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	
}

void USLPlayerHUDWidget::NativeConstruct()
{
	Super::NativeConstruct();
	
	// 소유 Pawn의 능력치·포션 인벤토리 변경 알림 구독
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
		if (USLPotionInventoryComponent* PotionInventory = OwningPawn->GetComponentByClass<USLPotionInventoryComponent>())
		{
			// 포션 수량 변경 알림을 HUD 갱신 콜백에 연결
			PotionInventory->OnUpdatePotionAmount.AddUObject(this, &ThisClass::OnPotionQuantityChanged);
			// 구독 직후 현재 보유량으로 포션 수량 표시 초기화
			PotionInventory->BroadcastPotionUpdate();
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

void USLPlayerHUDWidget::OnPotionQuantityChanged(int32 InAmount)
{
	if (PotionWidget)
	{
		PotionWidget->SetPotionQuantity(InAmount);
	}
}
