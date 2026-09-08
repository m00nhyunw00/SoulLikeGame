#include "Data/SLMontageActionData.h"

UAnimMontage* USLMontageActionData::GetMontageForTag(const FGameplayTag& GroupTag, const int32 Index)
{
	// 등록된 태그에 해당하는 몽타주 그룹 탐색
	if (MontageGroupMap.Contains(GroupTag))
	{
		const FSLMontageGroup& MontageGroup = MontageGroupMap[GroupTag];
		
		// 배열이 비어 있거나 인덱스가 상한을 벗어나는 경우 제외
		if (MontageGroup.Animations.Num() > 0 && MontageGroup.Animations.Num() > Index)
		{
			return MontageGroup.Animations[Index];
		}
	}
	
	// 태그가 없거나 위 조건을 만족하지 못하면 조회 실패 반환
	return nullptr;
}
