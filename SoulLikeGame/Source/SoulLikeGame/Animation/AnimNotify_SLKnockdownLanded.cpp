#include "Animation/AnimNotify_SLKnockdownLanded.h"

#include "Character/SLCharacter.h"

void UAnimNotify_SLKnockdownLanded::Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
                                           const FAnimNotifyEventReference& EventReference)
{
	Super::Notify(MeshComp, Animation, EventReference);

	if (!MeshComp)
	{
		return;
	}

	if (ASLCharacter* Character = Cast<ASLCharacter>(MeshComp->GetOwner()))
	{
		Character->OnKnockdownLanded();
	}
}
