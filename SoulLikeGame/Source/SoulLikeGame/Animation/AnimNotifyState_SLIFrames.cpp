#include "Animation/AnimNotifyState_SLIFrames.h"

#include "Interfaces/SLCombatInterface.h"

void UAnimNotifyState_SLIFrames::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);
	
	AActor* OwneActor = MeshComp->GetOwner();
	if (!OwneActor)
	{
		return;
	}
	
	if (ISLCombatInterface* CombatInterface = Cast<ISLCombatInterface>(OwneActor))
	{
		CombatInterface->ToggleIFrames(true);
	}
}

void UAnimNotifyState_SLIFrames::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyEnd(MeshComp, Animation, EventReference);
	
	AActor* OwneActor = MeshComp->GetOwner();
	if (!OwneActor)
	{
		return;
	}
	
	if (ISLCombatInterface* CombatInterface = Cast<ISLCombatInterface>(OwneActor))
	{
		CombatInterface->ToggleIFrames(false);
	}
}
