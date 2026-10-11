#pragma once

#include "NativeGameplayTags.h"

// 캐릭터 상태와 행동을 식별하는 네이티브 GameplayTag 선언
namespace SLGameplayTags
{
	// 공격 동작 진행 중
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Attacking);
	// 구르기 동작 진행 중
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Rolling);
	// 장착·해제 등 일반 행동 진행 상태
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_GeneralAction);
	// 피격 상태
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Hit);
	// 체력 소진 후 기록할 사망 상태
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Death);
	// 방어 자세 유지 상태
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Blocking);
	// 패링을 시도하고 있는 상태 (플레이어 기준)
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Parrying);
	// 패링을 당한 상태 (적 기준)
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Parried);
	// 피격으로 발생한 스턴 상태
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Stunned);
	// 포션을 마시고 있는 상태
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_DrinkingPotion);
	
	// 장착 행동 식별 및 몽타주 그룹 조회용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Action_Equip);
	// 장착 해제 행동 식별 및 몽타주 그룹 조회용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Action_Unequip);
	// 무기 데이터 에셋의 방향별 피격 몽타주 그룹 조회용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Action_HitReaction);
	// 무기 데이터 에셋의 방어 몽타주 조회용 태그
    UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Action_BlockingHit);
	// 무기 데이터 에셋의 패링 몽타주 조회용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Action_ParriedHit);
	// 무기 데이터 에셋의 넉백 피격 몽타주 조회용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Action_KnockBackHit);
	
	// 일반공격용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Attack_Light);
	// 질주공격용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Attack_Running);
	// 특수공격용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Attack_Special);
	// 강공격용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Attack_Heavy);
	// 공중공격용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Attack_Air);
}
