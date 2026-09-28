#include "AI/Decorator/BTDecorator_Chance.h"

bool UBTDecorator_Chance::CalculateRawConditionValue(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory) const
{
	return ChanceRate > FMath::RandRange(1, 100);
}
