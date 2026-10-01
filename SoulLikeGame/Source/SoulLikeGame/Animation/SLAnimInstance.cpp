#include "Animation/SLAnimInstance.h"

#include "KismetAnimationLibrary.h"
#include "Character/SLCharacter.h"
#include "Components/SLCombatComponent.h"
#include "Components/SLStateComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

USLAnimInstance::USLAnimInstance()
{
}

void USLAnimInstance::NativeInitializeAnimation()
{
	Super::NativeInitializeAnimation();
	
	// AnimInstance를 소유한 액터에서 캐릭터 참조 획득
	Character = Cast<ACharacter>(GetOwningActor());
	
	if (Character)
	{
		// 속도와 이동 상태 조회에 사용할 컴포넌트 캐싱
		MovementComponent = Character->GetCharacterMovement();
		
		// 전투 모드 갱신 알림을 이 AnimInstance의 콜백에 연결
		if (USLCombatComponent* CombatComponent = Character->GetComponentByClass<USLCombatComponent>())
		{
			CombatComponent->OnChangedCombat.AddUObject(this, &ThisClass::OnChangedCombat);
		}
	}
}

void USLAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
	Super::NativeUpdateAnimation(DeltaSeconds);
	
	if (Character == nullptr)
	{
		return;
	}
	
	if (MovementComponent == nullptr)
	{
		return;
	}
	
	// 월드 속도와 수평면 속력 계산
	Velocity = MovementComponent->Velocity;
	GroundSpeed = Velocity.Size2D();
	
	// 미세한 흔들림을 제외한 실제 이동 여부
	bShouldMove = GroundSpeed > 3.f && MovementComponent->GetCurrentAcceleration() != FVector::ZeroVector;
	
	// CharacterMovement의 공중 상태
	bIsFalling = MovementComponent->IsFalling();
	
	// 월드 속도를 캐릭터 회전 기준 이동 각도로 변환; 정면 0도, 오른쪽 +90도, 왼쪽 -90도
	Direction = UKismetAnimationLibrary::CalculateDirection(Velocity, Character->GetActorRotation());
}

void USLAnimInstance::AnimNotify_ResetMovementInput()
{
	// Notify를 재생한 캐릭터의 상태 컴포넌트에 복구 요청
	if (ASLCharacter* LocalCharacter = Cast<ASLCharacter>(GetOwningActor()))
	{
		LocalCharacter->GetStateComponent()->ToggleMovementInput(true);
	}
}

void USLAnimInstance::AnimNotify_ResetState()
{
	// 동작 종료 시 남아 있는 공격·구르기 등의 상태 태그 해제
	if (const ASLCharacter* LocalCharacter = Cast<ASLCharacter>(GetOwningActor()))
	{
		LocalCharacter->GetStateComponent()->ClearState();
	}
}

void USLAnimInstance::UpdateCombatMode(const ECombatType InCombatType)
{
	CombatType = InCombatType;
}

void USLAnimInstance::UpdateBlocking(bool InShouldBlocking)
{
	bShouldBlocking =  InShouldBlocking;
}

void USLAnimInstance::OnChangedCombat(const bool bInCombatEnabled)
{
	bCombatEnabled = bInCombatEnabled;
}
