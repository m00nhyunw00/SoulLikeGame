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
	
	// 장착 행동 식별 및 몽타주 그룹 조회용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Action_Equip);
	// 장착 해제 행동 식별 및 몽타주 그룹 조회용 태그
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_Action_Unequip);


}
