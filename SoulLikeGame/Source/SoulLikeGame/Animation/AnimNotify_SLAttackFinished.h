#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "AnimNotify_SLAttackFinished.generated.h"

/**
 * 
 */
UCLASS(meta=(DisplayName = "Attack Finished"))
class SOULLIKEGAME_API UAnimNotify_SLAttackFinished : public UAnimNotify
{
	GENERATED_BODY()
	
protected:
	UPROPERTY(EditAnywhere)
	float ComboResetDelay = 1.f;
	
public:
	UAnimNotify_SLAttackFinished(const FObjectInitializer& Initializer = FObjectInitializer::Get());
	virtual void Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
};
