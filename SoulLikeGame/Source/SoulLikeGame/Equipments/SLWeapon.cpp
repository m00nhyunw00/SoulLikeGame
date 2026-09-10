#include "Equipments/SLWeapon.h"

#include "SLGameplayTags.h"
#include "Components/SLCombatComponent.h"
#include "Data/SLMontageActionData.h"
#include "Kismet/GameplayStatics.h"

ASLWeapon::ASLWeapon()
{
	// 타격 대상 검출용 컴포넌트 생성
	WeaponCollision = CreateDefaultSubobject<USLWeaponCollisionComponent>("WeaponCollision");
	// 타격 알림을 무기의 데미지 처리 함수에 연결
	WeaponCollision->OnHitActor.AddUObject(this, &ThisClass::OnHitActor);
	
	// 공격 태그별 기본 스태미나 비용 설정
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Light, 7.f);
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Running, 12.f);
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Special, 15.f);
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Heavy, 20.f);
	
	// 기본 데미지보다 강한 공격에 적용할 배율 등록
	DamageMultiplierMap.Add(SLGameplayTags::Character_Attack_Heavy, 1.8f);
	DamageMultiplierMap.Add(SLGameplayTags::Character_Attack_Running, 1.8f);
	DamageMultiplierMap.Add(SLGameplayTags::Character_Attack_Special, 2.1f);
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
		
		// 무기의 충돌 트레이스 컴포넌트에 무기 매쉬 컴포넌트를 설정
		WeaponCollision->SetWeaponMesh(Mesh);
		
		// 무기를 소유한 OwnerActor를 충돌에서 무시
		WeaponCollision->AddIgnoredActor(GetOwner());
	}
}

UAnimMontage* ASLWeapon::GetMontageForTag(const FGameplayTag& Tag, const int32 Index) const
{
	// 지정된 데이터 에셋에 몽타주 조회 위임
	return MontageActionData->GetMontageForTag(Tag, Index);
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
