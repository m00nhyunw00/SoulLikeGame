#include "AI/SLEnemyAIController.h"

#include "BehaviorTree/BlackboardComponent.h"
#include "Character/SLEnemy.h"
#include "Components/SLRotationComponent.h"
#include "GameFramework/Character.h"
#include "Kismet/GameplayStatics.h"
#include "Perception/AIPerceptionComponent.h"

ASLEnemyAIController::ASLEnemyAIController()
{
	AIPerceptionComponent = CreateDefaultSubobject<UAIPerceptionComponent>("AIPerception");
}

void ASLEnemyAIController::OnPossess(APawn* InPawn)
{
	Super::OnPossess(InPawn);
	
	ControlledEnemy = Cast<ASLEnemy>(InPawn);
	
	// 부모의 빙의 처리가 끝난 뒤 지정된 행동 트리 실행
	RunBehaviorTree(BehaviorTreeAsset);
	
	// UpdateTarget 타이머 등록
	GetWorld()->GetTimerManager().SetTimer(TimerHandle, this, &ThisClass::UpdateTarget, 0.1f, true);
}

void ASLEnemyAIController::OnUnPossess()
{
	ControlledEnemy = nullptr;
	
	// 빙의 해제 시 주기적인 타깃 갱신 중단
	GetWorld()->GetTimerManager().ClearTimer(TimerHandle);	
	Super::OnUnPossess();
}

void ASLEnemyAIController::UpdateTarget() const
{
	// 감각 종류 제한 없이 과거에 감지하고 아직 잊지 않은 액터 수집
	TArray<AActor*> OutActors;
	AIPerceptionComponent->GetKnownPerceivedActors(nullptr, OutActors);
	
	// 첫 번째 플레이어의 감지 목록 포함 여부로 타깃 지정·해제
	ACharacter* PlayerCharacter = UGameplayStatics::GetPlayerCharacter(GetWorld(), 0);

	if (OutActors.Contains(PlayerCharacter))
	{
		SetTarget(PlayerCharacter);
		ControlledEnemy->ToggleHealthBarVisibility(true);
	}
	else
	{
		SetTarget(nullptr);
		ControlledEnemy->ToggleHealthBarVisibility(false);
	}
}

void ASLEnemyAIController::SetTarget(AActor* NewTarget) const
{
	if (IsValid(Blackboard))
	{
		Blackboard->SetValueAsObject(FName("Target"), NewTarget);
	}
	
	if (USLRotationComponent* RotationComponent = ControlledEnemy->GetComponentByClass<USLRotationComponent>())
	{
		RotationComponent->SetTargetActor(NewTarget);
	}
}
