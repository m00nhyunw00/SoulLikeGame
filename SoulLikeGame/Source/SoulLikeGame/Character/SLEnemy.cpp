#include "Character/SLEnemy.h"

#include "AIController.h"
#include "BrainComponent.h"
#include "SLGameplayTags.h"
#include "AI/SLEnemyAIController.h"
#include "Character/SLBoss.h"
#include "Components/CapsuleComponent.h"
#include "Components/SLAttributeComponent.h"
#include "Components/SLCombatComponent.h"
#include "Components/SLRotationComponent.h"
#include "Components/SLStateComponent.h"
#include "Engine/DamageEvents.h"
#include "Equipments/SLWeapon.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMathLibrary.h"
#include "Perception/AISense_Damage.h"
#include "PhysicsEngine/BodyInstance.h"
#include "PhysicsEngine/ConstraintInstance.h"
#include "Sound/SoundCue.h"
#include "UI/SLStatBarWidget.h"

ASLEnemy::ASLEnemy()
{
	PrimaryActorTick.bCanEverTick = true;
	
	// 서서히 회전하도록 설정
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	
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
	
	// 적의 머리 위를 따라가는 화면 공간 체력바 구성; 감지 전에는 숨김
	HealthBarWidgetComponent = CreateDefaultSubobject<UWidgetComponent>(TEXT("HealthBarWidgetComponent"));
	HealthBarWidgetComponent->SetupAttachment(GetRootComponent());
	HealthBarWidgetComponent->SetRelativeLocation(FVector(0.f, 0.f, 100.f));
	HealthBarWidgetComponent->SetDrawSize(FVector2D(100.f, 10.f));
	HealthBarWidgetComponent->SetWidgetSpace(EWidgetSpace::Screen);
	HealthBarWidgetComponent->SetVisibility(false);

	// 적의 캡슐과 메시가 카메라를 가로막지 않도록 설정
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	GetMesh()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	
	// 능력치·행동 상태·무기·대상 방향 회전 컴포넌트 구성
	AttributeComponent = CreateDefaultSubobject<USLAttributeComponent>(TEXT("Attribute"));
	StateComponent = CreateDefaultSubobject<USLStateComponent>(TEXT("State"));
	CombatComponent = CreateDefaultSubobject<USLCombatComponent>(TEXT("Combat"));
	RotationComponent = CreateDefaultSubobject<USLRotationComponent>(TEXT("RotationComponent"));
	
	// 체력 소진 알림을 적의 사망 처리에 연결
	AttributeComponent->OnDeath.AddUObject(this, &ThisClass::OnDeath);
	// 체력 변경 알림을 머리 위 체력바 갱신에 연결
	AttributeComponent->OnAttributeChanged.AddUObject(this, &ThisClass::OnAttributeChanged);
}

void ASLEnemy::BeginPlay()
{
	Super::BeginPlay();
	EncounterStartTransform = GetActorTransform();
	
	// 무기 장착
	if (DefaultWeaponClass)
	{
		// 무기가 적의 전투 컴포넌트와 장착 소켓을 찾도록 소유자 지정
		FActorSpawnParameters Params;
		Params.Owner = this;
	
		ASLWeapon* Weapon = GetWorld()->SpawnActor<ASLWeapon>(DefaultWeaponClass, GetActorTransform(), Params);
		// 장착 소켓을 사용하도록 EquipItem 호출 전에 전투 모드 활성화
		CombatComponent->SetCombatEnabled(true);
		Weapon->EquipItem();
		
		// 최초 무기 장착 완료 후 공격 거리 전달
		if (ASLEnemyAIController* AIController = Cast<ASLEnemyAIController>(GetController()))
		{
			AIController->SetAttackDistance(Weapon->GetAttackDistance());
		}
	}
	
	// 체력바 설정
	SetupHealthBar();
}

void ASLEnemy::ResetEncounter()
{
	if (bDeathHandled) return;
	GetWorldTimerManager().ClearTimer(ParriedDelayTimerHandle);
	GetWorldTimerManager().ClearTimer(StunnedDelayTimerHandle);
	if (UAnimInstance* Anim = GetMesh()->GetAnimInstance())
	{
		// 이전 공격 태스크의 종료 콜백이 새 트리에 개입하지 않도록 해제
		if (UAnimMontage* Montage = Anim->GetCurrentActiveMontage())
		{
			FOnMontageEnded EmptyDelegate;
			Anim->Montage_SetEndDelegate(EmptyDelegate, Montage);
		}
		Anim->Montage_Stop(0.f);
	}
	if (ASLWeapon* Weapon = CombatComponent->GetMainWeapon())
	{
		Weapon->DeactivateCollision(EWeaponCollisionType::MainCollision);
		Weapon->DeactivateCollision(EWeaponCollisionType::SecondCollision);
		Weapon->EndWeaponTrail();
	}
	GetCharacterMovement()->StopMovementImmediately();
	SetActorTransform(EncounterStartTransform, false, nullptr, ETeleportType::TeleportPhysics);
	StateComponent->ResetForRespawn();
	AttributeComponent->ResetForRespawn();
	AttributeComponent->ToggleStaminaRegeneration(true);
	PatrolIndex = 0;
	bHasDeathHit = false;
	OnTargeted(false);
	ToggleHealthBarVisibility(false);
}

void ASLEnemy::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

}

float ASLEnemy::TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	// 이미 사망한 적의 추가 타격에 따른 사망 충격 중복 적용 방지
	if (bDeathHandled)
	{
		return 0.f;
	}

	// 부모의 데미지 처리 결과를 체력 차감량으로 사용
	const float ActualDamage = Super::TakeDamage(Damage, DamageEvent, EventInstigator, DamageCauser);
	if (ActualDamage <= 0.f)
	{
		return ActualDamage;
	}

	const FPointDamageEvent* PointDamageEvent = DamageEvent.IsOfType(FPointDamageEvent::ClassID)
		? static_cast<const FPointDamageEvent*>(&DamageEvent) : nullptr;
	const AActor* Attacker = EventInstigator ? EventInstigator->GetPawn() : DamageCauser;

	// TakeDamageAmount 안에서 OnDeath가 즉시 호출되므로, 체력 차감 전에 이번 타격 정보 기록
	// 위치 정보가 없는 데미지로 사망할 때 과거 타격 정보 재사용 방지
	bHasDeathHit = PointDamageEvent && PointDamageEvent->HitInfo.GetActor() == this;
	if (bHasDeathHit)
	{
		LastHitLocation = PointDamageEvent->HitInfo.ImpactPoint;
		LastHitBoneName = PointDamageEvent->HitInfo.GetComponent() == GetMesh()
			? PointDamageEvent->HitInfo.BoneName : NAME_None;
		LastHitDirection = PointDamageEvent->ShotDirection.GetSafeNormal();
		// 공격 방향이 없으면 공격자 위치, 접촉면 반대 법선 순으로 보완
		if (LastHitDirection.IsNearlyZero() && Attacker)
		{
			LastHitDirection = (GetActorLocation() - Attacker->GetActorLocation()).GetSafeNormal();
		}
		if (LastHitDirection.IsNearlyZero())
		{
			LastHitDirection = -PointDamageEvent->HitInfo.ImpactNormal.GetSafeNormal();
		}
	}
	
	check(AttributeComponent)
	check(StateComponent)
	
	const float AppliedDamage = AttributeComponent->TakeDamageAmount(ActualDamage);
	GEngine->AddOnScreenDebugMessage(0, 1.5f, FColor::Cyan, FString::Printf(TEXT("Damaged : %f"), ActualDamage));
	// 피격 처리 후 상태 컴포넌트의 이동 입력 허용 해제
	StateComponent->ToggleMovementInput(false);
	
	// 이벤트 타입 확인 후 포인트 데미지의 히트 정보 접근
	if (PointDamageEvent)
	{
		// 공격자의 진영과 관계없이 피격 감각 이벤트 전달; 타깃 선택은 AI 컨트롤러에서 처리
		UAISense_Damage::ReportDamageEvent(GetWorld(), this, EventInstigator->GetPawn(), ActualDamage, LastHitLocation, LastHitLocation);
		
		// 실제 접촉 지점에 타격 효과 재생
		ImpactEffect(PointDamageEvent->HitInfo.ImpactPoint);
		
		// 사망한 프레임에 래그돌 위로 피격 몽타주 재생 방지
		if (!bDeathHandled && Attacker)
		{
			HitReaction(Attacker, AppliedDamage);
		}
	}
	
	return ActualDamage;
}

void ASLEnemy::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// 액터 종료 후 패링·피격 스턴 복구 콜백의 this 접근을 막도록 타이머 해제
	GetWorld()->GetTimerManager().ClearTimer(ParriedDelayTimerHandle);
	GetWorld()->GetTimerManager().ClearTimer(StunnedDelayTimerHandle);
	Super::EndPlay(EndPlayReason);
}

void ASLEnemy::OnDeath()
{
	check(CombatComponent)
	
	// Stop Behavior Tree
	if (AAIController* AIController = Cast<AAIController>(GetController()))
	{
		AIController->GetBrainComponent()->StopLogic(TEXT("Death"));
	}
	
	if (bDeathHandled)
	{
		return;
	}
	bDeathHandled = true;
	
	// 래그돌 전환 전 이동·몽타주 중단으로 기존 동작 제어 해제
	GetCharacterMovement()->StopMovementImmediately();
	GetCharacterMovement()->DisableMovement();
	StopAnimMontage();
	
	ASLWeapon* Weapon = CombatComponent->GetMainWeapon();

	if (IsValid(Weapon))
	{
		// 공격 판정은 사망 즉시 종료
		Weapon->DeactivateCollision(EWeaponCollisionType::MainCollision);
		Weapon->DeactivateCollision(EWeaponCollisionType::SecondCollision);

		FTimerHandle DropWeaponTimerHandle;

		GetWorld()->GetTimerManager().SetTimer(
			DropWeaponTimerHandle,
			FTimerDelegate::CreateWeakLambda(Weapon, [Weapon]()
			{
				// 0.2초 뒤, 그 시점의 손 위치에서 분리
				Weapon->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);

				if (UPrimitiveComponent* WeaponMesh = Cast<UPrimitiveComponent>(Weapon->GetRootComponent()))
				{
					WeaponMesh->SetCollisionProfileName(TEXT("PhysicsActor"));
					WeaponMesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
					WeaponMesh->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
					WeaponMesh->SetEnableGravity(true);
					WeaponMesh->SetSimulatePhysics(true);
				}
			}),
			0.2f,
			false
		);
	}

	SetDeathState();

	// 캐릭터 이동용 캡슐 충돌 해제
	if (UCapsuleComponent* CapsuleComp = GetCapsuleComponent())
	{
		CapsuleComp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	
	// 메시를 물리 시뮬레이션 기반 래그돌로 전환
	if (USkeletalMeshComponent* MeshComp = GetMesh())
	{
		// 바닥 등과 충돌하도록 설정
		MeshComp->SetCollisionProfileName(TEXT("Ragdoll"));
		MeshComp->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);

		// 사망 후 관절이 자세를 붙잡지 않도록 설정
		MeshComp->SetConstraintProfileForAll(TEXT("Ragdoll"), true);

		MeshComp->SetSimulatePhysics(true);

		// 프로필 적용 후 위치 보정 강도를 낮춰, 바닥에 접힌 래그돌의 잔떨림을 줄임
		// 이름 있는 프로필이 없는 보조 관절에도 동일한 값을 적용
		constexpr float RagdollProjectionLinearAlpha = 0.1f;
		for (FConstraintInstance* Constraint : MeshComp->Constraints)
		{
			if (Constraint)
			{
				const FConstraintProfileProperties& Profile = Constraint->ProfileInstance;
				Constraint->SetProjectionParams(
					Constraint->IsProjectionEnabled(),
					RagdollProjectionLinearAlpha,
					Profile.ProjectionAngularAlpha,
					Profile.ProjectionLinearTolerance,
					Profile.ProjectionAngularTolerance);
			}
		}

		ApplyDeathImpulse();
	}
	bHasDeathHit = false;
}

void ASLEnemy::SetDeathState()
{
	// 록온 후보 판정과 패링 경직 복구에서 참조할 사망 상태 등록
	if (StateComponent)
	{
		StateComponent->SetState(SLGameplayTags::Character_State_Death);
	}

	// 타깃 추적 중단 및 주기적 갱신에 의한 사망 후 체력바 재표시 방지
	if (ASLEnemyAIController* AIController = Cast<ASLEnemyAIController>(GetController()))
	{
		AIController->StopUpdateTarget();
	}

	ToggleHealthBarVisibility(false);
}

void ASLEnemy::OnAttributeChanged(ESLAttributeType AttributeType, float InValue)
{
	// 능력치 변경 알림 중 체력 비율만 체력바에 반영
	if (AttributeType == ESLAttributeType::Health)
	{
		if (HealthBarWidgetComponent)
		{
			if (const USLStatBarWidget* StatBar = Cast<USLStatBarWidget>(HealthBarWidgetComponent->GetWidget()))
			{
				StatBar->SetRatio(InValue);
			}
		}
	}
}

void ASLEnemy::SetupHealthBar()
{
	if (HealthBarWidgetComponent)
	{
		if (USLStatBarWidget* StatBar = Cast<USLStatBarWidget>(HealthBarWidgetComponent->GetWidget()))
		{
			// 컬러 설정
			StatBar->FillColorAndOpacity = FLinearColor::Red;
		}
	}
	
	// 현재 체력 비율을 변경 알림으로 전달해 체력바 초기 표시 갱신
	if (AttributeComponent)
	{
		AttributeComponent->BroadcastAttributeChanged(ESLAttributeType::Health);
	}
}

void ASLEnemy::ApplyDeathImpulse()
{
	USkeletalMeshComponent* MeshComp = GetMesh();
	if (!MeshComp || !bHasDeathHit || LastHitDirection.IsNearlyZero())
	{
		return;
	}

	FName ImpulseBone = LastHitBoneName;
	FVector ImpulseLocation = LastHitLocation;
	FBodyInstance* HitBody = ImpulseBone.IsNone() ? nullptr : MeshComp->GetBodyInstance(ImpulseBone);
	if (!HitBody || !MeshComp->IsSimulatingPhysics(ImpulseBone))
	{
		// 무기가 캡슐/옷에 맞았거나 해당 뼈에 물리 바디가 없으면 가까운 몸의 표면으로 충격 위치 이동
		FVector SurfaceNormal;
		float Distance;
		if (!MeshComp->K2_GetClosestPointOnPhysicsAsset(LastHitLocation, ImpulseLocation, SurfaceNormal, ImpulseBone, Distance))
		{
			return;
		}
		HitBody = MeshComp->GetBodyInstance(ImpulseBone);
	}
	if (!HitBody || !MeshComp->IsSimulatingPhysics(ImpulseBone))
	{
		return;
	}

	// 설정 범위 보정 후 마지막 타격 방향 주변에서 무작위 충격 방향 선택
	const float MinSpeed = FMath::Max(0.f, FMath::Min(DeathImpulseSpeedRange.X, DeathImpulseSpeedRange.Y));
	const float MaxSpeed = FMath::Max(MinSpeed, FMath::Max(DeathImpulseSpeedRange.X, DeathImpulseSpeedRange.Y));
	const float ConeAngle = FMath::DegreesToRadians(FMath::Clamp(DeathImpulseConeHalfAngle, 0.f, 45.f));
	const FVector ImpulseDirection = FMath::VRandCone(LastHitDirection, ConeAngle);
	// 부위 질량을 곱해 속도 변화량을 충격량으로 변환
	const FVector Impulse = ImpulseDirection * FMath::FRandRange(MinSpeed, MaxSpeed) * HitBody->GetBodyMass();
	MeshComp->AddImpulseAtLocation(Impulse, ImpulseLocation, ImpulseBone);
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

void ASLEnemy::HitReaction(const AActor* Attacker, float DamageAmount)
{
	check(CombatComponent)
	
	// 공격자의 전투 컴포넌트와 장착 무기 조회
	const USLCombatComponent* AttackerCombat = IsValid(Attacker) ? Attacker->FindComponentByClass<USLCombatComponent>() : nullptr;

	const ASLWeapon* AttackerWeapon = AttackerCombat ? AttackerCombat->GetMainWeapon() : nullptr;

	// 양손 무기 공격에 스턴 확률 배율 적용
	const float StunMultiplier = IsValid(AttackerWeapon) && AttackerWeapon->GetCombatType() == ECombatType::TwoHanded ? StunChanceBuffRate : 1.f;
	
	// 피해량과 무기 배율을 반영한 스턴 확률을 유효 범위로 제한
	const float BaseStunChance = FMath::Clamp((StunnedRate + FMath::Max(0.f, DamageAmount) * StunChancePerDamage) * StunMultiplier,0.f,100.f);
	// 피격 대상이 보스인 경우 최종 스턴 확률 반감
	const float FinalStunChance = BaseStunChance * (IsA<ASLBoss>() ? 0.5f : 1.f);
	
	// 최종 확률에 따른 추가 스턴 적용
	float StunnedDelay = 0.f;

	if (FinalStunChance >= 100.f || FMath::FRandRange(0.f, 100.f) < FinalStunChance)
	{
		StateComponent->SetState(SLGameplayTags::Character_State_Stunned);
		
		// 두손 무기와 한손 무기 스턴 시간 차등
		// StunnedDelay = IsValid(AttackerWeapon) && AttackerWeapon->GetCombatType() == ECombatType::TwoHanded ? FMath::FRandRange(0.3f, 0.8f) : FMath::FRandRange(0.5f, 1.5f);
	
		StunnedDelay = FMath::Clamp(DamageAmount * StunTimePerDamage,0.3f,1.5f);
	}

	if (UAnimMontage* HitReactAnimMontage = CombatComponent->GetMainWeapon()->GetHitReactMontage(Attacker))
	{
		// 피격 몽타주 재생 시간과 추가 경직 시간을 합산해 스턴 해제 시점 결정
		const float DelaySeconds = PlayAnimMontage(HitReactAnimMontage) + StunnedDelay;

		FTimerDelegate TimerDelegate;
		TimerDelegate.BindLambda([this]()
		{
			// 대기 중 사망·패링 등 다른 상태로 바뀐 경우 초기화 제외
			FGameplayTagContainer CheckTags;
			CheckTags.AddTag(SLGameplayTags::Character_State_Stunned);
			if (StateComponent->IsCurrentStateEqualToAny(CheckTags))
			{
				StateComponent->ClearState();
			}
		});

		// 연속 피격 시 같은 핸들의 기존 스턴 해제 예약 갱신
		GetWorld()->GetTimerManager().SetTimer(StunnedDelayTimerHandle, TimerDelegate, DelaySeconds, false);
	}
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

void ASLEnemy::ActivateWeaponCollision(EWeaponCollisionType WeaponCollisionType)
{
	if (CombatComponent)
	{
		CombatComponent->GetMainWeapon()->ActivateCollision(WeaponCollisionType);
	}
}

void ASLEnemy::DeactivateWeaponCollision(EWeaponCollisionType WeaponCollisionType)
{
	if (CombatComponent)
	{
		CombatComponent->GetMainWeapon()->DeactivateCollision(WeaponCollisionType);
	}
}

bool ASLEnemy::PerformAttack(FGameplayTag& AttackTypeTag, FOnMontageEnded& MontageEndedDelegate)
{
	check(StateComponent);
	check(CombatComponent);
	check(AttributeComponent);
	
	// 스턴·패링·사망 중에는 공격 시작 실패 반환
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Stunned);
	CheckTags.AddTag(SLGameplayTags::Character_State_Parried);
	CheckTags.AddTag(SLGameplayTags::Character_State_Death);

	if (StateComponent->IsCurrentStateEqualToAny(CheckTags))
	{
		return false;
	}

	// 무기와 재생 대상을 확인한 뒤 공격 상태 및 비용 반영
	const ASLWeapon* Weapon = CombatComponent->GetMainWeapon();
	if (!IsValid(Weapon))
	{
		return false;
	}

	UAnimMontage* Montage = Weapon->GetRandomMontageForTag(AttackTypeTag);
	if (!IsValid(Montage))
	{
		return false;
	}

	UAnimInstance* AnimInstance = GetMesh() ? GetMesh()->GetAnimInstance() : nullptr;
	if (!IsValid(AnimInstance))
	{
		return false;
	}

	// 재생 실패 시 종료 콜백을 기다리는 BT 태스크의 무한 대기 방지
	if (AnimInstance->Montage_Play(Montage) <= 0.f)
	{
		return false;
	}

	// 이번 공격 몽타주에만 태스크 종료 콜백 연결
	AnimInstance->Montage_SetEndDelegate(MontageEndedDelegate, Montage);

	// 재생에 성공한 공격의 상태와 데미지 배율 계산용 공격 종류 기록
	StateComponent->SetState(SLGameplayTags::Character_State_Attacking);
	CombatComponent->SetLastAttackType(AttackTypeTag);
	AttributeComponent->ToggleStaminaRegeneration(false);

	// 공격 종류별 스태미나 차감 후 지연 회복 예약
	const float StaminaCost = Weapon->GetStaminaCost(AttackTypeTag);
	AttributeComponent->DecreaseStamina(StaminaCost);
	AttributeComponent->ToggleStaminaRegeneration(true, 1.5f);

	return true;
}

void ASLEnemy::Parried()
{
	check(StateComponent)
	check(CombatComponent)
	
	// 현재 몽타주 중단 후 AI가 스턴 행동을 선택하도록 패링 당한 상태로 전환
	StopAnimMontage();
	StateComponent->SetState(SLGameplayTags::Character_State_Parried);
	
	if (const ASLWeapon* MainWeapon = CombatComponent->GetMainWeapon())
	{
		// 무기별 패링 반응 몽타주 재생 시간에 추가 경직 시간을 더해 복구 시점 결정
		UAnimMontage* ParriedAnimMontage = MainWeapon->GetMontageForTag(SLGameplayTags::Character_Action_ParriedHit);
		const float Delay = PlayAnimMontage(ParriedAnimMontage) + 1.f;
		
		FTimerDelegate TimerDelegate;
		TimerDelegate.BindLambda([this]()
		{
			// 복구 대기 중 사망한 경우 상태 초기화 제외
			FGameplayTagContainer CheckTags;
			CheckTags.AddTag(SLGameplayTags::Character_State_Death);
			if (StateComponent->IsCurrentStateEqualToAny(CheckTags) == false)
			{
				StateComponent->ClearState();
			}
		});
		
		GetWorld()->GetTimerManager().SetTimer(ParriedDelayTimerHandle, TimerDelegate, Delay, false);
	}
}

void ASLEnemy::ToggleHealthBarVisibility(bool bVisibility)
{
	if (HealthBarWidgetComponent)
	{
		HealthBarWidgetComponent->SetVisibility(bVisibility);
	}
}

void ASLEnemy::SeeTarget(AActor* InTargetActor)
{

}
