#include "AI/Service/BTService_SelectBehaviorBoss.h"

#include "BehaviorTree/BlackboardComponent.h"
#include "Character/SLEnemy.h"

void UBTService_SelectBehaviorBoss::UpdateBehavior(UBlackboardComponent* BlackboardComp, ASLEnemy* ControlledEnemy) const
{
	check(BlackboardComp)
	check(ControlledEnemy)
	
	AActor* TargetActor = Cast<AActor>(BlackboardComp->GetValueAsObject(TargetKey.SelectedKeyName));
	
	// 타겟이 있을 때
	if (IsValid(TargetActor))
	{
		const float Distance = TargetActor->GetDistanceTo(ControlledEnemy);
		
		// 공격 범위 안쪽이라면
		if (Distance <= AttackRangeDistance)
		{
			SetBehaviorKey(BlackboardComp, EAIBehavior::MeleeAttack);
		}
		else
		{
			SetBehaviorKey(BlackboardComp, EAIBehavior::Approach);
		}
	}
	else
	{
		SetBehaviorKey(BlackboardComp, EAIBehavior::Idle);
	}
}
