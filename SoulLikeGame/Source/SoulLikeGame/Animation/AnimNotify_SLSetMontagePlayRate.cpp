#include "Animation/AnimNotify_SLSetMontagePlayRate.h"

#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Character/SLCharacter.h"
#include "Components/SkeletalMeshComponent.h"

void UAnimNotify_SLSetMontagePlayRate::Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
	Super::Notify(MeshComp, Animation, EventReference);

	if (!IsValid(MeshComp))
	{
		return;
	}

	// 적과 공유하는 몽타주에서도 플레이어에게만 배속 적용
	if (!Cast<ASLCharacter>(MeshComp->GetOwner()))
	{
		return;
	}

	UAnimInstance* AnimInstance = MeshComp->GetAnimInstance();

	// 이 Notify가 배치된 몽타주만 변경 대상으로 지정
	UAnimMontage* Montage = Cast<UAnimMontage>(Animation);

	if (!AnimInstance || !Montage)
	{
		return;
	}

	// 에셋 원본 대신 현재 재생 중인 몽타주 인스턴스의 속도 변경
	AnimInstance->Montage_SetPlayRate(Montage,FMath::Max(0.1f, NewPlayRate));
}