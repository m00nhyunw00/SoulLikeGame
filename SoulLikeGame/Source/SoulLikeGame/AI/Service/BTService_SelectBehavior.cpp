#include "AI/Service/BTService_SelectBehavior.h"

#include "AIController.h"
#include "SLGameplayTags.h"
#include "BehaviorTree/BlackboardComponent.h"
#include "Character/SLEnemy.h"
#include "Components/SLStateComponent.h"

UBTService_SelectBehavior::UBTService_SelectBehavior()
{
	// 각 적이 자기 서비스와 ControlledEnemy를 소유
	// bCreateNodeInstance = true;
	
	// 오버라이드한 활성화·Tick 콜백에 맞춰 알림 플래그 설정
	INIT_SERVICE_NODE_NOTIFY_FLAGS();	
}

void UBTService_SelectBehavior::OnBecomeRelevant(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory)
{
	Super::OnBecomeRelevant(OwnerComp, NodeMemory);
}

void UBTService_SelectBehavior::TickNode(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory, float DeltaSeconds)
{
	Super::TickNode(OwnerComp, NodeMemory, DeltaSeconds);
	
	if (APawn* ControlledPawn = OwnerComp.GetAIOwner()->GetPawn())
	{
		if (ASLEnemy* ControlledEnemy = Cast<ASLEnemy>(ControlledPawn))
		{
			UpdateBehavior(OwnerComp.GetBlackboardComponent(), ControlledEnemy);
		}
	}
}

void UBTService_SelectBehavior::SetBehaviorKey(UBlackboardComponent* BlackboardComp, EAIBehavior Behavior) const
{
	// Enum 키의 저장 형식에 맞춰 행동 값을 uint8로 변환
	BlackboardComp->SetValueAsEnum(BehaviorKey.SelectedKeyName, static_cast<uint8>(Behavior));
}

void UBTService_SelectBehavior::UpdateBehavior(UBlackboardComponent* BlackboardComp, ASLEnemy* ControlledEnemy) const
{
	check(BlackboardComp);
	check(ControlledEnemy);
	
	const USLStateComponent* StateComponent = ControlledEnemy->GetComponentByClass<USLStateComponent>();
	check(StateComponent)
	
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Parried);
	CheckTags.AddTag(SLGameplayTags::Character_State_Stunned);
	
	// 패링 경직·피격 스턴 중에는 타깃 유무와 거리보다 스턴 행동 우선 선택
	if (StateComponent->IsCurrentStateEqualToAny(CheckTags))
	{
		SetBehaviorKey(BlackboardComp, EAIBehavior::Stunned);
	}
	else
	{
		AActor* TargetActor = Cast<AActor>(BlackboardComp->GetValueAsObject(TargetKey.SelectedKeyName));
        
        if (IsValid(TargetActor))
        {
        	const float Distance = TargetActor->GetDistanceTo(ControlledEnemy);
        	
        	// 공격 범위 이내는 근접 공격, 바깥은 접근 행동으로 선택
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
        	// 타깃이 없으면 현재 순찰 지점 유무로 순찰·대기 선택
        	if (ControlledEnemy->GetPatrolPoint() != nullptr)
        	{
        		SetBehaviorKey(BlackboardComp, EAIBehavior::Patrol);
        	}
        	else
        	{
        		SetBehaviorKey(BlackboardComp, EAIBehavior::Idle);
        	}
        }
	}
}
