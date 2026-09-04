#include "Components/SLStateComponent.h"

#include "Kismet/KismetSystemLibrary.h"

USLStateComponent::USLStateComponent()
{
	// 컴포넌트의 TickComponent를 매 프레임 호출
	PrimaryComponentTick.bCanEverTick = true;
}

void USLStateComponent::BeginPlay()
{
	Super::BeginPlay();
}

void USLStateComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
}

void USLStateComponent::ToggleMovementInput(bool bEnabled, float Duration)
{
	if (bEnabled)
	{
		// Duration이 지나면 MovementInputEnableAction을 호출
		FLatentActionInfo LatentAction;
		LatentAction.CallbackTarget = this;
		LatentAction.ExecutionFunction = "MovementInputEnableAction";
		LatentAction.Linkage = 0;
		LatentAction.UUID = 0;

		// 같은 대상과 UUID로 다시 요청하면 기존 대기 시간을 재시작
		UKismetSystemLibrary::RetriggerableDelay(GetWorld(), Duration, LatentAction);
	}
	else
	{
		// 이동 입력 즉시 차단
		bMovementInputEnabled = false;
	}
}

void USLStateComponent::MovementInputEnableAction()
{
	// 이동 입력을 복구하고 구르기 등의 동작 상태 해제
	bMovementInputEnabled = true;
	ClearState();
}

void USLStateComponent::ClearState()
{
	// 어떤 동작도 수행하지 않는 기본 상태로 전환
	CurrentState = FGameplayTag::EmptyTag;
}

bool USLStateComponent::IsCurrentStateEqualToAny(const FGameplayTagContainer& TagsToCheck) const
{
	return TagsToCheck.HasTagExact(CurrentState);
}
