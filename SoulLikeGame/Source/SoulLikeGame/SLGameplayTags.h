#pragma once

#include "NativeGameplayTags.h"

// 캐릭터 동작 상태를 나타내는 네이티브 GameplayTag 선언
namespace SLGameplayTags
{
	// 공격 동작 진행 중
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Attacking);

	// 구르기 동작 진행 중
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Character_State_Rolling);
}
