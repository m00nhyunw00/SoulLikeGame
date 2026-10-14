#pragma once

#include "CoreMinimal.h"
#include "AIController.h"
#include "SLEnemyAIController.generated.h"

class ASLEnemy;
/** 적의 행동 트리 실행과 감지 정보 기반 플레이어 타깃 갱신을 담당하는 AI 컨트롤러 */
UCLASS()
class SOULLIKEGAME_API ASLEnemyAIController : public AAIController
{
	GENERATED_BODY()
	
protected:
	// 에디터에서 지정할 적 행동 트리 에셋
	UPROPERTY(EditAnywhere)
	UBehaviorTree* BehaviorTreeAsset;
	
	// AI가 주변 환경을 인식할 수 있도록 해주는 컴포넌트
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly)
	UAIPerceptionComponent* AIPerceptionComponent;
	
	// 빙의 중 실행하는 타깃 갱신 타이머 관리
	FTimerHandle TimerHandle;
	
	// 조종 중인 Enemy 객체
	UPROPERTY()
	ASLEnemy* ControlledEnemy;
	
public:
	ASLEnemyAIController();
	
public:
	// 사망·빙의 해제 시 타깃 갱신 중단 및 현재 타깃 해제
	void StopUpdateTarget();
	void ResetForPlayerDeath(AActor* Player);
	
	// 무기별 공격 거리를 Blackboard에 기록
	void SetAttackDistance(float InAttackDistance) const;

protected:
	virtual void OnPossess(APawn* InPawn) override;
	virtual void OnUnPossess() override;
	
protected:
	void UpdateTarget();
	// 행동 트리가 참조하는 Blackboard Target 키 갱신; nullptr 전달 시 타깃 해제
	void SetTarget(AActor* NewTarget) const;
};
