#include "AI/Task/BTTask_PerformAttack.h"

#include "AIController.h"
#include "Components/SLStateComponent.h"
#include "Interfaces/SLCombatInterface.h"

EBTNodeResult::Type UBTTask_PerformAttack::ExecuteTask(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory)
{
	APawn* ControlledPawn = OwnerComp.GetAIOwner()->GetPawn();
	
	if (!ControlledPawn)
	{
		return EBTNodeResult::Failed;
	}
	
	if (ISLCombatInterface* CombatInterface = Cast<ISLCombatInterface>(ControlledPawn))
	{
		FOnMontageEnded MontageEndedDelegate;
		
		// 현재 트리와 Pawn을 캡처해 상태와 태스크를 정리할 몽타주 종료 콜백 연결
		MontageEndedDelegate.BindLambda([this, &OwnerComp, ControlledPawn](UAnimMontage* Montage, bool bInterrupted)
		{
			UE_LOG(LogTemp, Log, TEXT("Execute MontageEndedDelegate"));
			
			if (::IsValid(&OwnerComp) == false)
			{
				return;
			}
			
			if (USLStateComponent* StateComponent = ControlledPawn->GetComponentByClass<USLStateComponent>())
			{
				// 공격 몽타주 종료·중단 시 패링 경직과 피격 스턴 상태 보존
				FGameplayTagContainer CheckTags;
				CheckTags.AddTag(SLGameplayTags::Character_State_Parried);
				CheckTags.AddTag(SLGameplayTags::Character_State_Stunned);
				
				if (StateComponent->IsCurrentStateEqualToAny(CheckTags) == false)
				{
					StateComponent->ClearState();
				}
			}
			
			// 몽타주 중단 여부와 관계없이 대기 중인 태스크를 성공으로 종료
			FinishLatentTask(OwnerComp, EBTNodeResult::Succeeded);
		});
		
		// 공격 시작 실패 시 종료 콜백 대기 없이 태스크 실패 처리
		if (!CombatInterface->PerformAttack(AttackTypeTag, MontageEndedDelegate))
		{
			return EBTNodeResult::Failed;
		}
		
		// 재생에 성공한 공격만 종료 콜백까지 실행 상태 유지
		return EBTNodeResult::InProgress;
	}
	
	return EBTNodeResult::Failed;
}
