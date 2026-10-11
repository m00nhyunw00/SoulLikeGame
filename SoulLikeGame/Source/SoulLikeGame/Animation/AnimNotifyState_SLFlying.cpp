#include "Animation/AnimNotifyState_SLFlying.h"

#include "GameFramework/CharacterMovementComponent.h"

void UAnimNotifyState_SLFlying::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);
	
	if (const AActor* OwnerActor = MeshComp->GetOwner())
	{
		if (UCharacterMovementComponent* MovementComp = OwnerActor->GetComponentByClass<UCharacterMovementComponent>())
		{
			MovementComp->SetMovementMode(MOVE_Flying);
		}
	}
}

void UAnimNotifyState_SLFlying::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyEnd(MeshComp, Animation, EventReference);
	
	if (const AActor* OwnerActor = MeshComp->GetOwner())
	{
		if (UCharacterMovementComponent* MovementComp = OwnerActor->GetComponentByClass<UCharacterMovementComponent>())
		{
			MovementComp->SetMovementMode(MOVE_Walking);
		}
	}
}
