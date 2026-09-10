#include "SLGameplayTags.h"

namespace SLGameplayTags
{
	// 현재 동작 상태를 나타내는 태그 등록; C++ 변수와 태그 경로 연결
	UE_DEFINE_GAMEPLAY_TAG(Character_State_Attacking, "Character.State.Attacking");
	UE_DEFINE_GAMEPLAY_TAG(Character_State_Rolling, "Character.State.Rolling");
	UE_DEFINE_GAMEPLAY_TAG(Character_State_GeneralAction, "Character.State.Character_State_GeneralAction");
	
	// AttributeComponent의 체력 소진 처리에서 사용할 사망 태그
	UE_DEFINE_GAMEPLAY_TAG(Character_State_Death, "Character.State.Character_State_Death");
	
	// 수행할 행동을 구분하는 태그 등록
	UE_DEFINE_GAMEPLAY_TAG(Character_Action_Equip, "Character.Action.Equip");
	UE_DEFINE_GAMEPLAY_TAG(Character_Action_Unequip, "Character.Action.Unequip");
	
	// 공격의 종류를 구분하는 태그 등록
	UE_DEFINE_GAMEPLAY_TAG(Character_Attack_Light, "Character.Attack.Light");
	UE_DEFINE_GAMEPLAY_TAG(Character_Attack_Running, "Character.Attack.Running");
	UE_DEFINE_GAMEPLAY_TAG(Character_Attack_Special, "Character.Attack.Special");
	UE_DEFINE_GAMEPLAY_TAG(Character_Attack_Heavy, "Character.Attack.Heavy");
}
