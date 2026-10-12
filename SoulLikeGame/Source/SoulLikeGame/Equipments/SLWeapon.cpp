#include "Equipments/SLWeapon.h"

#include "SLGameplayTags.h"
#include "SLShield.h"
#include "Animation/SLAnimInstance.h"
#include "Character/SLCharacter.h"
#include "Components/SLCombatComponent.h"
#include "Data/SLMontageActionData.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMathLibrary.h"
#include "Particles/ParticleSystemComponent.h"

void ASLWeapon::BeginPlay()
{
	Super::BeginPlay();

	if (!Mesh)
	{
		return;
	}

	// 드롭 이후 회전 감쇠
	Mesh->SetAngularDamping(2.f);

	// 드롭 이후 이동 감쇠
	Mesh->SetLinearDamping(0.2f);

	// 질량 증가 비교 시 활성화: 자동 계산 질량의 2배
	Mesh->SetMassScale(NAME_None, 2.f);
}

ASLWeapon::ASLWeapon()
{
	// 주·보조 무기의 타격 대상을 각각 검출할 컴포넌트 생성
	WeaponCollision = CreateDefaultSubobject<USLWeaponCollisionComponent>("MainCollision");
	SecondWeaponCollision = CreateDefaultSubobject<USLWeaponCollisionComponent>("SecondCollision");

	// 타격 알림을 무기의 데미지 처리 함수에 연결
	WeaponCollision->OnHitActor.AddUObject(this, &ThisClass::OnHitActor);
	SecondWeaponCollision->OnHitActor.AddUObject(this, &ThisClass::OnHitActor);
	
	// 공격 태그별 기본 스태미나 비용 설정
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Light, 7.f);
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Running, 12.f);
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Special, 15.f);
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Heavy, 20.f);
	
	// 기본 데미지보다 강한 공격에 적용할 배율 등록
	DamageMultiplierMap.Add(SLGameplayTags::Character_Attack_Heavy, 1.8f);
	DamageMultiplierMap.Add(SLGameplayTags::Character_Attack_Running, 1.8f);
	DamageMultiplierMap.Add(SLGameplayTags::Character_Attack_Special, 2.1f);
	
	// 무기 메시를 기준으로 소켓을 조회할 잔상 컴포넌트
	WeaponTrail = CreateDefaultSubobject<UParticleSystemComponent>(TEXT("WeaponTrail"));

	WeaponTrail->SetupAttachment(Mesh);
	WeaponTrail->SetAutoActivate(false);
	WeaponTrail->bAutoDestroy = false;
}

void ASLWeapon::BeginWeaponTrail()
{
	if (!IsValid(WeaponTrail) || !IsValid(Mesh) || !IsValid(WeaponTrail->Template))
	{
		return;
	}

	// 무기에 두 소켓이 모두 있을 때만 잔상 생성
	if (!Mesh->DoesSocketExist(TrailStartSocket) || !Mesh->DoesSocketExist(TrailEndSocket))
	{
		return;
	}

	WeaponTrail->BeginTrails(TrailStartSocket,TrailEndSocket,ETrailWidthMode_FromCentre,1.0f);
}

void ASLWeapon::EndWeaponTrail()
{
	if (IsValid(WeaponTrail))
	{
		WeaponTrail->EndTrails();
	}
}

void ASLWeapon::EquipItem()
{
	Super::EquipItem();
	
	// Owner 지정이 완료된 상태에서 전투 컴포넌트 조회
	CombatComponent = GetOwner()->GetComponentByClass<USLCombatComponent>();
	
	if (CombatComponent)
	{
		// 이 무기를 소유 캐릭터의 주 무기로 등록
		CombatComponent->SetWeapon(this);
		
		// 전투 모드이면 장착 소켓, 비전투 모드이면 보관 소켓 선택
		const FName AttachSocket = CombatComponent->IsCombatEnabled() ? EquipSocketName : UnequipSocketName;
		// 선택한 소켓으로 무기 배치
		AttachToOwner(AttachSocket);
		
		// 주 판정에서 소켓 위치를 조회할 무기 메시 설정
		WeaponCollision->SetWeaponMesh(Mesh);
		
		// 장착한 무기의 전투 스타일을 소유 캐릭터의 AnimInstance에 반영
		if (ACharacter* OwnerCharacter = Cast<ACharacter>(GetOwner()))
		{
			if (USLAnimInstance* Anim = Cast<USLAnimInstance>(OwnerCharacter->GetMesh()->GetAnimInstance()))
			{
				Anim->UpdateCombatMode(CombatType);
			}
		}
		
		// 무기를 소유한 OwnerActor를 충돌에서 무시
		WeaponCollision->AddIgnoredActor(GetOwner());
		
		// 새 무기가 검·방패 스타일이고 전투 모드인 경우에만 기존 방패를 장착 위치로 배치
		if (ASLShield* Shield = CombatComponent->GetShield())
		{
			FName ShieldAttachSocket = Shield->GetUnequipSocketName();
			
			if (CombatType == ECombatType::SwordShield)
			{
				if (CombatComponent->IsCombatEnabled())
				{
					ShieldAttachSocket = Shield->GetEquipSocketName();
				}
			}
			
			Shield->AttachToOwner(ShieldAttachSocket);
		}
	}
}

UAnimMontage* ASLWeapon::GetMontageForTag(const FGameplayTag& Tag, const int32 Index) const
{
	// 지정된 데이터 에셋에 몽타주 조회 위임
	return MontageActionData->GetMontageForTag(Tag, Index);
}

UAnimMontage* ASLWeapon::GetRandomMontageForTag(const FGameplayTag& Tag) const
{
	// 무기별 데이터 에셋에 몽타주 선택 위임
	return MontageActionData->GetRandomMontageForTag(Tag);
}

UAnimMontage* ASLWeapon::GetHitReactMontage(const AActor* Attacker) const
{
	// 맞은 캐릭터 위치에서 공격자 방향 계산
	const FRotator LookAtRotation = UKismetMathLibrary::FindLookAtRotation(GetOwner()->GetActorLocation(), Attacker->GetActorLocation());

	// 피격 캐릭터 회전에서 공격자 방향을 뺀 각도 계산; 양의 Yaw는 왼쪽, 음의 Yaw는 오른쪽
	const FRotator DeltaRotation = UKismetMathLibrary::NormalizedDeltaRotator(GetOwner()->GetActorRotation(), LookAtRotation);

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
	
	// HitReaction 그룹에서 방향별 몽타주 조회; 좌우 모션 연결은 배열의 좌우 항목을 교차 적용
	UAnimMontage* SelectedMontage = nullptr;
	switch (HitDirection)
	{
	case EHitDirection::Front:
		SelectedMontage = GetMontageForTag(SLGameplayTags::Character_Action_HitReaction, 0);
		break;
	case EHitDirection::Back:
		SelectedMontage = GetMontageForTag(SLGameplayTags::Character_Action_HitReaction, 1);;
		break;
	case EHitDirection::Right:
		SelectedMontage = GetMontageForTag(SLGameplayTags::Character_Action_HitReaction, 2);;
		break;
	case EHitDirection::Left:
		SelectedMontage = GetMontageForTag(SLGameplayTags::Character_Action_HitReaction, 3);;
		break;
	}
	
	return SelectedMontage;
}

float ASLWeapon::GetStaminaCost(const FGameplayTag& InTag) const
{
	if (StaminaCostMap.Contains(InTag))
	{
		return StaminaCostMap[InTag];
	}
	
	// 비용이 등록되지 않은 공격은 스태미나 소비 없음
	return 0.f;
}

float ASLWeapon::GetAttackDamage() const
{
	if (const AActor* OwnerActor = GetOwner())
	{
		// 전투 컴포넌트에 기록된 마지막 공격 종류로 배율 선택
		const FGameplayTag LastAttackType = CombatComponent->GetLastAttackType();
		
		if (DamageMultiplierMap.Contains(LastAttackType))
		{
			const float Multiplier = DamageMultiplierMap[LastAttackType];
			return BaseDamage * Multiplier;
		}
	}
	
	// 배율이 등록되지 않은 공격은 기본 데미지 사용
	return BaseDamage;
}

void ASLWeapon::ActivateCollision(EWeaponCollisionType InCollisionType)
{
	// 선택된 판정만 활성화; None은 기존 상태 유지
	switch (InCollisionType)
	{
	case EWeaponCollisionType::MainCollision:
		WeaponCollision->TurnOnCollision();
		break;
	case EWeaponCollisionType::SecondCollision:
		SecondWeaponCollision->TurnOnCollision();
		break;
	}
}

void ASLWeapon::DeactivateCollision(EWeaponCollisionType InCollisionType)
{
	// 선택된 판정만 비활성화; 다른 판정에는 영향 없음
	switch (InCollisionType)
	{
	case EWeaponCollisionType::MainCollision:
		WeaponCollision->TurnOffCollision();
		break;
	case EWeaponCollisionType::SecondCollision:
		SecondWeaponCollision->TurnOffCollision();
		break;
	}
}

void ASLWeapon::OnHitActor(const FHitResult& Hit)
{
	AActor* TargetActor = Hit.GetActor();
	
	// 공격자 정면 방향을 데미지 방향으로 전달
	FVector DamageDirection = GetOwner()->GetActorForwardVector();
	
	// 공격 종류에 따른 최종 데미지 계산
	float AttackDamage = GetAttackDamage();
	
	// 소유자의 컨트롤러를 가해 주체로, 무기를 데미지 발생 액터로 전달
	UGameplayStatics::ApplyPointDamage(
		TargetActor,
		AttackDamage,
		DamageDirection,
		Hit,
		GetOwner()->GetInstigatorController(),
		this,
		nullptr
	);
}
