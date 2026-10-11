#include "AI/Service/BTService_Strafe.h"

#include "AIController.h"
#include "NavigationSystem.h"
#include "BehaviorTree/BlackboardComponent.h"
#include "Blueprint/AIBlueprintHelperLibrary.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

UBTService_Strafe::UBTService_Strafe()
{
	// 재정의한 서비스 콜백에 맞춰 활성화·비활성화·Tick 알림 설정
	INIT_SERVICE_NODE_NOTIFY_FLAGS();
}

void UBTService_Strafe::OnBecomeRelevant(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory)
{
	Super::OnBecomeRelevant(OwnerComp, NodeMemory);
	
	AAIController* OwnerController = OwnerComp.GetAIOwner();
	if (!OwnerController)
	{
		return;
	}
	
	APawn* ControlledPawn = OwnerController->GetPawn();
	if (!ControlledPawn)
	{
		return;
	}
	
	const UBlackboardComponent* BlackboardComp = OwnerComp.GetBlackboardComponent();
	if (!BlackboardComp)
	{
		return;
	}
	
	if (AActor* TargetActor = Cast<AActor>(BlackboardComp->GetValueAsObject(TargetKey.SelectedKeyName)))
	{
		// 블랙보드의 대상 액터에 Gameplay 우선순위의 시선 고정
		OwnerController->SetFocus(TargetActor, EAIFocusPriority::Gameplay);
		
		if (const ACharacter* Character = Cast<ACharacter>(ControlledPawn))
		{
			if (UCharacterMovementComponent* MovementComp = Character->GetCharacterMovement())
			{
				// 이동 방향 대신 타깃을 향한 컨트롤러 회전 사용
				MovementComp->bUseControllerDesiredRotation = true;
				MovementComp->bOrientRotationToMovement = false;
			}
		}
	}
}

void UBTService_Strafe::OnCeaseRelevant(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory)
{
	Super::OnCeaseRelevant(OwnerComp, NodeMemory);
	
	AAIController* OwnerController = OwnerComp.GetAIOwner();
	if (!OwnerController)
	{
		return;
	}
	
	APawn* ControlledPawn = OwnerController->GetPawn();
	if (!ControlledPawn)
	{
		return;
	}
	
	// 시선 고정 해제
	OwnerController->ClearFocus(EAIFocusPriority::Gameplay);
	
	if (const ACharacter* Character = Cast<ACharacter>(ControlledPawn))
	{
		if (UCharacterMovementComponent* MovementComp = Character->GetCharacterMovement())
		{
			// 서비스 종료 후 이동 방향을 따르는 회전 방식으로 전환
			MovementComp->bUseControllerDesiredRotation = false;
			MovementComp->bOrientRotationToMovement = true;
		}
	}
}

void UBTService_Strafe::TickNode(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory, float DeltaSeconds)
{
	Super::TickNode(OwnerComp, NodeMemory, DeltaSeconds);
	
	AAIController* OwnerController = OwnerComp.GetAIOwner();
	if (!OwnerController)
	{
		return;
	}
	
	APawn* ControlledPawn = OwnerController->GetPawn();
	if (!ControlledPawn)
	{
		return;
	}
	
	// 타깃 위치가 아닌 AI의 현재 위치를 중심으로 이동 후보 탐색
	const FVector Origin = ControlledPawn->GetActorLocation();
	FNavLocation OutRandomPoint(Origin);
	
	if (const UNavigationSystemV1* NavSys = UNavigationSystemV1::GetNavigationSystem(ControlledPawn))
	{
		// 반경 내 내비게이션 지점 추출 성공 시 이동 요청
		if (NavSys->GetRandomPointInNavigableRadius(Origin, SearchRadius, OutRandomPoint))
		{
			UAIBlueprintHelperLibrary::SimpleMoveToLocation(OwnerController, OutRandomPoint.Location);
		}
	}
}
