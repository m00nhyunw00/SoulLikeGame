#include "Animation/AnimNotifyState_SLParry.h"

#include "Components/SLStateComponent.h"

void UAnimNotifyState_SLParry::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);
	
	// 피격 시 패링 판정에 사용할 소유 액터의 상태 설정
	if (const AActor* OwnerActor = MeshComp->GetOwner())
	{
		if (USLStateComponent* StateComponent = OwnerActor->GetComponentByClass<USLStateComponent>())
		{
			StateComponent->SetState(SLGameplayTags::Character_State_Parrying);
		}
	}
}

void UAnimNotifyState_SLParry::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyEnd(MeshComp, Animation, EventReference);
	
	// 판정 구간 종료 시 상태 초기화; 사망 상태 보호는 ClearState에서 처리
	if (const AActor* OwnerActor = MeshComp->GetOwner())
    {
    	if (USLStateComponent* StateComponent = OwnerActor->GetComponentByClass<USLStateComponent>())
    	{
    		StateComponent->ClearState();
    	}
    }
}
