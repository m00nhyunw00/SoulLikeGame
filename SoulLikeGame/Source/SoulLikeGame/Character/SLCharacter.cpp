#include "SLCharacter.h"
#include "Character/SLCharacter.h"

#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EnhancedPlayerInput.h"
#include "SLEnemy.h"
#include "Blueprint/UserWidget.h"
#include "Camera/CameraComponent.h"
#include "Components/SLAttributeComponent.h"
#include "Components/SLStateComponent.h"
#include "Components/SLCombatComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/InputSettings.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "UI/SLPlayerHUDWidget.h"
#include "SLGameplayTags.h"
#include "Animation/SLAnimInstance.h"
#include "Components/CapsuleComponent.h"
#include "Components/SLPotionInventoryComponent.h"
#include "Components/SLTargetingComponent.h"
#include "Engine/DamageEvents.h"
#include "Equipments/SLArmour.h"
#include "Equipments/SLFistWeapon.h"
#include "Equipments/SLShield.h"
#include "Equipments/SLWeapon.h"
#include "Interfaces/SLInteract.h"
#include "Items/SLChest.h"
#include "Items/SLPickupItem.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMathLibrary.h"
#include "Kismet/KismetSystemLibrary.h"
#include "PhysicsEngine/ConstraintInstance.h"
#include "Sound/SoundCue.h"
#include "Player/SLPlayerController.h"

ASLCharacter::ASLCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	// 컨트롤러 회전과 캐릭터 이동 회전 분리
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	// 이동 방향 회전 및 기본 보행 설정
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0.0f, 500.0f, 0.0f);
	GetCharacterMovement()->MaxWalkSpeed = 500.0f;
	GetCharacterMovement()->MaxAcceleration = 1500.f;
	GetCharacterMovement()->BrakingDecelerationWalking = 2048.f;

	// 컨트롤러 회전을 추종하는 3인칭 카메라 암 구성
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = 400.0f;
	CameraBoom->SetRelativeRotation(FRotator(-30.f, 0.f, 0.f));
	CameraBoom->bUsePawnControlRotation = true;

	// 스프링 암 끝에 카메라 부착, 회전 처리는 CameraBoom에 위임
	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom);
	FollowCamera->bUsePawnControlRotation = false;

	// 스태미나 관리 컴포넌트 생성
	AttributeComponent = CreateDefaultSubobject<USLAttributeComponent>(TEXT("Attribute"));

	// 상태와 이동 입력 관리 컴포넌트 생성
	StateComponent = CreateDefaultSubobject<USLStateComponent>(TEXT("State"));
	
	// 주 무기를 관리할 전투 컴포넌트 생성
	CombatComponent = CreateDefaultSubobject<USLCombatComponent>(TEXT("Combat"));
	
	// 록온 대상과 추적 회전을 관리할 컴포넌트 생성
	TargetingComponent = CreateDefaultSubobject<USLTargetingComponent>(TEXT("Targeting"));
	
	// 체력 소진 알림을 플레이어의 사망 처리에 연결
	AttributeComponent->OnDeath.AddUObject(this, &ThisClass::OnDeath);

	// 포션 인벤토리
	PotionInventoryComponent = CreateDefaultSubobject<USLPotionInventoryComponent>(TEXT("PotionInventory"));
}

void ASLCharacter::BeginPlay()
{
	Super::BeginPlay();
	InitialMeshRelativeTransform = GetMesh()->GetRelativeTransform();
	InitialMeshCollisionProfile = GetMesh()->GetCollisionProfileName();
	InitialCapsuleCollision = GetCapsuleComponent()->GetCollisionEnabled();

	// 일반 플레이는 기존 주먹, 보스전은 선택한 시작 무기 장착
	TSubclassOf<ASLWeapon> InitialWeaponClass = bUseStartingLoadout ? StartingLoadout.WeaponClass : TSubclassOf<ASLWeapon>(FistWeaponClass.Get());
	if (InitialWeaponClass)
	{
		FActorSpawnParameters SpawnParams;
		SpawnParams.Owner = this;
		SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		if (ASLWeapon* InitialWeapon = GetWorld()->SpawnActor<ASLWeapon>(InitialWeaponClass, GetActorTransform(), SpawnParams))
		{
			CombatComponent->SetCombatEnabled(true);
			InitialWeapon->EquipItem();
		}
	}
	if (bUseStartingLoadout && StartingLoadout.ShieldClass)
	{
		FActorSpawnParameters SpawnParams;
		SpawnParams.Owner = this;
		SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		if (ASLShield* InitialShield = GetWorld()->SpawnActor<ASLShield>(StartingLoadout.ShieldClass, GetActorTransform(), SpawnParams))
		{
			InitialShield->EquipItem();
		}
	}
	
	// 기본 방어구의 소유자와 스폰 정책 설정
	FActorSpawnParameters ArmourSpawnParams;
	ArmourSpawnParams.Owner = this;
	ArmourSpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

	// 부위별 기본 방어구 생성 및 장착
	for (const TSubclassOf<ASLArmour>& ArmourClass : DefaultArmourClasses)
	{
		if (!ArmourClass)
		{
			continue;
		}
		
		if (ASLArmour* Armour = GetWorld()->SpawnActor<ASLArmour>(ArmourClass, GetActorTransform(), ArmourSpawnParams))
		{
			Armour->EquipItem();
		}
	}
	// 일반 플레이는 포션 3개, 보스전은 선택 난이도의 시작 수량 적용
	PotionInventoryComponent->SetPotionQuantity(bUseStartingLoadout ? StartingLoadout.PotionQuantity : 3);
	CreatePlayerHUD();
}

void ASLCharacter::ConfigureStartingLoadout(const FSLStartingLoadout& Loadout)
{
	if (HasActorBegunPlay()) return;
	StartingLoadout = Loadout;
	DefaultArmourClasses = Loadout.ArmourClasses;
	bUseStartingLoadout = true;
}

void ASLCharacter::CreatePlayerHUD()
{
	APlayerController* PlayerController = Cast<APlayerController>(GetController());
	if (!HasActorBegunPlay() || !PlayerController || PlayerController->GetPawn() != this || !PlayerController->IsLocalController() || !PlayerHUDWidgetClass || IsValid(PlayerHUDWidget)) return;
	PlayerHUDWidget = CreateWidget<USLPlayerHUDWidget>(PlayerController, PlayerHUDWidgetClass);
	if (PlayerHUDWidget) PlayerHUDWidget->AddToViewport();
}

void ASLCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
}

void ASLCharacter::NotifyControllerChanged()
{
	Super::NotifyControllerChanged();
	// 로컬 플레이어만 Enhanced Input 매핑 적용
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
		{
			// 우선순위 0으로 기본 매핑 추가
			Subsystem->AddMappingContext(DefaultMappingContext, 0);
		}
	}
}

void ASLCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		// Triggered 동안 각 처리 함수 반복 호출
		EnhancedInputComponent->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ThisClass::Move);
		EnhancedInputComponent->BindAction(LookAction, ETriggerEvent::Triggered, this, &ThisClass::Look);
		
		// Hold 트리거 성립 시 질주, 입력 해제 시 질주 종료
		EnhancedInputComponent->BindAction(SprintRollingAction, ETriggerEvent::Triggered, this, &ThisClass::Sprinting);
		EnhancedInputComponent->BindAction(SprintRollingAction, ETriggerEvent::Completed, this, &ThisClass::StopSprint);

		// Hold 성립 전 입력이 끝나면 짧은 입력으로 판단해 구르기
		EnhancedInputComponent->BindAction(SprintRollingAction, ETriggerEvent::Canceled, this, &ThisClass::Rolling);
		
		// 입력 시작 시 상호작용 대상 탐색
		EnhancedInputComponent->BindAction(InteractAction, ETriggerEvent::Started, this, &ThisClass::Interact);
	
		// 입력 시작 시 무기 장착·해제 동작 요청
		EnhancedInputComponent->BindAction(ToggleCombatAction, ETriggerEvent::Started, this, &ThisClass::ToggleCombat);
		
		// Combat 상태로 자동 전환
		EnhancedInputComponent->BindAction(AttackAction, ETriggerEvent::Started, this, &ThisClass::AutoToggleCombat);
		// 일반공격
		EnhancedInputComponent->BindAction(AttackAction, ETriggerEvent::Canceled, this, &ThisClass::Attack);
		// 특수공격
		EnhancedInputComponent->BindAction(AttackAction, ETriggerEvent::Triggered, this, &ThisClass::SpecialAttack);
		// 강공격
		EnhancedInputComponent->BindAction(HeavyAttackAction, ETriggerEvent::Started, this, &ThisClass::HeavyAttack);
		
		// 입력 시작 시 록온 토글 또는 카메라 기준 좌우 대상 전환
		EnhancedInputComponent->BindAction(LockOnTargetAction, ETriggerEvent::Started, this, &ThisClass::LockOnTarget);
		EnhancedInputComponent->BindAction(LeftTargetAction, ETriggerEvent::Started, this, &ThisClass::LeftTarget);
		EnhancedInputComponent->BindAction(RightTargetAction, ETriggerEvent::Started, this, &ThisClass::RightTarget);
		
		// Ctrl 입력 동안 방어 유지, 해제·취소 시 방어 종료
		EnhancedInputComponent->BindAction(BlockAction, ETriggerEvent::Triggered, this, &ThisClass::Blocking);
		EnhancedInputComponent->BindAction(BlockAction, ETriggerEvent::Completed, this, &ThisClass::BlockingEnd);
		
		EnhancedInputComponent->BindAction(BlockAction, ETriggerEvent::Canceled, this, &ThisClass::BlockingEnd);

		// 우클릭 입력 시작 즉시 패링 시도
		EnhancedInputComponent->BindAction(ParryAction, ETriggerEvent::Started, this, &ThisClass::Parrying);

		// 포션 마시기
		EnhancedInputComponent->BindAction(ConsumeAction, ETriggerEvent::Started, this, &ThisClass::Consume);
	}
}

bool ASLCharacter::IsDeath() const
{
	check(StateComponent)
	
	// 체력 컴포넌트가 기록한 사망 태그를 기준으로 판정
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Death);
	
	return StateComponent->IsCurrentStateEqualToAny(CheckTags);
}

float ASLCharacter::TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
    check(AttributeComponent)
    check(StateComponent)

    // 사망 처리 이후 중복 피격 방지
    const ASLPlayerController* PlayerController = Cast<ASLPlayerController>(GetController());
    if (bDeathHandled || (PlayerController && PlayerController->IsRespawning()))
    {
        return 0.f;
    }

    // 음용 중인 포션 액터 제거
    InterruptWhileDrinking();

    const float ActualDamage = Super::TakeDamage(Damage, DamageEvent, EventInstigator, DamageCauser);
    if (ActualDamage <= 0.f)
    {
        return ActualDamage;
    }
	
	if (!CanReceiveDamage())
	{
		return ActualDamage;
	}

    AActor* Attacker = EventInstigator ? EventInstigator->GetPawn() : nullptr;
    if (!Attacker)
    {
        Attacker = DamageCauser;
    }

    // 타격 정보 없는 데미지로 사망할 때 과거 충격 정보 재사용 방지
    bHasDeathHit = false;
    LastHitLocation = FVector::ZeroVector;
    LastHitBoneName = NAME_None;
    LastHitDirection = FVector::ZeroVector;

    bool bHasImpactEffect = false;
    FVector ImpactLocation = FVector::ZeroVector;
    EDamageType HitDamageType = EDamageType::HitBack;

    // 체력 차감 중 OnDeath 호출에 대비한 데미지 종류별 사망 충격 정보 선기록
    if (DamageEvent.IsOfType(FPointDamageEvent::ClassID))
    {
        const FPointDamageEvent* PointDamageEvent = static_cast<const FPointDamageEvent*>(&DamageEvent);

        ImpactLocation = PointDamageEvent->HitInfo.ImpactPoint;
        bHasImpactEffect = true;
        HitDamageType = EDamageType::HitBack;

        bHasDeathHit = PointDamageEvent->HitInfo.GetActor() == this;
        if (bHasDeathHit)
        {
            LastHitLocation = PointDamageEvent->HitInfo.ImpactPoint;
            LastHitBoneName = PointDamageEvent->HitInfo.GetComponent() == GetMesh() ? PointDamageEvent->HitInfo.BoneName : NAME_None;
            LastHitDirection = PointDamageEvent->ShotDirection.GetSafeNormal();

            // 공격자 위치를 이용한 충격 방향 보완
            if (LastHitDirection.IsNearlyZero() && Attacker)
            {
                LastHitDirection = (GetActorLocation() - Attacker->GetActorLocation()).GetSafeNormal();
            }

            // 접촉면 반대 법선을 이용한 충격 방향 보완
            if (LastHitDirection.IsNearlyZero())
            {
                LastHitDirection = -PointDamageEvent->HitInfo.ImpactNormal.GetSafeNormal();
            }
        }
    }
    else if (DamageEvent.IsOfType(FRadialDamageEvent::ClassID))
    {
        const FRadialDamageEvent* RadialDamageEvent = static_cast<const FRadialDamageEvent*>(&DamageEvent);

        ImpactLocation = RadialDamageEvent->Origin;
        bHasImpactEffect = true;
        HitDamageType = EDamageType::KnockBack;

        // 접촉 정보가 없으면 캐릭터 위치 사용 및 발생 중심에서 바깥쪽으로 충격 방향 계산
        LastHitLocation = GetActorLocation();
        LastHitDirection = (GetActorLocation() - RadialDamageEvent->Origin).GetSafeNormal();

        // 현재 캐릭터의 접촉 정보 탐색 및 메시 접촉 우선 선택
        const FHitResult* CharacterHit = nullptr;

        for (const FHitResult& Hit : RadialDamageEvent->ComponentHits)
        {
            if (Hit.GetActor() != this)
            {
                continue;
            }

            if (!CharacterHit)
            {
                CharacterHit = &Hit;
            }

            if (Hit.GetComponent() == GetMesh())
            {
                CharacterHit = &Hit;
                break;
            }
        }

        if (CharacterHit)
        {
            LastHitLocation = CharacterHit->ImpactPoint;
            LastHitBoneName = CharacterHit->GetComponent() == GetMesh() ? CharacterHit->BoneName : NAME_None;
        }

        // 발생 중심과 캐릭터 위치가 같은 경우 방향 보완
        if (LastHitDirection.IsNearlyZero() && Attacker)
        {
            LastHitDirection = (GetActorLocation() - Attacker->GetActorLocation()).GetSafeNormal();
        }

        if (LastHitDirection.IsNearlyZero() && CharacterHit)
        {
            LastHitDirection = -CharacterHit->ImpactNormal.GetSafeNormal();
        }

        bHasDeathHit = !LastHitDirection.IsNearlyZero();
    }

    // 공격자 방향에 따른 방어 허용 여부
    bFacingEnemy = Attacker && UKismetMathLibrary::InRange_FloatFloat(GetDotProductTo(Attacker), -0.1f, 1.f);

    // 패링 성공 시 피해 및 일반 피격 처리 생략
    if (ParriedAttackSucceed())
    {
        if (ISLCombatInterface* CombatInterface = Cast<ISLCombatInterface>(Attacker))
        {
            CombatInterface->Parried();

            ASLWeapon* MainWeapon = CombatComponent->GetMainWeapon();
            if (IsValid(MainWeapon))
            {
                ShieldBlockingEffect(MainWeapon->GetActorLocation());
            }
        }

        return ActualDamage;
    }

    const bool bBlocked = CanPerformBlocking();

    if (bBlocked)
    {
        // 방어 시 체력 피해 대신 스태미나 차감
        AttributeComponent->TakeDamageAmount(0.f);
        AttributeComponent->DecreaseStamina(20.f);
    }
    else
    {
        // 내부에서 OnDeath 즉시 호출 가능
        AttributeComponent->TakeDamageAmount(ActualDamage);
    }

    // 포인트 접촉 지점 또는 범위 데미지 발생 중심에 타격 효과 재생
    if (bHasImpactEffect)
    {
        ImpactEffect(ImpactLocation, bBlocked);
    }

    // 사망 상태 덮어쓰기 및 피격 몽타주 재생 방지
    if (bDeathHandled)
    {
        return ActualDamage;
    }

    StateComponent->SetState(bBlocked ? SLGameplayTags::Character_State_Blocking : SLGameplayTags::Character_State_Hit);
    StateComponent->ToggleMovementInput(false);

	// 포인트 피격과 범위 넉백 반응 분기
	if (bHasImpactEffect && Attacker)
	{
		if (!bBlocked && HitDamageType == EDamageType::KnockBack)
		{
			// 이번 범위 공격의 중심과 반경 조회
			const FRadialDamageEvent* RadialDamageEvent = static_cast<const FRadialDamageEvent*>(&DamageEvent);

			const float DistanceFromCenter = FVector::Distance(GetActorLocation(), RadialDamageEvent->Origin);

			const float DamageRadius = RadialDamageEvent->Params.GetMaxRadius();

			// 중심에서 맞았을 때 넘어짐 완료 이후 추가로 기다릴 최대 시간
			constexpr float MaxRecoveryDelay = 1.f;

			// 중심은 0, 범위 가장자리는 1
			const float DistanceRatio = FMath::Clamp(DistanceFromCenter / FMath::Max(DamageRadius, 1.f),0.f,1.f);

			// 중심에 가까울수록 추가 대기 시간 증가
			KnockbackRecoveryDelay = FMath::Lerp(MaxRecoveryDelay, 0.f, DistanceRatio);
			
			// 범위 공격 중심에서 플레이어로 향하는 수평 넉백 방향
			const FVector KnockbackDirection = LastHitDirection.GetSafeNormal2D();

			if (!KnockbackDirection.IsNearlyZero())
			{
				// 뒤로 넘어지는 모션이 공격 중심 바깥쪽으로 진행하도록 정면 정렬
				const FRotator FacingRotation = (-KnockbackDirection).Rotation();
				SetActorRotation(FRotator(0.f, FacingRotation.Yaw, 0.f));
			}
		}

		HitReaction(Attacker, bBlocked, HitDamageType);
	}

    return ActualDamage;
}

void ASLCharacter::OnDeath()
{
	check(CombatComponent)
	
	if (bDeathHandled)
	{
		return;
	}
	bDeathHandled = true;
	PotionInventoryComponent->DespawnPotion();
	AttributeComponent->ToggleStaminaRegeneration(false);
	if (TargetingComponent->IsLockOn())
	{
		TargetingComponent->ToggleLockOn();
	}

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

		Weapon->EndWeaponTrail();
		DeathWeaponCollisionProfile = Weapon->Mesh->GetCollisionProfileName();
		bDeathWeaponGravity = Weapon->Mesh->IsGravityEnabled();

		GetWorld()->GetTimerManager().SetTimer(
			DeathWeaponDropTimer,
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
	if (ASLPlayerController* PlayerController = Cast<ASLPlayerController>(GetController()))
	{
		PlayerController->RequestRespawn();
	}
}

void ASLCharacter::RespawnAt(const FTransform& SpawnTransform, int32 PotionQuantity)
{
	GetWorldTimerManager().ClearTimer(DeathWeaponDropTimer);
	GetWorldTimerManager().ClearTimer(KnockbackRecoveryTimer);
	GetWorldTimerManager().ClearTimer(ComboResetTimerHandle);
	ResetCombo();
	StopAnimMontage();
	PotionInventoryComponent->DespawnPotion();

	// 래그돌을 해제하고 캡슐 기준의 원래 메시 위치·충돌 복원
	USkeletalMeshComponent* CharacterMesh = GetMesh();
	CharacterMesh->SetAllBodiesSimulatePhysics(false);
	CharacterMesh->SetSimulatePhysics(false);
	CharacterMesh->SetAllBodiesPhysicsBlendWeight(0.f);
	CharacterMesh->SetConstraintProfileForAll(NAME_None, true);
	CharacterMesh->AttachToComponent(GetCapsuleComponent(), FAttachmentTransformRules::KeepRelativeTransform);
	CharacterMesh->SetRelativeTransform(InitialMeshRelativeTransform);
	CharacterMesh->SetCollisionProfileName(InitialMeshCollisionProfile);
	SetActorLocationAndRotation(SpawnTransform.GetLocation(), SpawnTransform.Rotator(), false, nullptr, ETeleportType::TeleportPhysics);
	CharacterMesh->ResetAnimInstanceDynamics(ETeleportType::TeleportPhysics);

	StateComponent->ResetForRespawn();
	bDeathHandled = false;
	bKnockbackRollLocked = false;
	bHasDeathHit = false;
	bEnabledIFrame = false;
	bSprinting = false;
	bFacingEnemy = false;
	OpeningChest.Reset();
	CombatComponent->SetBlockingEnabled(false);
	if (USLAnimInstance* AnimInstance = Cast<USLAnimInstance>(CharacterMesh->GetAnimInstance()))
	{
		AnimInstance->UpdateBlocking(false);
	}

	// 새 장비를 생성하지 않고 사망 시 떨어뜨린 동일 무기를 다시 부착
	if (ASLWeapon* Weapon = CombatComponent->GetMainWeapon(); IsValid(Weapon))
	{
		Weapon->Mesh->SetSimulatePhysics(false);
		Weapon->Mesh->SetCollisionProfileName(DeathWeaponCollisionProfile);
		Weapon->Mesh->SetEnableGravity(bDeathWeaponGravity);
		Weapon->AttachToOwner(CombatComponent->IsCombatEnabled() ? Weapon->GetEquipSocketName() : Weapon->GetUnequipSocketName());
	}

	AttributeComponent->ResetForRespawn();
	PotionInventoryComponent->SetPotionQuantity(PotionQuantity);
	GetCapsuleComponent()->SetCollisionEnabled(InitialCapsuleCollision);
	GetCharacterMovement()->StopMovementImmediately();
	GetCharacterMovement()->ClearAccumulatedForces();
	ConsumeMovementInputVector();
	GetCharacterMovement()->MaxWalkSpeed = NormalSpeed;
	GetCharacterMovement()->SetMovementMode(MOVE_Walking);
}

void ASLCharacter::ApplyDeathImpulse()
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

void ASLCharacter::ImpactEffect(const FVector& Location, bool bBlocked)
{
	// 현재 방어 조건에 따라 방패 타격·일반 피격 효과 선택
	if (bBlocked)
	{
		ShieldBlockingEffect(Location);
	}
	else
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
}

void ASLCharacter::ShieldBlockingEffect(const FVector& Location)
{
	if (BlockingSound)
	{
		UGameplayStatics::PlaySoundAtLocation(GetWorld(), BlockingSound, Location);
	}
	
	if (BlockingParticle)
	{
		UGameplayStatics::SpawnEmitterAtLocation(GetWorld(), BlockingParticle, Location);
	}
}

void ASLCharacter::HitReaction(const AActor* Attacker, bool bBlocked, const EDamageType InDamageType)
{
	check(CombatComponent)
	
	// 현재 방어 조건에 따라 방어 타격·일반 피격 연출 분기
	if (bBlocked)
	{
		// 방어 타격 태그에 등록된 첫 몽타주 조회
		if (UAnimMontage* BlockingMontage = CombatComponent->GetMainWeapon()->GetMontageForTag(SLGameplayTags::Character_Action_BlockingHit))
		{
			PlayAnimMontage(BlockingMontage);
		}
	}
	else
	{
		if (InDamageType == EDamageType::HitBack)
		{
			// 장착 무기의 피격 몽타주 그룹에서 공격자 방향에 대응하는 동작 선택
			if (UAnimMontage* HitReactAnimMontage = CombatComponent->GetMainWeapon()->GetHitReactMontage(Attacker))
			{
				PlayAnimMontage(HitReactAnimMontage);
			}
		}
		else if (InDamageType == EDamageType::KnockBack)
		{
			// 공격자 방향과 무관하게 넉백 태그에 등록된 몽타주 선택
			if (UAnimMontage* HitReactAnimMontage = CombatComponent->GetMainWeapon()->GetMontageForTag(SLGameplayTags::Character_Action_KnockBackHit))
			{
				// 이전 넉백의 회복 예약 제거
				GetWorldTimerManager().ClearTimer(KnockbackRecoveryTimer);

				// 몽타주 재생에 성공한 경우에만 구르기 차단
				bKnockbackRollLocked = PlayAnimMontage(HitReactAnimMontage) > 0.f;
			}
		}
	}
}

bool ASLCharacter::IsMoving() const
{
	if (UCharacterMovementComponent* MovementComp = GetCharacterMovement())
	{
		// 애니메이션과 동일한 최소 속도 기준 및 가속 입력 확인
		return MovementComp->Velocity.Size2D() > 3.f && MovementComp->GetCurrentAcceleration() != FVector::Zero();
	}
	return false;
}

bool ASLCharacter::CanToggleCombat() const
{
	check(StateComponent)
	
	// 장착·해제할 주 무기가 없는 경우 전환 차단
	if (IsValid(CombatComponent->GetMainWeapon()) == false)
	{
		return false;
	}
	
	// 주먹은 별도의 장착·해제 없이 전투 모드 유지
	if (CombatComponent->GetMainWeapon()->GetCombatType() == ECombatType::MeleeFists)
	{
		return false;
	}
	
	// 공격·구르기·일반 행동 진행 중에는 장착·해제 시작 차단
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Attacking);
	CheckTags.AddTag(SLGameplayTags::Character_State_Rolling);
	CheckTags.AddTag(SLGameplayTags::Character_State_GeneralAction);
	
	return StateComponent->IsCurrentStateEqualToAny(CheckTags) == false;
}

void ASLCharacter::Move(const FInputActionValue& Values)
{
	check(StateComponent);

	// 구르기 등 이동이 잠긴 상태에서는 입력 무시
	if (StateComponent->MovementInputEnabled() == false)
	{
		return;
	}

	FVector2D MovementVector = Values.Get<FVector2D>();

	if (Controller != nullptr)
	{
		const FRotator Rotation = Controller->GetControlRotation();
		// 상하 시선(Pitch)을 제외한 카메라 수평 방향
		const FRotator YawRotator(0, Rotation.Yaw, 0);

		// 회전 행렬의 X축: 전방, Y축: 오른쪽
		const FVector ForwardVector = FRotationMatrix(YawRotator).GetUnitAxis(EAxis::X);
		const FVector RightVector = FRotationMatrix(YawRotator).GetUnitAxis(EAxis::Y);

		AddMovementInput(ForwardVector, MovementVector.Y);
		AddMovementInput(RightVector, MovementVector.X);
	}
}

void ASLCharacter::Look(const FInputActionValue& Values)
{
	// 록온 추적 회전과 충돌하지 않도록 수동 시점 입력 차단
	if (TargetingComponent && TargetingComponent->IsLockOn())
	{
		return;
	}
	
	FVector2D LookDirection = Values.Get<FVector2D>();

	if (Controller != nullptr)
	{
		// CameraBoom이 참조하는 ControlRotation 변경
		AddControllerYawInput(LookDirection.X);
		AddControllerPitchInput(LookDirection.Y);
	}
}

void ASLCharacter::Sprinting()
{
	check(AttributeComponent)
	check(CombatComponent)
	
	if (CombatComponent->IsBlockingEnabled())
	{
		return;
	}
	
	// 스태미나 보유 및 이동 중인 경우에만 질주 허용
	if (AttributeComponent->CheckHasEnoughStamina(5.f) && IsMoving())
	{
		// 질주 중 스태미나 회복 중단
		AttributeComponent->ToggleStaminaRegeneration(false);

		GetCharacterMovement()->MaxWalkSpeed = SprintSpeed;
		
		bSprinting = true;

		// Triggered 호출마다 스태미나 차감
		AttributeComponent->DecreaseStamina(0.1f);
	}
	else
	{
		StopSprint();
	}
}

void ASLCharacter::StopSprint()
{
	check(AttributeComponent)
	check(CombatComponent)
	
	if (CombatComponent->IsBlockingEnabled())
	{
		return;
	}
	
	GetCharacterMovement()->MaxWalkSpeed = NormalSpeed;
	
	bSprinting = false;

	// 질주 종료 후 지연 회복 요청
	AttributeComponent->ToggleStaminaRegeneration(true, 1.5f);
}

void ASLCharacter::Rolling()
{
	// 구르기에 필요한 컴포넌트가 항상 존재하는지 검증
	check(AttributeComponent);
	check(StateComponent);
	
	if (!CanRolling())
	{
		return;
	}

	// 필요한 스태미나를 보유한 경우에만 구르기 시작
	if (AttributeComponent->CheckHasEnoughStamina(10.f))
	{
		// 구르기 시작 시 현재 이동 입력을 카메라 기준 수평 방향으로 변환
		if (const APlayerController* PlayerController = Cast<APlayerController>(Controller))
		{
			if (const UEnhancedPlayerInput* PlayerInput = Cast<UEnhancedPlayerInput>(PlayerController->PlayerInput))
			{
				if (MoveAction)
				{
					const FVector2D MovementInput = PlayerInput->GetActionValue(MoveAction).Get<FVector2D>();
					if (!MovementInput.IsNearlyZero())
					{
						const FRotator CameraYaw(0.f, PlayerController->GetControlRotation().Yaw, 0.f);
						const FVector RollDirection = CameraYaw.RotateVector(FVector(MovementInput.Y, MovementInput.X, 0.f));
						// 일반 이동의 회전 보간 없이 입력 방향으로 정렬 후 몽타주 재생
						SetActorRotation(FRotator(0.f, RollDirection.Rotation().Yaw, 0.f));
					}
				}
			}
		}

		// 구르기 처리 중 스태미나 회복 중단
		AttributeComponent->ToggleStaminaRegeneration(false);

		// 몽타주가 끝날 때까지 일반 이동 입력 차단
		StateComponent->ToggleMovementInput(false);

		// 구르기 비용 차감
		AttributeComponent->DecreaseStamina(10.f);

		// 구르기 애니메이션 재생
		PlayAnimMontage(RollingMontage);

		// 다른 시스템에서 확인할 수 있도록 구르기 상태 기록
		StateComponent->SetState(SLGameplayTags::Character_State_Rolling);

		// 구르기 처리 후 지연된 스태미나 회복 요청
		AttributeComponent->ToggleStaminaRegeneration(true, 1.5f);
	}
}

void ASLCharacter::Interact()
{
	if (IsDeath())
	{
		return;
	}

	// 상자 열기가 끝날 때까지 상호작용 입력 차단
	if (OpeningChest.IsValid() && OpeningChest->IsOpening())
	{
		return;
	}

	OpeningChest.Reset();

	const FVector PlayerLocation = GetActorLocation();

	// 범위 안의 열 수 있는 상자 우선 탐색
	ASLChest* BestChest = nullptr;
	float BestChestDistance = InteractionRadius;

	for (TActorIterator<ASLChest> It(GetWorld()); It; ++It)
	{
		ASLChest* Chest = *It;

		if (!IsValid(Chest) || !Chest->CanOpen())
		{
			continue;
		}

		const float Distance = Chest->GetDistanceToBody(PlayerLocation);

		if (Distance <= BestChestDistance)
		{
			BestChest = Chest;
			BestChestDistance = Distance;
		}
	}

	if (BestChest)
	{
		BestChest->Interact(this);

		if (BestChest->IsOpening())
		{
			OpeningChest = BestChest;
		}

		// 같은 입력으로 아이템 획득까지 진행하지 않도록 종료
		return;
	}

	// 열 수 있는 상자가 없으면 주변 픽업 탐색
	TArray<TEnumAsByte<EObjectTypeQuery>> ObjectTypes;
	ObjectTypes.Add(UEngineTypes::ConvertToObjectType(COLLISION_OBJECT_INTERACTION));

	TArray<AActor*> ActorsToIgnore;
	ActorsToIgnore.Add(this);

	TArray<AActor*> Candidates;
	UKismetSystemLibrary::SphereOverlapActors(this, PlayerLocation, InteractionRadius, ObjectTypes, ASLPickupItem::StaticClass(), ActorsToIgnore, Candidates);

	ASLPickupItem* BestItem = nullptr;
	double BestDistanceSquared = FMath::Square(static_cast<double>(InteractionRadius));

	for (AActor* Candidate : Candidates)
	{
		ASLPickupItem* Item = Cast<ASLPickupItem>(Candidate);

		if (!IsValid(Item))
		{
			continue;
		}

		const double DistanceSquared = FVector::DistSquared(PlayerLocation, Item->GetActorLocation());

		if (DistanceSquared <= BestDistanceSquared)
		{
			BestItem = Item;
			BestDistanceSquared = DistanceSquared;
		}
	}

	if (BestItem)
	{
		BestItem->Interact(this);
	}
}

void ASLCharacter::ToggleCombat()
{
	check(CombatComponent);
	check(StateComponent);
	
	if (CombatComponent)
	{
		if (const ASLWeapon* Weapon = CombatComponent->GetMainWeapon())
		{
			if (CanToggleCombat())
			{
				// 전환 동작 중 재입력을 막기 위한 일반 행동 상태 설정
				StateComponent->SetState(SLGameplayTags::Character_State_GeneralAction);
				
				// 현재 전투 모드에 따라 해제 또는 장착 몽타주 선택
				if (CombatComponent->IsCombatEnabled())
				{
					PlayAnimMontage(Weapon->GetMontageForTag(SLGameplayTags::Character_Action_Unequip));
				}
				else
				{
					PlayAnimMontage(Weapon->GetMontageForTag(SLGameplayTags::Character_Action_Equip));

				}
			}
		}
	}
}

void ASLCharacter::AutoToggleCombat()
{
	if (CombatComponent)
	{
		// 비전투 상태의 공격 입력을 무기 장착 요청으로 전환
		if (!CombatComponent->IsCombatEnabled())
		{
			ToggleCombat();
		}
	}
}

void ASLCharacter::Attack()
{
	const FGameplayTag AttackTypeTag = GetAttackPerform();
	
	if (CanPerformAttack(AttackTypeTag))
	{
		ExecuteComboAttack(AttackTypeTag);
	}
}

void ASLCharacter::SpecialAttack()
{
	const FGameplayTag AttackTypeTag = SLGameplayTags::Character_Attack_Special;
	
	if (CanPerformAttack(AttackTypeTag))
	{
		ExecuteComboAttack(AttackTypeTag);
	}
}

void ASLCharacter::HeavyAttack()
{
	const FGameplayTag AttackTypeTag = SLGameplayTags::Character_Attack_Heavy;
	
	if (CanPerformAttack(AttackTypeTag))
	{
		ExecuteComboAttack(AttackTypeTag);
	}
}

void ASLCharacter::LockOnTarget()
{
	TargetingComponent->ToggleLockOn();
}

void ASLCharacter::LeftTarget()
{
	TargetingComponent->SwitchingLockedOnActor(ESwitchingDirection::Left);
}

void ASLCharacter::RightTarget()
{
	TargetingComponent->SwitchingLockedOnActor(ESwitchingDirection::Right);
}

void ASLCharacter::Blocking()
{
	check(CombatComponent)
	check(StateComponent)
	check(AttributeComponent)
	
	if (CombatComponent->GetMainWeapon())
	{
		if (CanPlayerBlock())
		{
			// 실제 방어 유지 중에만 스태미나 회복 중단
			AttributeComponent->ToggleStaminaRegeneration(false);
			// 방어 자세에 맞춰 이동 속도 제한 및 방어 여부 기록
			GetCharacterMovement()->MaxWalkSpeed = BlockingSpeed;
			CombatComponent->SetBlockingEnabled(true);
			
			// 방어 자세를 AnimInstance에 직접 전달하고 캐릭터 상태 갱신
			if (USLAnimInstance* AnimInstance = Cast<USLAnimInstance>(GetMesh()->GetAnimInstance()))
			{
				AnimInstance->UpdateBlocking(true);
				StateComponent->SetState(SLGameplayTags::Character_State_Blocking);
			}
		}
	}
}

void ASLCharacter::BlockingEnd()
{
	check(CombatComponent)
	check(StateComponent)

	// 방어에 진입하지 못한 입력 해제로 다른 행동 상태를 초기화하지 않도록 제한
	if (!CombatComponent->IsBlockingEnabled()) return;
	
	// 방어 입력 종료 후 지연된 스태미나 회복 요청
	AttributeComponent->ToggleStaminaRegeneration(true, 0.5f);
	
	CombatComponent->SetBlockingEnabled(false);
	
	// 방어 애니메이션 해제와 캐릭터 동작 상태 초기화
	if (USLAnimInstance* AnimInstance = Cast<USLAnimInstance>(GetMesh()->GetAnimInstance()))
	{
		AnimInstance->UpdateBlocking(false);
		if (StateComponent->GetCurrentState() == SLGameplayTags::Character_State_Blocking)
		{
			StateComponent->ClearState();
		}
	}
	
	GetCharacterMovement()->MaxWalkSpeed = NormalSpeed;
}

void ASLCharacter::Parrying()
{
	check(StateComponent)
	check(AttributeComponent)
	check(CombatComponent)
	
	if (CanPerformParry())
	{
		if (const ASLWeapon* MainWeapon = CombatComponent->GetMainWeapon())
		{
			UAnimMontage* ParryingMontage = MainWeapon->GetMontageForTag(SLGameplayTags::Character_State_Parrying);	
			
			// 패링 동작 중 일반 이동 입력과 스태미나 회복을 막고 비용 차감
			StateComponent->ToggleMovementInput(false);
			AttributeComponent->ToggleStaminaRegeneration(false);
			AttributeComponent->DecreaseStamina(10.f);
			
			// 패링 동작 재생; 판정 구간은 AnimNotifyState_SLParry로 별도 지정
			PlayAnimMontage(ParryingMontage);
			
			// 패링 시도 후 스태미나 회복 재개 예약
			AttributeComponent->ToggleStaminaRegeneration(true, 1.5f);
		}
	}
}

void ASLCharacter::Consume()
{
	check(StateComponent)

	if (!CanDrinkPotion() || !IsValid(DrinkingMontage)) return;

	const ASLWeapon* Weapon = CombatComponent->GetMainWeapon();
	if (CombatComponent->IsCombatEnabled() && IsValid(Weapon) && Weapon->GetCombatType() != ECombatType::MeleeFists)
	{
		UAnimInstance* AnimInstance = GetMesh()->GetAnimInstance();
		UAnimMontage* UnequipMontage = Weapon->GetMontageForTag(SLGameplayTags::Character_Action_Unequip);
		if (!IsValid(AnimInstance) || !IsValid(UnequipMontage)) return;

		StateComponent->SetState(SLGameplayTags::Character_State_GeneralAction);
		if (PlayAnimMontage(UnequipMontage) <= 0.f)
		{
			StateComponent->ClearState();
			return;
		}

		// 무장 해제가 정상 종료된 경우에만 음용 연결, 피격·사망에 의한 중단은 취소
		FOnMontageEnded OnUnequipEnded;
		OnUnequipEnded.BindWeakLambda(this, [this](UAnimMontage* Montage, bool bInterrupted)
		{
			if (bInterrupted || IsDeath() || CombatComponent->IsCombatEnabled()) return;
			if (StateComponent->GetCurrentState() == SLGameplayTags::Character_State_GeneralAction) StateComponent->ClearState();
			Consume();
		});
		AnimInstance->Montage_SetEndDelegate(OnUnequipEnded, UnequipMontage);
		return;
	}

	// 실제 수량 차감과 회복은 기존 음용 애니메이션의 Notify에서 처리
	StateComponent->SetState(SLGameplayTags::Character_State_DrinkingPotion);
	if (PlayAnimMontage(DrinkingMontage) <= 0.f) StateComponent->ClearState();
}

FGameplayTag ASLCharacter::GetAttackPerform() const
{
	if (IsSprinting())
	{
		return SLGameplayTags::Character_Attack_Running;
	}
	
	return SLGameplayTags::Character_Attack_Light;
}

bool ASLCharacter::CanPerformAttack(const FGameplayTag& AttackTypeTag) const
{
	check(StateComponent);
	check(CombatComponent);
	check(AttributeComponent);
	
	if (IsValid(CombatComponent->GetMainWeapon()) == false)
	{
		return false;
	}
	
	// 패링·포션 음용을 포함한 공격 제한 상태 구성
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Rolling);
	CheckTags.AddTag(SLGameplayTags::Character_State_GeneralAction);
	CheckTags.AddTag(SLGameplayTags::Character_State_Hit);
	CheckTags.AddTag(SLGameplayTags::Character_State_Blocking);
	CheckTags.AddTag(SLGameplayTags::Character_State_Parrying);
	CheckTags.AddTag(SLGameplayTags::Character_State_DrinkingPotion);
	
	// 공격 상태는 콤보 입력을 위해 허용하고 전투 모드·행동 제한·스태미나 확인
	const float StaminaCost = CombatComponent->GetMainWeapon()->GetStaminaCost(AttackTypeTag);
	
	return StateComponent->IsCurrentStateEqualToAny(CheckTags) == false
		&& CombatComponent->IsCombatEnabled()
		&& AttributeComponent->CheckHasEnoughStamina(StaminaCost);
}

void ASLCharacter::DoAttack(const FGameplayTag& AttackTypeTag)
{
	check(StateComponent);
	check(AttributeComponent);
	check(CombatComponent);
	
	if (const ASLWeapon* Weapon = CombatComponent->GetMainWeapon())
	{
		// 공격 중 일반 이동을 막고 후속 콤보·피해량 계산에 사용할 공격 종류 기록
		StateComponent->SetState(SLGameplayTags::Character_State_Attacking);
		StateComponent->ToggleMovementInput(false);
		CombatComponent->SetLastAttackType(AttackTypeTag);
		
		AttributeComponent->ToggleStaminaRegeneration(false);
		
		UAnimMontage* Montage = Weapon->GetMontageForTag(AttackTypeTag, ComboCounter);
		if (!Montage)
		{
			// 현재 순서의 몽타주가 없으면 같은 공격 종류의 첫 몽타주로 재조회
			ComboCounter = 0;
			Montage = Weapon->GetMontageForTag(AttackTypeTag, ComboCounter);
		}
		
		PlayAnimMontage(Montage);
	
		// 공격 종류별 스태미나 차감 후 지연 회복 예약
		const float StaminaCost = Weapon->GetStaminaCost(AttackTypeTag);
		AttributeComponent->DecreaseStamina(StaminaCost);
		AttributeComponent->ToggleStaminaRegeneration(true);
	}
}

void ASLCharacter::ExecuteComboAttack(const FGameplayTag& AttackTypeTag)
{
	if (StateComponent->GetCurrentState() != SLGameplayTags::Character_State_Attacking)
	{
		if (bComboSequenceRunning && bCanComboInput == false)
		{
			// 애니메이션은 끝났지만 아직 콤보 시퀀스가 유효할 때 -> 추가 입력 기회
			ComboCounter++;
			UE_LOG(LogTemp, Warning, TEXT("Additional input : Combo Counter == %d"), ComboCounter);
		}
		else
		{
			UE_LOG(LogTemp, Warning, TEXT(">>> Combo Sequence Started <<<"));
			ResetCombo();
			bComboSequenceRunning = true;
		}
		
		DoAttack(AttackTypeTag);
		// 후속 공격 도중 이전 공격의 예약된 콤보 초기화 방지
		GetWorld()->GetTimerManager().ClearTimer(ComboResetTimerHandle);
	}
	else if (bCanComboInput)
	{
		// 입력 허용 구간에서 받은 후속 공격을 구간 종료 시 실행하도록 예약
		bSavedComboInput = true;
	}
}

void ASLCharacter::ResetCombo()
{
	UE_LOG(LogTemp, Warning, TEXT("Combo Reset"));
	
	bComboSequenceRunning = false;
	bCanComboInput = false;
	bSavedComboInput = false;
	ComboCounter = 0;
}

bool ASLCharacter::CanPlayerBlock() const
{
	check(StateComponent)
	check(CombatComponent)
	check(AttributeComponent)
	
	if (IsSprinting())
	{
		return false;
	}
	
	ASLWeapon* Weapon = CombatComponent->GetMainWeapon();
	if (!IsValid(Weapon))
	{
		return false;
	}
	
	ASLShield* Shield = CombatComponent->GetShield();
	if (!IsValid(Shield))
	{
		return false;
	}
	
	// 공격·일반 행동·피격·구르기·패링·포션 음용 중 방어 진입 차단
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Attacking);
	CheckTags.AddTag(SLGameplayTags::Character_State_GeneralAction);
	CheckTags.AddTag(SLGameplayTags::Character_State_Hit);
	CheckTags.AddTag(SLGameplayTags::Character_State_Rolling);
	CheckTags.AddTag(SLGameplayTags::Character_State_Parrying);
	CheckTags.AddTag(SLGameplayTags::Character_State_DrinkingPotion);
	
	// 검·방패 전투 스타일에서 방어에 필요한 최소 스태미나 확인
	return StateComponent->IsCurrentStateEqualToAny(CheckTags) == false &&
		Weapon->GetCombatType() == ECombatType::SwordShield &&
		AttributeComponent->CheckHasEnoughStamina(1.f);
}

bool ASLCharacter::CanPerformBlocking() const
{
	check(CombatComponent)
	check(AttributeComponent)
	
	return bFacingEnemy && CombatComponent->IsBlockingEnabled() && AttributeComponent->CheckHasEnoughStamina(20.f);
}

bool ASLCharacter::CanPerformParry() const
{
	check(StateComponent)
	check(AttributeComponent)
	check(CombatComponent)
	
	// 주 무기와 방패가 모두 장착된 경우에만 패링 허용
	ASLWeapon* MainWeapon = CombatComponent->GetMainWeapon();
	if (!IsValid(MainWeapon))
	{
		return false;
	}
	
	ASLShield* Shield = CombatComponent->GetShield();
	if (!IsValid(Shield))
	{
		return false;
	}

	// 다른 행동·사망 상태와 패링 판정 구간에서 패링 진입 차단
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Attacking);
	CheckTags.AddTag(SLGameplayTags::Character_State_Rolling);
	CheckTags.AddTag(SLGameplayTags::Character_State_GeneralAction);
	CheckTags.AddTag(SLGameplayTags::Character_State_Hit);
	CheckTags.AddTag(SLGameplayTags::Character_State_Blocking);
	CheckTags.AddTag(SLGameplayTags::Character_State_Death);
	CheckTags.AddTag(SLGameplayTags::Character_State_Parrying);
	CheckTags.AddTag(SLGameplayTags::Character_State_DrinkingPotion);
	
	// 검·방패 전투 스타일과 패링 진입용 최소 스태미나 확인
	return StateComponent->IsCurrentStateEqualToAny(CheckTags) == false &&
		MainWeapon->GetCombatType() == ECombatType::SwordShield &&
		AttributeComponent->CheckHasEnoughStamina(1.f);
}

bool ASLCharacter::CanRolling() const
{
	if (bKnockbackRollLocked)
	{
		return false;
	}
	
	// 구르기 재입력과 일반 행동·포션 음용 중 구르기 진입 차단
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Rolling);
	CheckTags.AddTag(SLGameplayTags::Character_State_GeneralAction);
	CheckTags.AddTag(SLGameplayTags::Character_State_DrinkingPotion);

	return StateComponent->IsCurrentStateEqualToAny(CheckTags) == false;
}

bool ASLCharacter::ParriedAttackSucceed() const
{
	check(StateComponent)
	
	// NotifyState의 패링 판정 상태와 이번 피격에서 계산한 공격자 방향을 함께 확인
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Parrying);
	
	return StateComponent->IsCurrentStateEqualToAny(CheckTags) && bFacingEnemy;
}

bool ASLCharacter::CanDrinkPotion() const
{
	check(StateComponent)
	check(PotionInventoryComponent)
	check(CombatComponent)

	// 포션 음용을 시작할 수 없는 행동·사망 상태 목록
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Attacking);
	CheckTags.AddTag(SLGameplayTags::Character_State_Blocking);
	CheckTags.AddTag(SLGameplayTags::Character_State_Death);
	CheckTags.AddTag(SLGameplayTags::Character_State_GeneralAction);
	CheckTags.AddTag(SLGameplayTags::Character_State_Hit);
	CheckTags.AddTag(SLGameplayTags::Character_State_Parrying);
	CheckTags.AddTag(SLGameplayTags::Character_State_Rolling);
	CheckTags.AddTag(SLGameplayTags::Character_State_DrinkingPotion);

	return PotionInventoryComponent->GetPotionQuantity() > 0 && StateComponent->IsCurrentStateEqualToAny(CheckTags) == false;
}

void ASLCharacter::InterruptWhileDrinking() const
{
	check(StateComponent)

	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_DrinkingPotion);

	if (StateComponent->IsCurrentStateEqualToAny(CheckTags))
	{
		if (PotionInventoryComponent)
		{
			PotionInventoryComponent->DespawnPotion();
		}
	}
}

void ASLCharacter::EnableComboWindow()
{
	bCanComboInput = true;
	UE_LOG(LogTemp, Warning, TEXT("Combo Window Opened: Combo Counter == %d"), ComboCounter);
}

void ASLCharacter::DisableComboWindow()
{
	check(CombatComponent);
	
	bCanComboInput = false;
	
	// 예약된 입력이 있으면 마지막 공격 종류를 유지한 채 다음 콤보 실행
	if (bSavedComboInput)
	{
		bSavedComboInput = false;
		ComboCounter++;
		UE_LOG(LogTemp, Warning, TEXT("Combo Window Closed: Advancing to next combo == %d"), ComboCounter);
		DoAttack(CombatComponent->GetLastAttackType());
	}
	else
	{
		UE_LOG(LogTemp, Warning, TEXT("Combo Window Closed: No input received"));
	}
}

void ASLCharacter::AttackFinished(const float ComboResetDelay)
{
	UE_LOG(LogTemp, Warning, TEXT("Attack Finished"));
	
	if (StateComponent)
	{
		StateComponent->ToggleMovementInput(true);
	}
	// 공격 종료 후에도 잠시 후속 입력을 허용한 뒤 콤보 초기화
	GetWorld()->GetTimerManager().SetTimer(ComboResetTimerHandle, this, &ThisClass::ResetCombo, ComboResetDelay, false);
}

void ASLCharacter::ActivateWeaponCollision(EWeaponCollisionType WeaponCollisionType)
{
	if (CombatComponent)
	{
		// Notify에서 지정한 주·보조 판정의 활성화 요청을 현재 주 무기에 전달
		CombatComponent->GetMainWeapon()->ActivateCollision(WeaponCollisionType);
	}
}

void ASLCharacter::DeactivateWeaponCollision(EWeaponCollisionType WeaponCollisionType)
{
	// Notify 구간 종료에 맞춰 지정된 판정만 중단
	CombatComponent->GetMainWeapon()->DeactivateCollision(WeaponCollisionType);
}

void ASLCharacter::ToggleIFrames(const bool bEnabled)
{
	bEnabledIFrame = bEnabled;
}

void ASLCharacter::OnKnockdownLanded()
{
	if (!bKnockbackRollLocked || bDeathHandled)
	{
		return;
	}

	GetWorldTimerManager().ClearTimer(KnockbackRecoveryTimer);

	// 가장자리 피격 등 추가 대기가 없으면 즉시 구르기 허용
	if (KnockbackRecoveryDelay <= 0.f)
	{
		UnlockKnockbackRoll();
		return;
	}

	// 넘어짐 완료 시점부터 거리별 추가 대기 시작
	GetWorldTimerManager().SetTimer(KnockbackRecoveryTimer,this,&ASLCharacter::UnlockKnockbackRoll,KnockbackRecoveryDelay,false);
}

void ASLCharacter::UnlockKnockbackRoll()
{
	GetWorldTimerManager().ClearTimer(KnockbackRecoveryTimer);
	bKnockbackRollLocked = false;
}
