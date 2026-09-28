#pragma once

#include "CoreMinimal.h"
#include "BehaviorTree/BTService.h"
#include "BTService_SelectBehavior.generated.h"

enum class EAIBehavior : uint8;
class ASLEnemy;
// 타깃 거리와 순찰 지점에 따른 행동 선택 결과를 Blackboard에 기록하는 서비스
UCLASS()
class SOULLIKEGAME_API UBTService_SelectBehavior : public UBTService
{
	GENERATED_BODY()
	
protected:
	UPROPERTY()
	ASLEnemy* ControlledEnemy;
	
	UPROPERTY(EditAnywhere)
	FBlackboardKeySelector TargetKey;
	
	// 하위 행동 분기의 조건 검사에 사용할 Enum 키
	UPROPERTY(EditAnywhere)
	FBlackboardKeySelector BehaviorKey;
	
	// 근접 공격과 접근 행동을 구분하는 거리 기준
	UPROPERTY(EditAnywhere)
	float AttackRangeDistance = 500.f;

public:
	UBTService_SelectBehavior();
	
protected:
	// 서비스 활성화 시 제어 중인 적 참조 캐싱
	virtual void OnBecomeRelevant(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory) override;
	// 서비스 실행 주기에 맞춘 행동 선택 갱신
	virtual void TickNode(UBehaviorTreeComponent& OwnerComp, uint8* NodeMemory, float DeltaSeconds) override;

private:
	void SetBehaviorKey(UBlackboardComponent* BlackboardComp, EAIBehavior Behavior) const;
	void UpdateBehavior(UBlackboardComponent* BlackboardComp) const;
};
