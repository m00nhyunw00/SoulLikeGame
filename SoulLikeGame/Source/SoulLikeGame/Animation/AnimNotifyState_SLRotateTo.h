#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotifyState.h"
#include "AnimNotifyState_SLRotateTo.generated.h"

/**
 * 
 */
UCLASS(meta=(DisplayName = "Rotate To"))
class SOULLIKEGAME_API UAnimNotifyState_SLRotateTo : public UAnimNotifyState
{
	GENERATED_BODY()
	
	
public:
	virtual void NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference) override;
	virtual void NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
};
