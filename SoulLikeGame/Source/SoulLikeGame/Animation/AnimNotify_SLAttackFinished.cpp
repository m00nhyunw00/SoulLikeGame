#include "Animation/AnimNotify_SLAttackFinished.h"

#include "Character/SLCharacter.h"

UAnimNotify_SLAttackFinished::UAnimNotify_SLAttackFinished(const FObjectInitializer& Initializer)
	: Super(Initializer)
{
}

void UAnimNotify_SLAttackFinished::Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
	const FAnimNotifyEventReference& EventReference)
{
	Super::Notify(MeshComp, Animation, EventReference);
	
	if (ASLCharacter* Character = Cast<ASLCharacter>(MeshComp->GetOwner()))
	{
		Character->AttackFinished(ComboResetDelay);
	}
}
