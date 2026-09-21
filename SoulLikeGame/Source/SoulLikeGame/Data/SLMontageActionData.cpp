#include "Data/SLMontageActionData.h"

UAnimMontage* USLMontageActionData::GetMontageForTag(const FGameplayTag& GroupTag, const int32 Index) const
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

UAnimMontage* USLMontageActionData::GetRandomMontageForTag(const FGameplayTag& GroupTag) const
{
	if (MontageGroupMap.Contains(GroupTag))
	{
		const FSLMontageGroup& MontageGroup = MontageGroupMap[GroupTag];
		
		// 랜덤 Index
		const int32 RandomIndex = FMath::RandRange(0, MontageGroup.Animations.Num() - 1);
		
		// 기존 인덱스 조회 함수의 빈 목록·배열 상한 검사 재사용
		return GetMontageForTag(GroupTag, RandomIndex);
	}
	
	return nullptr;
}
