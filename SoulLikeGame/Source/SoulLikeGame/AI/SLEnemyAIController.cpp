#include "AI/SLEnemyAIController.h"

#include "BehaviorTree/BlackboardComponent.h"
#include "BehaviorTree/BehaviorTreeComponent.h"
#include "Player/SLPlayerController.h"
#include "Character/SLCharacter.h"
#include "Character/SLEnemy.h"
#include "Components/SLCombatComponent.h"
#include "Components/SLRotationComponent.h"
#include "Equipments/SLWeapon.h"
#include "GameFramework/Character.h"
#include "Kismet/GameplayStatics.h"
#include "Perception/AIPerceptionComponent.h"

ASLEnemyAIController::ASLEnemyAIController()
{
	AIPerceptionComponent = CreateDefaultSubobject<UAIPerceptionComponent>("AIPerception");
}

void ASLEnemyAIController::StopUpdateTarget()
{
	// 반복 갱신을 먼저 중단해 감지 기록에 의한 타깃 재설정 방지
	GetWorld()->GetTimerManager().ClearTimer(TimerHandle);
	SetTarget(nullptr);
}

void ASLEnemyAIController::ResetForPlayerDeath(AActor* Player)
{
	TArray<AActor*> KnownActors;
	AIPerceptionComponent->GetKnownPerceivedActors(nullptr, KnownActors);
	const bool bWasEngaged = (Blackboard && Blackboard->GetValueAsObject(TEXT("Target")) == Player)
		|| KnownActors.Contains(Player);
	AIPerceptionComponent->ForgetAll();
	SetTarget(nullptr);
	ClearFocus(EAIFocusPriority::Gameplay);
	if (!bWasEngaged || !IsValid(ControlledEnemy) || !ControlledEnemy->CanBeTargeted()) return;

	StopMovement();
	UBehaviorTreeComponent* Tree = Cast<UBehaviorTreeComponent>(BrainComponent);
	if (Tree) Tree->StopTree(EBTStopMode::Forced);
	ControlledEnemy->ResetEncounter();
	if (Blackboard)
	{
		for (int32 Key = 0; Key < Blackboard->GetNumKeys(); ++Key)
		{
			Blackboard->ClearValue(static_cast<FBlackboard::FKey>(Key));
		}
		Blackboard->SetValueAsObject(TEXT("SelfActor"), ControlledEnemy);
	}
	RunBehaviorTree(BehaviorTreeAsset);
	if (const USLCombatComponent* Combat = ControlledEnemy->GetComponentByClass<USLCombatComponent>())
	{
		if (const ASLWeapon* Weapon = Combat->GetMainWeapon()) SetAttackDistance(Weapon->GetAttackDistance());
	}
}

void ASLEnemyAIController::SetAttackDistance(float InAttackDistance) const
{
	if (IsValid(Blackboard))
	{
		Blackboard->SetValueAsFloat(TEXT("AttackDistance"),FMath::Max(0.f, InAttackDistance));
	}
}

void ASLEnemyAIController::OnPossess(APawn* InPawn)
{
	Super::OnPossess(InPawn);
	
	ControlledEnemy = Cast<ASLEnemy>(InPawn);
	
	// 부모의 빙의 처리가 끝난 뒤 지정된 행동 트리 실행
	RunBehaviorTree(BehaviorTreeAsset);
	
	// 이미 무기가 장착된 적에 빙의한 경우 공격 거리 동기화
	if (IsValid(ControlledEnemy))
	{
		if (const USLCombatComponent* CombatComponent = ControlledEnemy->GetComponentByClass<USLCombatComponent>())
		{
			const ASLWeapon* Weapon = CombatComponent->GetMainWeapon();

			if (IsValid(Weapon))
			{
				SetAttackDistance(Weapon->GetAttackDistance());
			}
		}
	}
	
	// UpdateTarget 타이머 등록
	GetWorld()->GetTimerManager().SetTimer(TimerHandle, this, &ThisClass::UpdateTarget, 0.1f, true);
}

void ASLEnemyAIController::OnUnPossess()
{
	ControlledEnemy = nullptr;
	
	// 빙의 해제 시 주기적인 타깃 갱신 중단 및 Blackboard 타깃 해제
	StopUpdateTarget();

	Super::OnUnPossess();
}

void ASLEnemyAIController::UpdateTarget()
{
	if (!IsValid(ControlledEnemy) || !ControlledEnemy->CanBeTargeted()) return;
	const ASLPlayerController* PlayerController = Cast<ASLPlayerController>(UGameplayStatics::GetPlayerController(GetWorld(), 0));
	const ASLCharacter* Player = Cast<ASLCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0));
	if (!IsValid(Player) || Player->IsDeath() || (PlayerController && PlayerController->IsRespawning()))
	{
		// 사망·부활 연출 중 쌓인 감지 기록도 제거해 예전 위치 추적 방지
		AIPerceptionComponent->ForgetAll();
		SetTarget(nullptr);
		ClearFocus(EAIFocusPriority::Gameplay);
		ControlledEnemy->ToggleHealthBarVisibility(false);
		return;
	}
	// 감각 종류 제한 없이 과거에 감지하고 아직 잊지 않은 액터 수집
	TArray<AActor*> OutActors;
	AIPerceptionComponent->GetKnownPerceivedActors(nullptr, OutActors);
	
	// 첫 번째 플레이어를 기준으로 타깃과 적 체력바 표시 갱신
	ASLCharacter* PlayerCharacter = Cast<ASLCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0));

	if (OutActors.Contains(PlayerCharacter))
	{
		// 감지 기록이 남아 있어도 사망한 플레이어는 타깃에서 제외
		if (!PlayerCharacter->IsDeath())
		{
			SetTarget(PlayerCharacter);
			ControlledEnemy->ToggleHealthBarVisibility(true);
			// 보스 체력바 표시 등 적 종류별 타깃 감지 반응 호출
			ControlledEnemy->SeeTarget(PlayerCharacter);
		}
		else
		{
			SetTarget(nullptr);
			ControlledEnemy->ToggleHealthBarVisibility(false);
		}
	}
	else
	{
		SetTarget(nullptr);
		ControlledEnemy->ToggleHealthBarVisibility(false);
	}
}

void ASLEnemyAIController::SetTarget(AActor* NewTarget) const
{
	// 행동 트리와 회전 컴포넌트가 같은 대상을 추적하도록 동기화
	if (IsValid(Blackboard))
	{
		Blackboard->SetValueAsObject(FName("Target"), NewTarget);
	}
	
	// 빙의 해제로 적 참조가 사라진 경우 회전 컴포넌트 접근 제외
	if (IsValid(ControlledEnemy))
	{
		if (USLRotationComponent* RotationComponent = ControlledEnemy->GetComponentByClass<USLRotationComponent>())
		{
			RotationComponent->SetTargetActor(NewTarget);
		}
	}
}
