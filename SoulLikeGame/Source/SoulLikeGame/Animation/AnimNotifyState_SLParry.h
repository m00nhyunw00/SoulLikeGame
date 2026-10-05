#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotifyState.h"
#include "AnimNotifyState_SLParry.generated.h"

/** 애니메이션 구간의 시작·종료에 맞춰 패링 판정 상태를 전환하는 NotifyState */
UCLASS(meta=(DisplayName = "Parry State"))
class SOULLIKEGAME_API UAnimNotifyState_SLParry : public UAnimNotifyState
{
	GENERATED_BODY()
	
public:
	virtual void NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference) override;
	virtual void NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
};
