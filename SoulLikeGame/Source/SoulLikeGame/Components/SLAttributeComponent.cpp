#include "Components/SLAttributeComponent.h"

#include "SLDefine.h"

USLAttributeComponent::USLAttributeComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void USLAttributeComponent::BeginPlay()
{
	Super::BeginPlay();
}

void USLAttributeComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
}

bool USLAttributeComponent::CheckHasEnoughStamina(float StaminaCost) const
{
	return BaseStamina >= StaminaCost;
}

void USLAttributeComponent::DecreaseStamina(float StaminaCost)
{
	// 0과 MaxStamina 사이로 결과 제한
	BaseStamina = FMath::Clamp(BaseStamina - StaminaCost, 0.f, MaxStamina);
	
	BroadcastAttributeChanged(ESLAttributeType::Stamina);
}

void USLAttributeComponent::ToggleStaminaRegeneration(bool bEnable, float StartDelay)
{
	if (bEnable)
	{
		// 이미 실행 중인 회복 타이머의 중복 등록 방지
		if (GetWorld()->GetTimerManager().IsTimerActive(StaminaRegenTimerHandle) == false)
		{
			// StartDelay 이후 0.1초 간격으로 회복 함수 반복 호출
			GetWorld()->GetTimerManager().SetTimer(StaminaRegenTimerHandle, this, &ThisClass::RegenerateStaminaHandler, 0.1f, true, StartDelay);
		}
	}
	else
	{
		// 질주 시작 또는 최대 스태미나 도달 시 회복 중단
		GetWorld()->GetTimerManager().ClearTimer(StaminaRegenTimerHandle);
	}
}

void USLAttributeComponent::BroadcastAttributeChanged(ESLAttributeType InAttributeType) const
{
	if (OnAttributeChanged.IsBound())
	{
		float Ratio = 0.f;
		switch (InAttributeType)
		{
		case ESLAttributeType::Stamina:
			Ratio = GetStaminaRatio();
			break;
		case ESLAttributeType::Health:
			break;
		}
		
		OnAttributeChanged.Broadcast(InAttributeType, Ratio);
	}
}

void USLAttributeComponent::RegenerateStaminaHandler()
{
	// 최대치를 넘지 않는 범위에서 스태미나 회복
	BaseStamina = FMath::Clamp(BaseStamina + StaminaRegenRate, 0.f, MaxStamina);
	
	BroadcastAttributeChanged(ESLAttributeType::Stamina);
	
	// 완전히 회복되면 반복 타이머 해제
	if (BaseStamina >= MaxStamina)
	{
		ToggleStaminaRegeneration(false);
	}
}
