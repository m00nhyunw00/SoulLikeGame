#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "Engine/DataAsset.h"
#include "SLMontageActionData.generated.h"

// 하나의 태그에 대응하는 몽타주 목록
USTRUCT(BlueprintType)
struct FSLMontageGroup
{
	GENERATED_BODY()
	
public:
	// 조회 시 Index로 선택할 몽타주 배열
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TArray<UAnimMontage*> Animations;
};
/** GameplayTag별 몽타주 목록을 에셋으로 관리하는 데이터 클래스 */
UCLASS()
class SOULLIKEGAME_API USLMontageActionData : public UPrimaryDataAsset
{
	GENERATED_BODY()
	
protected:
	// 태그를 키로 몽타주 그룹 조회
	// UPROPERTY의 직접 중첩 컨테이너 제약을 피하기 위해 배열을 USTRUCT로 감싸 구성
	UPROPERTY(EditAnywhere, BlueprintReadWrite, DisplayName = "Montage Groups")
	TMap<FGameplayTag, FSLMontageGroup> MontageGroupMap;
	
public:
	// 태그와 배열 인덱스로 몽타주 조회; Index는 0 이상을 전제로 사용
	UAnimMontage* GetMontageForTag(const FGameplayTag& GroupTag, const int32 Index) const;
	// 태그의 몽타주 목록에서 무작위 조회; 태그 미등록 시 nullptr 반환
	UAnimMontage* GetRandomMontageForTag(const FGameplayTag& GroupTag) const;
};
