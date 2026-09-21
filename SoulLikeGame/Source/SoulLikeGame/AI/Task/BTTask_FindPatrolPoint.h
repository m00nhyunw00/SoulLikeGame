#pragma once

#include "CoreMinimal.h"
#include "BehaviorTree/BTTaskNode.h"
#include "BTTask_FindPatrolPoint.generated.h"

/** 적의 순찰 목표 위치를 Blackboard에 기록하는 Behavior Tree 태스크 */
UCLASS()
class SOULLIKEGAME_API UBTTask_FindPatrolPoint : public UBTTaskNode
{
	GENERATED_BODY()
	
protected:
	// 순찰 목표의 월드 위치를 기록할 Vector 타입 Blackboard 키
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FBlackboardKeySelector BlackboardLocation;
	
public:
	virtual EBTNodeResult::Type ExecuteTask(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory) override;
};
