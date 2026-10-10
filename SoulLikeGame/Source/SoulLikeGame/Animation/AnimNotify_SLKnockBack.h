#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "AnimNotify_SLKnockBack.generated.h"

// 지정 소켓을 중심으로 범위 데미지를 발생시키는 애니메이션 Notify
UCLASS(meta=(DisplayName="KnockBack Damage"))
class SOULLIKEGAME_API UAnimNotify_SLKnockBack : public UAnimNotify
{
	GENERATED_BODY()
	
protected:
	// 거리 감쇠 전 기준 피해량
	UPROPERTY(EditAnywhere)
	float BaseDamage = 10.f;
	
	// 범위 판정 중심으로 사용할 메시 소켓
	UPROPERTY(EditAnywhere)
	FName LocationSocketName;
	
	// 소켓 위치 기준 피해 반경
	UPROPERTY(EditAnywhere)
	float DamageRadius = 50.f;
	
	// 범위 판정 확인용 디버그 구 표시 여부
	UPROPERTY(EditAnywhere)
	bool bDrawDebug = false;
	
public:
	virtual void Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
};
