#include "Equipments/SLWeapon.h"

#include "SLGameplayTags.h"
#include "Components/SLCombatComponent.h"
#include "Data/SLMontageActionData.h"

ASLWeapon::ASLWeapon()
{
	// 공격별 소모 스태미나값 Set
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Light, 7.f);
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Running, 12.f);
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Special, 15.f);
	StaminaCostMap.Add(SLGameplayTags::Character_Attack_Heavy, 20.f);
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
	
	return 0.f;
}
