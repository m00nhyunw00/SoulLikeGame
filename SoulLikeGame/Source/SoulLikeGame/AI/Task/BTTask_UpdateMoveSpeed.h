#pragma once

#include "CoreMinimal.h"
#include "BehaviorTree/BTTaskNode.h"
#include "BTTask_UpdateMoveSpeed.generated.h"

/**
 * 
 */
UCLASS()
class SOULLIKEGAME_API UBTTask_UpdateMoveSpeed : public UBTTaskNode
{
	GENERATED_BODY()
	
public:
	virtual EBTNodeResult::Type ExecuteTask(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory) override;
	
protected:
	UPROPERTY(EditAnywhere, BlueprintReadWrite);
	float MaxWalkSpeed = 100.f;
};
