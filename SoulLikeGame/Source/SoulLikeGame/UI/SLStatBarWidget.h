#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
// Unreal Header Tool 생성 코드. 항상 마지막 include로 유지
#include "SLStatBarWidget.generated.h"

// 헤더 의존성을 줄이기 위한 전방 선언
class UProgressBar;

/** Attribute 비율을 ProgressBar로 표시하는 공용 상태 바 */
UCLASS()
class SOULLIKEGAME_API USLStatBarWidget : public UUserWidget
{
	GENERATED_BODY()
	
protected:
	// 동일한 이름의 WBP ProgressBar와 자동 바인딩
	UPROPERTY(meta=(BindWidget),BlueprintReadWrite)
	UProgressBar* StatBar;
	
public:
	// 위젯 용도에 따라 지정할 바 채우기 색상
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="StatBar")
	FLinearColor FillColorAndOpacity = FLinearColor::Red;
	
public:
	USLStatBarWidget(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());
	
public:
	virtual void NativePreConstruct() override;
	
public:
	// 0~1 범위의 Attribute 비율 반영
	void SetRatio(float Ratio) const;
};
