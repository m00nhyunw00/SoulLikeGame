#include "Components/SLAttributeComponent.h"

#include "SLDefine.h"
#include "SLGameplayTags.h"
#include "SLStateComponent.h"

USLAttributeComponent::USLAttributeComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void USLAttributeComponent::BeginPlay()
{
	// BP의 Attribute 컴포넌트에서 선택한 스태미나 데이터 조회
	const FSLStaminaStatRow* Row = StaminaStatData.GetRow<FSLStaminaStatRow>(TEXT("USLAttributeComponent::BeginPlay"));

	if (Row)
	{
		// 기존 기본값을 데이터 테이블 값으로 교체
		BaseStamina = Row->BaseStamina;
		MaxStamina = Row->MaxStamina;
		StaminaRegenRate = Row->StaminaRegenRate;
	}
	else
	{
		// 조회 실패 시 생성자·BP 기본값 유지
		UE_LOG(LogTemp, Warning, TEXT("%s: 스태미나 데이터 조회 실패. 기존 기본값 유지. RowName=%s"), *GetPathName(), *StaminaStatData.RowName.ToString());
	}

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
			Ratio = GetHealthRatio();
			break;
		}
		
		// HUD 등 구독자에게 능력치 종류와 비율 전달
		OnAttributeChanged.Broadcast(InAttributeType, Ratio);
	}
}

float USLAttributeComponent::TakeDamageAmount(float DamageAmount)
{
	// 피해량 대비 방어력이 높을수록 적용 피해량 감쇠
	const float MaxDamage = DamageAmount * (DamageAmount / (DamageAmount + DefenceStat));
	const float TotalDamage = FMath::Clamp(DamageAmount, 0, MaxDamage);
	
	GEngine->AddOnScreenDebugMessage(0, 1.f, FColor::Red, FString::Printf(TEXT("DamageAmount: %f, TotalDamage: %f"), DamageAmount, TotalDamage));
	
	// 체력 차감
	BaseHealth = FMath::Clamp(BaseHealth - TotalDamage, 0.f, MaxHealth);
	
	BroadcastAttributeChanged(ESLAttributeType::Health);
	
	if (BaseHealth <= 0.f)
	{
		// 구독 중인 캐릭터의 사망 처리 호출
		if (OnDeath.IsBound())
		{
			OnDeath.Broadcast();
		}
		
		// 사망 알림 처리 후 소유 액터의 상태를 사망으로 기록
		if (USLStateComponent* StateComp = GetOwner()->FindComponentByClass<USLStateComponent>())
		{
			StateComp->SetState(SLGameplayTags::Character_State_Death);
		}
	}
	
	return TotalDamage;
}

void USLAttributeComponent::HealPlayer(float HealAmount)
{
	// 회복 후 체력을 유효 범위로 제한하고 HUD 등에 현재 비율 전달
	BaseHealth = FMath::Clamp(BaseHealth + HealAmount, 0.f, MaxHealth);
	BroadcastAttributeChanged(ESLAttributeType::Health);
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

void USLAttributeComponent::ResetForRespawn()
{
	ToggleStaminaRegeneration(false);
	BaseHealth = MaxHealth;
	BaseStamina = MaxStamina;
	BroadcastAttributeChanged(ESLAttributeType::Health);
	BroadcastAttributeChanged(ESLAttributeType::Stamina);
}
