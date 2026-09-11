#include "Components/SLTargetingComponent.h"

#include "Camera/CameraComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Interfaces/SLTargeting.h"
#include "Kismet/KismetMathLibrary.h"

USLTargetingComponent::USLTargetingComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}


void USLTargetingComponent::BeginPlay()
{
	Super::BeginPlay();
	
	Character = Cast<ACharacter>(GetOwner());
	if (Character)
	{
		Camera = Character->GetComponentByClass<UCameraComponent>();
	}
	
}

void USLTargetingComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	
	// LockOn 중이며 캐릭터와 대상이 유효한 경우에만 추적 갱신
	if (bIsLockOn == false)
	{
		return;
	}
	
	if (IsValid(Character) == false)
	{
		return;
	}
	
	if (IsValid(LockedTargetActor) == false)
	{
		return;
	}
	
	const float Distance = FVector::Distance(Character->GetActorLocation(), LockedTargetActor->GetActorLocation());
	
	if (ISLTargeting* Targeting = Cast<ISLTargeting>(LockedTargetActor))
	{
		// 대상이 사망 등으로 선택 불가 상태이거나 탐색 반경을 벗어나면 해제
		if (Targeting->CanBeTargeted() == false || Distance > TargetingRadius)
		{
			StopLockOn();
		}
		else
		{
			FaceLockOnActor();
		}
	}
}

void USLTargetingComponent::ToggleLockOn()
{
	if (bIsLockOn)
	{
		StopLockOn();
	}
	else
	{
		LockOnTarget();
	}
}

void USLTargetingComponent::SwitchingLockedOnActor(ESwitchingDirection InDirection)
{
	if (::IsValid(LockedTargetActor))
	{
		if (ISLTargeting* Targeting = Cast<ISLTargeting>(LockedTargetActor))
		{
			// 기존 대상에 선택 해제 알림
			Targeting->OnTargeted(false);
			
			// 주변 후보를 다시 수집하고 요청한 방향으로 선택
			TArray<AActor*> OutTargets;
			FindTargets(OutTargets);
			AActor* TargetActor = FindClosestTarget(OutTargets, InDirection);
			
			if (::IsValid(TargetActor))
			{
				if (ISLTargeting* NewTargeting = Cast<ISLTargeting>(TargetActor))
				{
					LockedTargetActor = TargetActor;
					NewTargeting->OnTargeted(true);
				}
			}
			else
			{
				// 대체 대상이 없으면 록온 종료
				StopLockOn();
			}
		}
	}
}

void USLTargetingComponent::FindTargets(TArray<AActor*>& OutTargetingActor) const
{
	// 시작점과 끝점을 같게 지정해 캐릭터 주변 구형 영역 검사
	TArray<FHitResult> OutHits;
	const FVector Start = Character->GetActorLocation();
	const FVector End = Start;
	
	TArray<TEnumAsByte<EObjectTypeQuery>> ObjectTypes;
	// 타겟팅 전용 오브젝트 타입만 후보 검출
	ObjectTypes.Add(UEngineTypes::ConvertToObjectType(COLLISION_OBJECT_TARGETING));
	
	TArray<AActor*> ActorsToIgnore;
	
	const bool bHit = UKismetSystemLibrary::SphereTraceMultiForObjects(
		GetOwner(),
		Start,
		End,
		TargetingRadius,
		ObjectTypes,
		false,
		ActorsToIgnore,
		DrawDebugType,
		OutHits,
		true
	);
	
	if (bHit)
	{
		for (const FHitResult& HitResult : OutHits)
		{
			AActor* HitActor = HitResult.GetActor();
			// 인터페이스 구현 여부와 대상의 현재 선택 가능 여부 확인
			if (ISLTargeting* Targeting = Cast<ISLTargeting>(HitActor))
			{
				if (Targeting->CanBeTargeted())
				{
					OutTargetingActor.Add(HitActor);
				}
			}
		}
	}
}

AActor* USLTargetingComponent::FindClosestTarget(TArray<AActor*>& InTargets, ESwitchingDirection InDirection) const
{
	float TargetCompareValue = 0.f;
	AActor* ClosestTarget = nullptr;
	
	for (const AActor* TargetActor : InTargets)
	{
		// 방향을 지정하지 않은 탐색에서는 현재 록온 대상 제외
		if (InDirection == ESwitchingDirection::None && LockedTargetActor == TargetActor)
		{
			continue;
		}
		
		FHitResult OutHit;
		const FVector Start = Camera->GetComponentLocation();
		const FVector End = TargetActor->GetActorLocation();
		
		TArray<AActor*> ActorsToIgnore;
		
		// 카메라에서 후보 방향으로 Visibility 검사; 후보 검출을 위해 해당 채널 Block 필요
		const bool bHit = UKismetSystemLibrary::LineTraceSingle(
			GetOwner(),
			Start,
			End,
			UEngineTypes::ConvertToTraceType(ECC_Visibility),
			false,
			ActorsToIgnore,
			DrawDebugType,
			OutHit,
			true
		);
		
		if (bHit)
		{
			// 현재 구현은 카메라 오른쪽 벡터와 히트 법선의 내적 부호로 좌우 필터링
			if (InDirection == ESwitchingDirection::Left)
			{
				// 양의 내적을 왼쪽 후보로 분류
				if (FVector::DotProduct(Camera->GetRightVector(), OutHit.Normal) > 0.f == false)
				{
					continue;
				}
			}
			
			// 음의 내적을 오른쪽 후보로 분류
			if (InDirection == ESwitchingDirection::Right)
			{
				if (FVector::DotProduct(Camera->GetRightVector(), OutHit.Normal) < 0.f == false)
				{
					continue;
				}
			}
			
			AActor* HitActor = OutHit.GetActor();
			
			// 카메라 전방과 캐릭터→히트 액터 방향의 정렬 정도 비교; 거리 기준 아님
			const FRotator LookAtRotation = UKismetMathLibrary::FindLookAtRotation(Character->GetActorLocation(), HitActor->GetActorLocation());
			float CheckValue = FVector::DotProduct(Camera->GetForwardVector(), LookAtRotation.Vector());
			
			// 양의 점수 중 최대값을 선택해 카메라 전방에 가까운 방향 우선
			if (CheckValue > TargetCompareValue)
			{
				TargetCompareValue = CheckValue;
				ClosestTarget = HitActor;
			}
		}
	}
	
	return ClosestTarget;
}

void USLTargetingComponent::OrientCamera() const
{
	Character->GetCharacterMovement()->bOrientRotationToMovement = false;
	Character->GetCharacterMovement()->bUseControllerDesiredRotation = true;
}

void USLTargetingComponent::OrientMovement() const
{
	Character->GetCharacterMovement()->bOrientRotationToMovement = true;
	Character->GetCharacterMovement()->bUseControllerDesiredRotation = false;
}

void USLTargetingComponent::FaceLockOnActor()
{ 
	const FRotator CurrentControlRotation = Character->GetControlRotation();
	
	// 대상 위치에 수직 오프셋을 적용해 시점 목표 구성
	const FVector TargetLocation = LockedTargetActor->GetActorLocation() - FVector(0.f, 0.f, 150.f);
	const FRotator TargetLookAtRotation = UKismetMathLibrary::FindLookAtRotation(Character->GetActorLocation(), TargetLocation);
	
	// 프레임 시간과 회전 속도를 반영해 목표 방향으로 부드럽게 보간
	FRotator InterpRotation = FMath::RInterpTo(CurrentControlRotation, TargetLookAtRotation, GetWorld()->GetDeltaSeconds(), FaceLockOnRotationSpeed);
	
	// Roll은 기존 ControlRotation.Roll 값으로 유지하고, Pitch/Yaw값만 InterpRotation의 값으로 적용
	Character->GetController()->SetControlRotation(FRotator(InterpRotation.Pitch, InterpRotation.Yaw, CurrentControlRotation.Roll));
}

void USLTargetingComponent::LockOnTarget()
{
	TArray<AActor*> OutTargets;
	FindTargets(OutTargets);
	AActor* TargetActor = FindClosestTarget(OutTargets);
	
	if (::IsValid(TargetActor))
	{
		LockedTargetActor = TargetActor;
		bIsLockOn = true;
		if (ISLTargeting* Targeting = Cast<ISLTargeting>(LockedTargetActor))
		{
			// 대상의 록온 표시 등 선택 반응 요청
			Targeting->OnTargeted(bIsLockOn);
		}
		
		OrientCamera();
	}
}

void USLTargetingComponent::StopLockOn()
{
	bIsLockOn = false;
	if (ISLTargeting* Targeting = Cast<ISLTargeting>(LockedTargetActor))
	{
		Targeting->OnTargeted(bIsLockOn);
	}
	
	LockedTargetActor = nullptr;
	OrientMovement();
}

