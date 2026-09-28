#include "Animation/AnimNotifyState_SLRotateTo.h"

#include "Components/SLRotationComponent.h"

void UAnimNotifyState_SLRotateTo::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
                                              float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);
	
	if (USLRotationComponent* RotationComponent = MeshComp->GetOwner()->GetComponentByClass<USLRotationComponent>())
	{
		RotationComponent->ToggleShouldRotate(true);
	}
}

void UAnimNotifyState_SLRotateTo::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
	const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyEnd(MeshComp, Animation, EventReference);
	
	if (USLRotationComponent* RotationComponent = MeshComp->GetOwner()->GetComponentByClass<USLRotationComponent>())
	{
		RotationComponent->ToggleShouldRotate(false);
	}
}
