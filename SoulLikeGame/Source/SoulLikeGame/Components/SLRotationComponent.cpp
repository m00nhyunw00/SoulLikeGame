#include "Components/SLRotationComponent.h"

#include "Kismet/KismetMathLibrary.h"

USLRotationComponent::USLRotationComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	
}

void USLRotationComponent::BeginPlay()
{
	Super::BeginPlay();
	
}

void USLRotationComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	
	if (!TargetActor)
	{
		return;
	}
	
	if (!bShouldRotate)
	{
		return;
	}
	
	// 높이 차이에 따른 기울기 없이 대상 방향의 Yaw만 즉시 적용
	const FRotator LookAtRotation = UKismetMathLibrary::FindLookAtRotation(GetOwner()->GetActorLocation(), TargetActor->GetActorLocation());
	GetOwner()->SetActorRotation(FRotator(0.f, LookAtRotation.Yaw, 0.f));
}

