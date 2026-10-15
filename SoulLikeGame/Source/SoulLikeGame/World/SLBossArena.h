#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SLBossArena.generated.h"

class ASLBoss;
class APawn;
class UAudioComponent;
class UBoxComponent;
class UStaticMeshComponent;

/** 교회 종소리와 보스전 입구 결계 관리 */
UCLASS()
class SOULLIKEGAME_API ASLBossArena : public AActor
{
	GENERATED_BODY()

public:
	ASLBossArena();
	virtual void Tick(float DeltaSeconds) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Arena")
	TObjectPtr<UBoxComponent> BarrierCollision;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Arena")
	TObjectPtr<UStaticMeshComponent> BarrierMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Bell")
	TObjectPtr<UBoxComponent> StairTrigger;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Bell")
	TObjectPtr<UAudioComponent> ChurchBell;

	UPROPERTY(EditInstanceOnly, Category = "Arena")
	TObjectPtr<ASLBoss> Boss;

	UPROPERTY(EditAnywhere, Category = "Bell", meta = (ClampMin = "0"))
	float BellVolume = 1.f;

	UPROPERTY(EditAnywhere, Category = "Bell", meta = (ClampMin = "0.1"))
	float BellFadeDuration = 1.5f;

	UPROPERTY(EditAnywhere, Category = "Bell", meta = (ClampMin = "35"))
	float MinimumBellInterval = 75.f;

	UPROPERTY(EditAnywhere, Category = "Bell", meta = (ClampMin = "35"))
	float MaximumBellInterval = 150.f;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	UFUNCTION()
	void OnStairOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	void PlayBell();
	void PlayAmbientBell();
	void ScheduleAmbientBell();
	void SetBarrierActive(bool bActive);
	void OnBossDefeated();
	void OnPlayerDeath();
	bool IsPlayerInside(const APawn* Player) const;

	TWeakObjectPtr<APawn> BoundPlayer;
	FTimerHandle AmbientBellTimer;
	float LastStairBellTime = -100.f;
	bool bPlayedOpeningBell = false;
	bool bBarrierActive = false;
	bool bBossDefeated = false;
};
