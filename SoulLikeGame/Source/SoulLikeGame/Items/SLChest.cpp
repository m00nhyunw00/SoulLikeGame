#include "Items/SLChest.h"

#include "Components/ArrowComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"

ASLChest::ASLChest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
}

void ASLChest::BeginPlay()
{
	Super::BeginPlay();

	SetActorTickEnabled(false);

	// 비상호작용 상자는 초기화 대상에서 제외
	if (!GetChestInteractionEnabled())
	{
		return;
	}

	UArrowComponent* FrontArrow = nullptr;

	TArray<USceneComponent*> Components;
	GetComponents<USceneComponent>(Components);

	for (USceneComponent* Component : Components)
	{
		const FName Name = Component->GetFName();

		if (Name == TEXT("Container"))
		{
			ChestBody = Cast<UStaticMeshComponent>(Component);
		}
		else if (Name == TEXT("Lid"))
		{
			ChestLid = Cast<UStaticMeshComponent>(Component);
		}
		else if (Name == TEXT("Arrow"))
		{
			FrontArrow = Cast<UArrowComponent>(Component);
		}
	}

	if (!IsValid(ChestBody) || !IsValid(ChestLid) || !IsValid(FrontArrow) ||
		!ChestBody->GetStaticMesh() || !ChestLid->GetStaticMesh() || ChestLid->GetAttachParent() != ChestBody.Get())
	{
		UE_LOG(LogTemp, Warning,
			TEXT("%s: Container / Lid / Arrow 구성 확인 필요"),
			*GetName());
		return;
	}

	ChestLid->SetMobility(EComponentMobility::Movable);
	ClosedLidTransform = ChestLid->GetRelativeTransform();

	FVector BodyMin;
	FVector BodyMax;
	ChestBody->GetLocalBounds(BodyMin, BodyMax);
	BodyLocalBounds = FBox(BodyMin, BodyMax);

	// Arrow 방향을 본체 로컬 좌표로 변환
	FVector Front = ChestBody->GetComponentTransform().InverseTransformVectorNoScale(FrontArrow->GetForwardVector());

	Front.Z = 0.f;

	if (!Front.Normalize())
	{
		return;
	}

	// 뚜껑 메시 바운드를 본체 로컬 좌표로 변환
	FVector LidMin;
	FVector LidMax;
	ChestLid->GetLocalBounds(LidMin, LidMax);

	FBox LidBoundsInBody(ForceInit);

	for (int32 Index = 0; Index < 8; ++Index)
	{
		const FVector Corner((Index & 1) ? LidMax.X : LidMin.X,(Index & 2) ? LidMax.Y : LidMin.Y,(Index & 4) ? LidMax.Z : LidMin.Z);

		LidBoundsInBody += ClosedLidTransform.TransformPosition(Corner);
	}

	const FVector Center = LidBoundsInBody.GetCenter();
	const FVector Extent = LidBoundsInBody.GetExtent();

	const float RearDistance = FMath::Abs(Front.X) * Extent.X + FMath::Abs(Front.Y) * Extent.Y;

	// Arrow 반대쪽 뚜껑 가장자리를 경첩 위치로 사용
	HingeLocalPosition = Center - Front * RearDistance;
	HingeLocalPosition.Z = ClosedLidTransform.GetLocation().Z;
	HingeLocalPosition += HingeOffset;

	// 앞쪽 가장자리가 위로 올라가는 회전축
	HingeLocalAxis = FVector::CrossProduct(Front, FVector::UpVector).GetSafeNormal();

	bReady = true;
}

bool ASLChest::CanOpen() const
{
	return bReady && !bOpening && !bOpened && GetChestInteractionEnabled();
}

float ASLChest::GetDistanceToBody(const FVector& WorldLocation) const
{
	if (!IsValid(ChestBody) || !BodyLocalBounds.IsValid)
	{
		return TNumericLimits<float>::Max();
	}

	const FTransform BodyTransform = ChestBody->GetComponentTransform();

	const FVector LocalPoint = BodyTransform.InverseTransformPosition(WorldLocation);

	const FVector ClosestLocalPoint = BodyLocalBounds.GetClosestPointTo(LocalPoint);

	const FVector ClosestWorldPoint = BodyTransform.TransformPosition(ClosestLocalPoint);

	return FVector::Distance(WorldLocation, ClosestWorldPoint);
}

void ASLChest::Interact(AActor* Interactor)
{
	if (!IsValid(Interactor) || !CanOpen())
	{
		return;
	}

	bOpening = true;
	OpenElapsed = 0.f;

	// 뚜껑과 그 아래 장식의 충돌만 해제
	TArray<USceneComponent*> LidParts;
	ChestLid->GetChildrenComponents(true, LidParts);
	LidParts.Add(ChestLid.Get());

	for (USceneComponent* Part : LidParts)
	{
		if (UPrimitiveComponent* Primitive = Cast<UPrimitiveComponent>(Part))
		{
			Primitive->SetSimulatePhysics(false);
			Primitive->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		}
	}

	OnChestOpeningStarted();
	SetActorTickEnabled(true);
}

void ASLChest::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (!bOpening)
	{
		return;
	}

	if (!IsValid(ChestLid))
	{
		bOpening = false;
		SetActorTickEnabled(false);
		return;
	}

	OpenElapsed += DeltaSeconds;

	const float Alpha = FMath::Clamp(OpenElapsed / FMath::Max(OpenDuration, 0.1f), 0.f, 1.f);

	// 시작과 끝의 완만한 회전
	const float SmoothAlpha = Alpha * Alpha * (3.f - 2.f * Alpha);

	const FQuat DeltaRotation(HingeLocalAxis, FMath::DegreesToRadians(OpenAngle * SmoothAlpha));

	const FVector NewLocation = HingeLocalPosition + DeltaRotation.RotateVector( ClosedLidTransform.GetLocation() - HingeLocalPosition);

	const FQuat NewRotation = DeltaRotation * ClosedLidTransform.GetRotation();

	ChestLid->SetRelativeLocationAndRotation(NewLocation, NewRotation, false, nullptr,ETeleportType::TeleportPhysics);

	if (Alpha >= 1.f)
	{
		bOpening = false;
		bOpened = true;
		SetActorTickEnabled(false);
	}
}