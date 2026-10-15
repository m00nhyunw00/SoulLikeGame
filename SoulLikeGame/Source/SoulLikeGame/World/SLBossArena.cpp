#include "World/SLBossArena.h"

#include "Character/SLBoss.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SLAttributeComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Character.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"
#include "UObject/ConstructorHelpers.h"

ASLBossArena::ASLBossArena()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.1f;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	BarrierCollision = CreateDefaultSubobject<UBoxComponent>(TEXT("BarrierCollision"));
	BarrierCollision->SetupAttachment(RootComponent);
	BarrierCollision->SetBoxExtent(FVector(310.f, 18.f, 320.f));
	BarrierCollision->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	BarrierCollision->SetCollisionObjectType(ECC_WorldStatic);
	BarrierCollision->SetCollisionResponseToAllChannels(ECR_Ignore);
	BarrierCollision->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	BarrierCollision->SetGenerateOverlapEvents(false);
	BarrierCollision->SetCanEverAffectNavigation(false);

	BarrierMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BarrierMesh"));
	BarrierMesh->SetupAttachment(BarrierCollision);
	BarrierMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	BarrierMesh->SetCastShadow(false);
	BarrierMesh->SetCanEverAffectNavigation(false);
	BarrierMesh->SetVisibility(false);
	BarrierMesh->SetRelativeRotation(FRotator(0.f, 0.f, 90.f));
	BarrierMesh->SetRelativeScale3D(FVector(6.2f, 6.4f, 1.f));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
	if (Plane.Succeeded()) BarrierMesh->SetStaticMesh(Plane.Object);

	StairTrigger = CreateDefaultSubobject<UBoxComponent>(TEXT("StairTrigger"));
	StairTrigger->SetupAttachment(RootComponent);
	StairTrigger->SetBoxExtent(FVector(200.f, 35.f, 120.f));
	StairTrigger->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	StairTrigger->SetCollisionResponseToAllChannels(ECR_Ignore);
	StairTrigger->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	StairTrigger->SetGenerateOverlapEvents(true);
	StairTrigger->SetCanEverAffectNavigation(false);
	StairTrigger->OnComponentBeginOverlap.AddDynamic(this, &ThisClass::OnStairOverlap);

	ChurchBell = CreateDefaultSubobject<UAudioComponent>(TEXT("ChurchBell"));
	ChurchBell->SetupAttachment(RootComponent);
	ChurchBell->bAutoActivate = false;
	ChurchBell->bAutoDestroy = false;
	ChurchBell->SetVolumeMultiplier(1.f);
	static ConstructorHelpers::FObjectFinder<USoundBase> BellSound(TEXT("/Game/Necropolis/Audio/MetaSounds/Exterior/sfx_meta_ext_churchBell.sfx_meta_ext_churchBell"));
	if (BellSound.Succeeded()) ChurchBell->SetSound(BellSound.Object);
}

void ASLBossArena::BeginPlay()
{
	Super::BeginPlay();
	SetBarrierActive(false);
	if (!IsValid(Boss)) Boss = Cast<ASLBoss>(UGameplayStatics::GetActorOfClass(this, ASLBoss::StaticClass()));
	if (IsValid(Boss))
	{
		if (USLAttributeComponent* Attributes = Boss->FindComponentByClass<USLAttributeComponent>())
		{
			Attributes->OnDeath.AddUObject(this, &ThisClass::OnBossDefeated);
			bBossDefeated = Attributes->GetBaseHealth() <= 0.f;
		}
	}
}

void ASLBossArena::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
	USLAttributeComponent* Attributes = IsValid(Player) ? Player->FindComponentByClass<USLAttributeComponent>() : nullptr;
	if (Player != BoundPlayer.Get())
	{
		if (BoundPlayer.IsValid())
		{
			if (USLAttributeComponent* OldAttributes = BoundPlayer->FindComponentByClass<USLAttributeComponent>()) OldAttributes->OnDeath.RemoveAll(this);
		}
		BoundPlayer = Player;
		if (Attributes) Attributes->OnDeath.AddUObject(this, &ThisClass::OnPlayerDeath);
	}
	const bool bPlayerAlive = Attributes && Attributes->GetBaseHealth() > 0.f;
	// 시작 메뉴의 일시정지가 해제되고 실제 플레이어가 존재하는 시점에 최초 재생
	if (!bPlayedOpeningBell && bPlayerAlive)
	{
		bPlayedOpeningBell = true;
		if (!ChurchBell->IsPlaying()) PlayBell();
		ScheduleAmbientBell();
	}
	if (bBossDefeated || !bPlayerAlive || !IsValid(Boss) || !Boss->IsEncounterActive())
	{
		if (bBarrierActive) SetBarrierActive(false);
		return;
	}
	// 전투가 먼저 시작돼도 플레이어의 캡슐이 문을 완전히 통과한 뒤 결계 활성화
	if (!bBarrierActive && IsPlayerInside(Player)) SetBarrierActive(true);
}

bool ASLBossArena::IsPlayerInside(const APawn* Player) const
{
	const FVector Local = BarrierCollision->GetComponentTransform().InverseTransformPosition(Player->GetActorLocation());
	const ACharacter* Character = Cast<ACharacter>(Player);
	const float Radius = Character ? Character->GetCapsuleComponent()->GetScaledCapsuleRadius() : 50.f;
	return Local.Y < -(BarrierCollision->GetScaledBoxExtent().Y + Radius + 30.f)
		&& Local.Y > -4000.f && FMath::Abs(Local.X) < 1500.f && FMath::Abs(Local.Z) < 600.f;
}

void ASLBossArena::OnStairOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	ACharacter* Player = Cast<ACharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Player || OtherActor != Player || OtherComp != Player->GetCapsuleComponent()) return;
	const USLAttributeComponent* Attributes = Player->FindComponentByClass<USLAttributeComponent>();
	if (!Attributes || Attributes->GetBaseHealth() <= 0.f) return;
	const float Now = GetWorld()->GetTimeSeconds();
	if (Now - LastStairBellTime < 32.f) return;
	LastStairBellTime = Now;
	PlayBell();
	ScheduleAmbientBell();
}

void ASLBossArena::PlayBell()
{
	if (!ChurchBell->Sound) return;
	// 모든 재생 경로에 동일한 거리 감쇠 적용, 재생 중이면 현재 소리 유지
	if (!ChurchBell->IsPlaying()) ChurchBell->FadeIn(BellFadeDuration, BellVolume, 0.f, EAudioFaderCurve::Linear);
}

void ASLBossArena::ScheduleAmbientBell()
{
	const float Minimum = FMath::Max(35.f, MinimumBellInterval);
	const float Interval = FMath::FRandRange(Minimum, FMath::Max(Minimum, MaximumBellInterval));
	GetWorldTimerManager().SetTimer(AmbientBellTimer, this, &ThisClass::PlayAmbientBell, Interval, false);
}

void ASLBossArena::PlayAmbientBell()
{
	if (!ChurchBell->IsPlaying()) PlayBell();
	ScheduleAmbientBell();
}

void ASLBossArena::SetBarrierActive(bool bActive)
{
	bBarrierActive = bActive;
	BarrierCollision->SetCollisionEnabled(bActive ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	BarrierMesh->SetVisibility(bActive);
}

void ASLBossArena::OnBossDefeated()
{
	bBossDefeated = true;
	SetBarrierActive(false);
}

void ASLBossArena::OnPlayerDeath()
{
	LastStairBellTime = -100.f;
	SetBarrierActive(false);
}

void ASLBossArena::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	GetWorldTimerManager().ClearTimer(AmbientBellTimer);
	ChurchBell->Stop();
	if (IsValid(Boss))
	{
		if (USLAttributeComponent* Attributes = Boss->FindComponentByClass<USLAttributeComponent>()) Attributes->OnDeath.RemoveAll(this);
	}
	if (BoundPlayer.IsValid())
	{
		if (USLAttributeComponent* Attributes = BoundPlayer->FindComponentByClass<USLAttributeComponent>()) Attributes->OnDeath.RemoveAll(this);
	}
	Super::EndPlay(EndPlayReason);
}
