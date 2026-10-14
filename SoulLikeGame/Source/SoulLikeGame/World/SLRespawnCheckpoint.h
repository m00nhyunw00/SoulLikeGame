#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SLRespawnCheckpoint.generated.h"

class UBoxComponent;
class UArrowComponent;

// 플레이어가 진입하면 박스 중심을 부활 위치로 등록하는 배치용 액터
UCLASS()
class SOULLIKEGAME_API ASLRespawnCheckpoint : public AActor
{
	GENERATED_BODY()

public:
	ASLRespawnCheckpoint();

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Checkpoint")
	TObjectPtr<UBoxComponent> CheckpointBox;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Checkpoint")
	TObjectPtr<UArrowComponent> RespawnDirection;

private:
	UFUNCTION()
	void OnCheckpointOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);
};
