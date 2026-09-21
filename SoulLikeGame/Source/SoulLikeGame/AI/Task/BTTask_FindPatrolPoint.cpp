#include "AI/Task/BTTask_FindPatrolPoint.h"

#include "AIController.h"
#include "BehaviorTree/BlackboardComponent.h"
#include "Character/SLEnemy.h"
#include "Engine/TargetPoint.h"

EBTNodeResult::Type UBTTask_FindPatrolPoint::ExecuteTask(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory)
{
	APawn* ControlledPawn = OwnerComp.GetAIOwner()->GetPawn();
	if (!ControlledPawn)
	{
		return EBTNodeResult::Failed;
	}
	
	// 적 캐릭터에 등록된 순찰 경로 사용; 다른 Pawn 타입은 실패 처리
	if (ASLEnemy* Character = Cast<ASLEnemy>(ControlledPawn))
	{
		// TargetPoint의 Location을 Blackboard에 저장; 유효한 순찰 지점 등록 전제
		OwnerComp.GetBlackboardComponent()->SetValueAsVector(BlackboardLocation.SelectedKeyName, Character->GetPatrolPoint()->GetActorLocation());
		// 다음 실행에서 사용할 순찰 지점으로 인덱스 순환
		Character->IncrementPatrolPointIndex();
		return EBTNodeResult::Succeeded;
	}
	
	return EBTNodeResult::Failed;
}
