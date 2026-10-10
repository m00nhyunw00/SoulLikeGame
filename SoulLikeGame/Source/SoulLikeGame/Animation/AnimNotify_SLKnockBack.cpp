#include "Animation/AnimNotify_SLKnockBack.h"

#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"

void UAnimNotify_SLKnockBack::Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
	Super::Notify(MeshComp, Animation, EventReference);
	
	// Notify 시점의 소켓 월드 위치를 범위 데미지 중심으로 사용
	const FVector OriginalLocation = MeshComp->GetSocketLocation(LocationSocketName);
	
	if (bDrawDebug)
	{
		UKismetSystemLibrary::DrawDebugSphere(MeshComp, OriginalLocation, DamageRadius, 12, FLinearColor::White, 2.f, 1.f);
	}
	
	// 피격 대상에 공격 주체로 전달할 소유 Pawn과 Controller 확인
	APawn* OwnerPawn = Cast<APawn>(MeshComp->GetOwner());
	
	if (!OwnerPawn)
	{
		return;
	}
	
	AController* OwnerController = OwnerPawn->GetController();
	
	if (!OwnerController)
	{
		return;
	}
	
	// 공격자 자신의 범위 피해 제외
	TArray<AActor*> IgnoreActors;
	IgnoreActors.Add(OwnerPawn);
	
	// Visibility 차폐와 거리 감쇠를 적용한 범위 피해 전달; 플레이어 TakeDamage에서 넉백 반응 선택
	UGameplayStatics::ApplyRadialDamage(OwnerPawn, BaseDamage, OriginalLocation, DamageRadius, nullptr, IgnoreActors, nullptr, OwnerController, false, ECC_Visibility);
}
