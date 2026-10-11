#pragma once

#include "CoreMinimal.h"
#include "BehaviorTree/BTService.h"
#include "BTService_Strafe.generated.h"

// 타깃 주시 중 주변 임의 지점으로 이동을 요청하는 BT 서비스
UCLASS()
class SOULLIKEGAME_API UBTService_Strafe : public UBTService
{
	GENERATED_BODY()
	
protected:
	// 주시할 대상 액터를 조회할 블랙보드 키
	 UPROPERTY(EditAnywhere)
	FBlackboardKeySelector TargetKey;
	
	// AI의 현재 위치를 기준으로 이동 후보를 탐색할 반경
	UPROPERTY(EditAnywhere)
	float SearchRadius = 300.f;
	
public:
	UBTService_Strafe();
	
protected:
	virtual void OnBecomeRelevant(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory) override;
	
	virtual void OnCeaseRelevant(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory) override;
	
	virtual void TickNode(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory, float DeltaSeconds) override;
};
