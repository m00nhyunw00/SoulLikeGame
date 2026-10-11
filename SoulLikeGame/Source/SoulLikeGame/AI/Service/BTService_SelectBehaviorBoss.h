#pragma once

#include "CoreMinimal.h"
#include "AI/Service/BTService_SelectBehavior.h"
#include "BTService_SelectBehaviorBoss.generated.h"

/**
 * 
 */
UCLASS()
class SOULLIKEGAME_API UBTService_SelectBehaviorBoss : public UBTService_SelectBehavior
{
	GENERATED_BODY()
	
protected:
	// 스트레이프 상태 진입 기준 스태미나 
	UPROPERTY(EditAnywhere)
	float StaminaCheckValue = 40.f;
	
protected:
	virtual void UpdateBehavior(UBlackboardComponent* BlackboardComp, ASLEnemy* ControlledEnemy) const override;
};
