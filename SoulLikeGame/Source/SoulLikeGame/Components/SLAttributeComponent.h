#pragma once

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Components/ActorComponent.h"
// Unreal Header Tool 생성 코드. 항상 마지막 include로 유지
#include "SLAttributeComponent.generated.h"

DECLARE_MULTICAST_DELEGATE_TwoParams(FDelegateOnAttributeChanged, ESLAttributeType, float);

/** 캐릭터의 스태미나 수치와 소비를 관리하는 ActorComponent */
// BlueprintSpawnableComponent: 블루프린트에서 추가 가능한 컴포넌트
UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SOULLIKEGAME_API USLAttributeComponent : public UActorComponent
{
	GENERATED_BODY()
	
public:
	// 
	FDelegateOnAttributeChanged OnAttributeChanged;
	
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
	
	// 중복 실행 방지와 타이머 해제에 사용할 핸들
	FTimerHandle StaminaRegenTimerHandle;

public:	
	USLAttributeComponent();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

public:
	// FORCEINLINE: 호출부에 함수 본문을 삽입하도록 컴파일러에 요청
	FORCEINLINE float GetBaseStamina() const { return BaseStamina; }
	FORCEINLINE float GetMaxStamina() const { return MaxStamina; }
	
	FORCEINLINE float GetStaminaRatio() const { return BaseStamina / MaxStamina; }
	
	// 지정 비용을 지불할 수 있는지 확인
	bool CheckHasEnoughStamina(float StaminaCost) const;
	
	// 스태미나 차감 및 유효 범위 제한
	void DecreaseStamina(float StaminaCost);
	
	// 지연 시간을 적용한 스태미나 회복 타이머 제어
	void ToggleStaminaRegeneration(bool bEnable, float StartDelay = 2.f);
	
	// 
	void BroadcastAttributeChanged(ESLAttributeType InAttributeType) const;
	
private:
	// 타이머 주기마다 실행할 스태미나 회복 처리
	void RegenerateStaminaHandler();
};
