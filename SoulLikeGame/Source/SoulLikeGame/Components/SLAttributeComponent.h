#pragma once

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Components/ActorComponent.h"
#include "Engine/Engine.h"
#include "Data/SLCombatStatRows.h"
#include "SLAttributeComponent.generated.h"

DECLARE_MULTICAST_DELEGATE_TwoParams(FDelegateOnAttributeChanged, ESLAttributeType, float);
DECLARE_MULTICAST_DELEGATE(FOnDeath);

/** 체력·스태미나 관리와 능력치 변경·사망 알림을 담당하는 ActorComponent */
// BlueprintSpawnableComponent: 블루프린트에서 추가 가능한 컴포넌트
UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SOULLIKEGAME_API USLAttributeComponent : public UActorComponent
{
	GENERATED_BODY()
	
public:
	// 능력치 종류와 표시 비율을 구독자에게 전달
	FDelegateOnAttributeChanged OnAttributeChanged;
	// 체력 소진 시 사망 처리 구독자에게 알림
	FOnDeath OnDeath;
	
protected:
	// 소유 캐릭터에 적용할 스태미나 데이터
	UPROPERTY(EditDefaultsOnly, Category = "Stamina | Data")
	FDataTableRowHandle StaminaStatData;

protected:
	// 현재 스태미나
	UPROPERTY(EditAnywhere, Category="Stamina")
	float BaseStamina = 100.f;
	
	// 스태미나 상한값
	UPROPERTY(EditAnywhere, Category="Stamina")
	float MaxStamina = 100.f;

	// 회복 타이머 호출 1회당 스태미나 회복량
	UPROPERTY(EditAnywhere, Category="Stamina")
	float StaminaRegenRate = 0.2f;
	
	// 현재 체력
	UPROPERTY(EditAnywhere, Category="Health")
	float BaseHealth = 100.f;

	// 체력 상한값
	UPROPERTY(EditAnywhere, Category="Health")
	float MaxHealth = 100.f;
	
	// 방어력
	UPROPERTY(EditAnywhere, Category="Defence")
	float DefenceStat = 0.f;
	
	// 중복 실행 방지와 타이머 해제에 사용할 핸들
	FTimerHandle StaminaRegenTimerHandle;

public:	
	USLAttributeComponent();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

public:
	FORCEINLINE float GetBaseStamina() const { return BaseStamina; }
	FORCEINLINE float GetMaxStamina() const { return MaxStamina; }
	FORCEINLINE float GetBaseHealth() const { return BaseHealth; }
	FORCEINLINE float GetMaxHealth() const { return MaxHealth; }
	
	// 방어구 장착·해제에 따른 방어력 합산·차감
	FORCEINLINE void IncreaseDefence(const float DefenseAmount)
	{
		DefenceStat += DefenseAmount;
		GEngine->AddOnScreenDebugMessage(0, 1.f, FColor::Black, FString::Printf(TEXT("Defence: %.1f"), DefenceStat));
	}
	FORCEINLINE void DecreaseDefence(const float DefenseAmount)
	{
		DefenceStat -= DefenseAmount;
		GEngine->AddOnScreenDebugMessage(0, 1.f, FColor::Black, FString::Printf(TEXT("Defence: %.1f"), DefenceStat));
	}
	
	// UI에 전달할 현재 스태미나, 체력 비율 계산
	FORCEINLINE float GetStaminaRatio() const { return BaseStamina / MaxStamina; }
	FORCEINLINE float GetHealthRatio() const { return BaseHealth / MaxHealth; }
	
	// 지정 비용을 지불할 수 있는지 확인
	bool CheckHasEnoughStamina(float StaminaCost) const;
	
	// 스태미나 차감 및 유효 범위 제한
	void DecreaseStamina(float StaminaCost);
	
	// 지연 시간을 적용한 스태미나 회복 타이머 제어
	void ToggleStaminaRegeneration(bool bEnable, float StartDelay = 2.f);
	
	// 지정 능력치의 비율을 변경 알림으로 전달
	void BroadcastAttributeChanged(ESLAttributeType InAttributeType) const;
	
	// 체력 차감 후 소진 여부에 따라 사망 알림과 상태 설정
	float TakeDamageAmount(float DamageAmount);
	
	// 외부 회복량 반영 및 체력 변경 알림
	void HealPlayer(float HealAmount);

	// 장비 방어력을 유지하고 체력·스태미나를 최대치로 복구
	void ResetForRespawn();

private:
	// 타이머 주기마다 실행할 스태미나 회복 처리
	void RegenerateStaminaHandler();
};
