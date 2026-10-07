#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "AnimNotify_SLSetMontagePlayRate.generated.h"

// 지정 시점부터 플레이어 공격 몽타주의 재생 속도를 변경하는 Notify
UCLASS(meta = (DisplayName = "Set Montage Play Rate"))
class SOULLIKEGAME_API UAnimNotify_SLSetMontagePlayRate : public UAnimNotify
{
	GENERATED_BODY()

protected:
	// Notify 이후 적용할 재생 배속
	UPROPERTY(EditAnywhere, Category = "Montage | Rate")
	float NewPlayRate = 1.3f;

public:
	virtual void Notify(USkeletalMeshComponent* MeshComp,UAnimSequenceBase* Animation,const FAnimNotifyEventReference& EventReference) override;
};
