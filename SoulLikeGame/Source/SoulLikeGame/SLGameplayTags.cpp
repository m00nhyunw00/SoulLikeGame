#include "SLGameplayTags.h"

namespace SLGameplayTags
{
	// 현재 동작 상태를 나타내는 태그 등록; C++ 변수와 태그 경로 연결
	UE_DEFINE_GAMEPLAY_TAG(Character_State_Attacking, "Character.State.Attacking");
	UE_DEFINE_GAMEPLAY_TAG(Character_State_Rolling, "Character.State.Rolling");
	UE_DEFINE_GAMEPLAY_TAG(Character_State_GeneralAction, "Character.State.Character_State_GeneralAction");
	
	// 수행할 행동을 구분하는 태그 등록
	UE_DEFINE_GAMEPLAY_TAG(Character_Action_Equip, "Character.Action.Equip");
	UE_DEFINE_GAMEPLAY_TAG(Character_Action_Unequip, "Character.Action.Unequip");
}
