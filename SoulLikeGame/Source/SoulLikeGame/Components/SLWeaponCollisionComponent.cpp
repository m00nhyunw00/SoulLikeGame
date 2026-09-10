#include "Components/SLWeaponCollisionComponent.h"

USLWeaponCollisionComponent::USLWeaponCollisionComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	
	// 기본 검출 대상을 Pawn 오브젝트 타입으로 지정
	TraceObjectTypes.Add(UEngineTypes::ConvertToObjectType(ECC_Pawn));

}


void USLWeaponCollisionComponent::BeginPlay()
{
	Super::BeginPlay();
	
}

void USLWeaponCollisionComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	
	// 활성화된 타격 구간 동안만 매 프레임 검사
	if (bIsCollisionEnabled)
	{
		CollisionTrace();
	}
}

void USLWeaponCollisionComponent::TurnOnCollision()
{
	// 새 판정 구간에서는 이전에 맞은 대상도 다시 타격 가능
	AlreadyHitActors.Empty();
	bIsCollisionEnabled = true;
}

void USLWeaponCollisionComponent::TurnOffCollision()
{
	bIsCollisionEnabled = false;
}

void USLWeaponCollisionComponent::SetWeaponMesh(UPrimitiveComponent* MeshComponent)
{
	WeaponMesh = MeshComponent;
}

void USLWeaponCollisionComponent::AddIgnoredActor(AActor* Actor)
{
	IgnoredActors.Add(Actor);
}

void USLWeaponCollisionComponent::RemoveIgnoredActor(AActor* Actor)
{
	IgnoredActors.Remove(Actor);
}

bool USLWeaponCollisionComponent::CanHitActor(AActor* Actor) const
{
	return AlreadyHitActors.Contains(Actor) == false;
}

void USLWeaponCollisionComponent::CollisionTrace()
{
	TArray<FHitResult> OutHits;
	
	// 현재 프레임의 소켓 월드 좌표로 검사 구간 구성
	const FVector Start = WeaponMesh->GetSocketLocation(TraceStartSocketName);
	const FVector End = WeaponMesh->GetSocketLocation(TraceEndSocketName);
	
	// 구체를 두 소켓 사이로 이동시켜 복수 타격 결과 수집
	bool const bHit = UKismetSystemLibrary::SphereTraceMultiForObjects(
		GetOwner(),
		Start,
		End,
		TraceRadius,
		TraceObjectTypes,
		false,
		IgnoredActors,
		DrawDebugType,
		OutHits,
		true
	);
	
	if (bHit)
	{
		for (const FHitResult& Hit : OutHits)
		{
			AActor* HitActor = Hit.GetActor();
			
			if (HitActor == nullptr)
			{
				continue;
			}
			
			// 여러 프레임이나 컴포넌트에서 검출돼도 액터당 한 번만 처리
			if (CanHitActor(HitActor))
			{
				AlreadyHitActors.Add(HitActor);
				
				// 중복 타격 기록 후 구독자에게 히트 정보 전달
				if (OnHitActor.IsBound())
				{
					OnHitActor.Broadcast(Hit);
				}
			}
		}
	}
}

