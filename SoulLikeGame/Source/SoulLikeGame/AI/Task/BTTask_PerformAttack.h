#pragma once

#include "CoreMinimal.h"
#include "BehaviorTree/BTTaskNode.h"
#include "BTTask_PerformAttack.generated.h"

/** 전투 인터페이스로 공격을 요청하고 몽타주 종료를 기다리는 Behavior Tree 태스크 */
UCLASS()
class SOULLIKEGAME_API UBTTask_PerformAttack : public UBTTaskNode
{
	GENERATED_BODY()
	
protected:
	// 전투 인터페이스에 전달할 공격 종류 태그
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FGameplayTag AttackTypeTag;
	
public:
	virtual EBTNodeResult::Type ExecuteTask(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory) override;
};
