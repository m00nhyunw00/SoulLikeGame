#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "AnimNotify_SLPotionDrink.generated.h"

/**
 *
 */
UCLASS(meta=(DisplayName = "Potion Drink"))
class SOULLIKEGAME_API UAnimNotify_SLPotionDrink : public UAnimNotify
{
	GENERATED_BODY()

public:
	virtual void Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
};
