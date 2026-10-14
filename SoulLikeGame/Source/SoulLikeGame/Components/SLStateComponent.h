#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "SLGameplayTags.h"
#include "Components/ActorComponent.h"
// Unreal Header Tool 생성 코드. 항상 마지막 include로 유지
#include "SLStateComponent.generated.h"

/** 캐릭터의 현재 상태와 이동 입력 허용 여부를 관리하는 컴포넌트 */
UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SOULLIKEGAME_API USLStateComponent : public UActorComponent
{
	GENERATED_BODY()

protected:
	// false이면 캐릭터의 이동 입력을 차단
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "State")
	bool bMovementInputEnabled = true;

	// 공격, 회피 등 캐릭터의 현재 상태 태그
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "State")
	FGameplayTag CurrentState;

public:
	USLStateComponent();

protected:
	// 게임 시작 시 호출(현재는 부모 초기화만 실행)
	virtual void BeginPlay() override;

public:
	// 매 프레임 호출(현재는 부모 Tick만 실행)
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

public:
	// 현재 이동 입력 허용 여부 반환
	FORCEINLINE bool MovementInputEnabled() const { return bMovementInputEnabled; }

	// 입력을 즉시 차단하거나 Duration 후 다시 활성화
	void ToggleMovementInput(bool bEnabled, float Duration = 0.f);

protected:
	// 지연 완료 후 이동 입력과 상태를 복구하는 리플렉션 콜백
	UFUNCTION()
	void MovementInputEnableAction();

public:
	// 사망 이후 다른 상태로의 전환을 차단하는 상태 태그 설정
	FORCEINLINE void SetState(const FGameplayTag NewState)
	{
		if (CurrentState == SLGameplayTags::Character_State_Death)
		{
			return;
		}
		CurrentState = NewState;
	}
	FORCEINLINE FGameplayTag GetCurrentState() const { return CurrentState; }

	// 사망 상태를 제외한 현재 상태 태그 초기화
	void ClearState();

	// 부활 시에만 사망 상태와 이전 행동의 지연 콜백 해제
	void ResetForRespawn();

	// 컨테이너에 현재 상태와 정확히 같은 태그가 있는지 확인
	bool IsCurrentStateEqualToAny(const FGameplayTagContainer& TagsToCheck) const;
};
