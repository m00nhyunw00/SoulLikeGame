#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "AnimNotify_SLKnockdownLanded.generated.h"

/**
 * 
 */
// 넉백으로 넘어짐 완료 시 회복 대기를 시작하는 Notify
UCLASS(meta=(DisplayName="Knockdown Landed"))
class SOULLIKEGAME_API UAnimNotify_SLKnockdownLanded : public UAnimNotify
{
	GENERATED_BODY()

public:
	virtual void Notify(USkeletalMeshComponent* MeshComp,UAnimSequenceBase* Animation,const FAnimNotifyEventReference& EventReference) override;
};