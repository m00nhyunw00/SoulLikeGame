#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interfaces/SLInteract.h"
#include "SLChest.generated.h"

class UStaticMeshComponent;

UCLASS()
class SOULLIKEGAME_API ASLChest : public AActor, public ISLInteract
{
	GENERATED_BODY()

public:
	ASLChest();

	virtual void Tick(float DeltaSeconds) override;
	virtual void Interact(AActor* Interactor) override;

	bool CanOpen() const;
	bool IsOpening() const { return bOpening; }

	// 본체 표면까지의 거리
	float GetDistanceToBody(const FVector& WorldLocation) const;

protected:
	virtual void BeginPlay() override;

	// 기존 BP의 IsInteractable 값 조회
	UFUNCTION(BlueprintImplementableEvent, Category = "Chest")
	bool GetChestInteractionEnabled() const;

	// 기존 BP의 IsInteractable 해제 및 효과음 처리
	UFUNCTION(BlueprintImplementableEvent, Category = "Chest")
	void OnChestOpeningStarted();

	UPROPERTY(EditAnywhere, Category = "Chest",
		meta = (ClampMin = "0.1"))
	float OpenDuration = 1.2f;

	UPROPERTY(EditAnywhere, Category = "Chest",
		meta = (ClampMin = "0.0", ClampMax = "160.0"))
	float OpenAngle = 100.f;

	// 자동 계산한 경첩 위치의 본체 로컬 좌표 보정
	UPROPERTY(EditAnywhere, Category = "Chest")
	FVector HingeOffset = FVector::ZeroVector;

private:
	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> ChestBody;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> ChestLid;

	FTransform ClosedLidTransform;
	FBox BodyLocalBounds = FBox(ForceInit);

	FVector HingeLocalPosition = FVector::ZeroVector;
	FVector HingeLocalAxis = FVector::ForwardVector;

	float OpenElapsed = 0.f;

	bool bReady = false;
	bool bOpening = false;
	bool bOpened = false;
};