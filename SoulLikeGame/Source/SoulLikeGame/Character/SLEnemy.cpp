#include "Character/SLEnemy.h"

#include "SLGameplayTags.h"
#include "Components/CapsuleComponent.h"
#include "Components/SLAttributeComponent.h"
#include "Components/SLStateComponent.h"
#include "Engine/DamageEvents.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMathLibrary.h"
#include "Sound/SoundCue.h"

ASLEnemy::ASLEnemy()
{
	PrimaryActorTick.bCanEverTick = true;
	
	// 타겟팅 전용 구체 구성; 카메라의 Visibility 트레이스에 검출되도록 설정
	TargetingSphereComponent = CreateDefaultSubobject<USphereComponent>(TEXT("TargetingSphere"));
	TargetingSphereComponent->SetupAttachment(GetRootComponent());
	TargetingSphereComponent->SetCollisionObjectType(COLLISION_OBJECT_TARGETING);
	TargetingSphereComponent->SetCollisionResponseToAllChannels(ECR_Ignore);
	TargetingSphereComponent->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	
	// 적을 따라가는 화면 공간 록온 위젯 구성; 초기에는 숨김
	LockOnWidgetComponent = CreateDefaultSubobject<UWidgetComponent>(TEXT("LockOnWidgetComponent"));
	LockOnWidgetComponent->SetupAttachment(GetRootComponent());
	LockOnWidgetComponent->SetRelativeLocation(FVector(0.f, 0.f, 50.f));
	LockOnWidgetComponent->SetDrawSize(FVector2D(30.f,30.f));
	LockOnWidgetComponent->SetWidgetSpace(EWidgetSpace::Screen);
	LockOnWidgetComponent->SetVisibility(false);

	// 적의 캡슐과 메시가 카메라를 가로막지 않도록 설정
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	GetMesh()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	
	// 능력치 및 캐릭터 상태 관리 컴포넌트 구성
	AttributeComponent = CreateDefaultSubobject<USLAttributeComponent>(TEXT("Attribute"));
	StateComponent = CreateDefaultSubobject<USLStateComponent>(TEXT("State"));
	
	// 체력 소진 알림을 적의 사망 처리에 연결
	AttributeComponent->OnDeath.AddUObject(this, &ThisClass::OnDeath);
}

void ASLEnemy::BeginPlay()
{
	Super::BeginPlay();
	
}

void ASLEnemy::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

}

float ASLEnemy::TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator,
	AActor* DamageCauser)
{
	// 부모의 데미지 처리 결과를 체력 차감량으로 사용
	float ActualDamage = Super::TakeDamage(Damage, DamageEvent, EventInstigator, DamageCauser);
	
	if (AttributeComponent)
	{
		AttributeComponent->TakeDamageAmount(ActualDamage);
		GEngine->AddOnScreenDebugMessage(0, 1.5f, FColor::Cyan, FString::Printf(TEXT("Damaged : %f"), ActualDamage));
	}
	
	// 이벤트 타입 확인 후 포인트 데미지의 히트 정보 접근
	if (DamageEvent.IsOfType(FPointDamageEvent::ClassID))
	{
		const FPointDamageEvent* PointDamageEvent = static_cast<const FPointDamageEvent*>(&DamageEvent);
		
		// 데미지 방향
		FVector ShotDirection = PointDamageEvent->ShotDirection;
		// 히트 위치 (표면 접촉 관점)
		FVector ImpactPoint = PointDamageEvent->HitInfo.ImpactPoint;
		// 접촉 표면의 법선 방향
		FVector ImpactDirection = PointDamageEvent->HitInfo.ImpactNormal;
		// 충돌 시 스윕 도형의 위치; 구형 트레이스에서는 구체 중심
		FVector HitLocation = PointDamageEvent->HitInfo.Location;
		
		// 실제 접촉 지점에 타격 효과 재생
		ImpactEffect(ImpactPoint);
		
		// 가해 컨트롤러의 Pawn 위치를 기준으로 피격 방향 판정
		HitReaction(EventInstigator->GetPawn());
	}
	
	return ActualDamage;
}

void ASLEnemy::OnDeath()
{
	// 캐릭터 이동용 캡슐 충돌 해제
	if (UCapsuleComponent* CapsuleComp = GetCapsuleComponent())
	{
		CapsuleComp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	
	// 메시를 물리 시뮬레이션 기반 래그돌로 전환
	if (USkeletalMeshComponent* MeshComp = GetMesh())
	{
		MeshComp->SetCollisionProfileName("Ragdoll");
		MeshComp->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
		MeshComp->SetSimulatePhysics(true);
	}
}

void ASLEnemy::ImpactEffect(const FVector& Location)
{
	if (ImpactSound)
	{
		UGameplayStatics::PlaySoundAtLocation(GetWorld(), ImpactSound, Location);
	}
	
	if (ImpactParticle)
	{
		UGameplayStatics::SpawnEmitterAtLocation(GetWorld(), ImpactParticle, Location);
	}
}

void ASLEnemy::HitReaction(const AActor* Attacker)
{
	if (UAnimMontage* HitReactAnimMontage = GetHitReactAnimation(Attacker))
	{
		float DelaySeconds = PlayAnimMontage(HitReactAnimMontage);
	}
}

UAnimMontage* ASLEnemy::GetHitReactAnimation(const AActor* Attacker) const
{
	// 적 위치에서 공격자를 바라보는 회전 계산
	const FRotator LookAtRotation = UKismetMathLibrary::FindLookAtRotation(GetActorLocation(), Attacker->GetActorLocation());
	// 현재 회전 - 공격자 방향을 정규화; 양의 Yaw는 왼쪽, 음의 Yaw는 오른쪽
	const FRotator DeltaRotation = UKismetMathLibrary::NormalizedDeltaRotator(GetActorRotation(), LookAtRotation);
	// 높이 차이를 제외한 수평 각도로 방향 판정
	const float DeltaZ = DeltaRotation.Yaw;
	
	EHitDirection HitDirection = EHitDirection::Front;
	
	if (UKismetMathLibrary::InRange_FloatFloat(DeltaZ, -45.f, 45.f))
	{
		HitDirection = EHitDirection::Front;
		UE_LOG(LogTemp, Log, TEXT("Front"));
	}
	else if (UKismetMathLibrary::InRange_FloatFloat(DeltaZ, 45.f, 135.f))
	{
		HitDirection = EHitDirection::Left;
		UE_LOG(LogTemp, Log, TEXT("Left"));
	}
	else if (UKismetMathLibrary::InRange_FloatFloat(DeltaZ, 135.f, 180.f)
		|| UKismetMathLibrary::InRange_FloatFloat(DeltaZ, -180.f, -135.f))
	{
		HitDirection = EHitDirection::Back;
		UE_LOG(LogTemp, Log, TEXT("Back"));
	}
	else if (UKismetMathLibrary::InRange_FloatFloat(DeltaZ, -135.f, -45.f))
	{
		HitDirection = EHitDirection::Right;
		UE_LOG(LogTemp, Log, TEXT("Right"));
	}
	
	// 판정된 방향에 대응하는 에디터 지정 몽타주 선택
	UAnimMontage* SelectedMontage = nullptr;
	switch (HitDirection)
	{
	case EHitDirection::Front:
		SelectedMontage = HitReactAnimFront;
		break;
	case EHitDirection::Back:
		SelectedMontage = HitReactAnimBack;
		break;
	case EHitDirection::Left:
		SelectedMontage = HitReactAnimLeft;
		break;
	case EHitDirection::Right:
		SelectedMontage = HitReactAnimRight;
		break;
	}
	
	return SelectedMontage;
}

void ASLEnemy::OnTargeted(bool bTargeted)
{
	if (LockOnWidgetComponent)
	{
		LockOnWidgetComponent->SetVisibility(bTargeted);
	}
}

bool ASLEnemy::CanBeTargeted()
{
	if (!StateComponent)
	{
		return false;
	}
	
	// 사망한 적을 LockOn 후보 및 추적 대상에서 제외
	FGameplayTagContainer TagCheck;
	TagCheck.AddTag(SLGameplayTags::Character_State_Death);
	return StateComponent->IsCurrentStateEqualToAny(TagCheck) == false;
}

