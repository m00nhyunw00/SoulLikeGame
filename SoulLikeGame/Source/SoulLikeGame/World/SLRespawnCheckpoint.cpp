#include "World/SLRespawnCheckpoint.h"

#include "Character/SLCharacter.h"
#include "Components/ArrowComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Player/SLPlayerController.h"

ASLRespawnCheckpoint::ASLRespawnCheckpoint()
{
	PrimaryActorTick.bCanEverTick = false;
	CheckpointBox = CreateDefaultSubobject<UBoxComponent>(TEXT("CheckpointBox"));
	SetRootComponent(CheckpointBox);
	CheckpointBox->InitBoxExtent(FVector(300.f, 300.f, 150.f));
	CheckpointBox->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	CheckpointBox->SetCollisionResponseToAllChannels(ECR_Ignore);
	CheckpointBox->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	CheckpointBox->SetGenerateOverlapEvents(true);
	CheckpointBox->SetCanEverAffectNavigation(false);
	CheckpointBox->SetHiddenInGame(true);
	CheckpointBox->ShapeColor = FColor::Green;
	CheckpointBox->OnComponentBeginOverlap.AddDynamic(this, &ThisClass::OnCheckpointOverlap);

	RespawnDirection = CreateDefaultSubobject<UArrowComponent>(TEXT("RespawnDirection"));
	RespawnDirection->SetupAttachment(CheckpointBox);
	RespawnDirection->SetHiddenInGame(true);
	RespawnDirection->ArrowColor = FColor::Green;
}

void ASLRespawnCheckpoint::OnCheckpointOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	ASLCharacter* Player = Cast<ASLCharacter>(OtherActor);
	if (!IsValid(Player) || Player->IsDeath() || OtherComp != Player->GetCapsuleComponent())
	{
		return;
	}

	if (ASLPlayerController* PlayerController = Cast<ASLPlayerController>(Player->GetController()))
	{
		PlayerController->SetRespawnCheckpoint(FTransform(GetActorRotation(), CheckpointBox->GetComponentLocation()));
	}
}
