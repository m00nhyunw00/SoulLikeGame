#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "SLPotionWidget.generated.h"

class UTextBlock;
// 포션 보유 수량을 텍스트로 표시하는 HUD 하위 위젯
UCLASS()
class SOULLIKEGAME_API USLPotionWidget : public UUserWidget
{
	GENERATED_BODY()
	
protected:
	// 포션 수량을 표시할 WBP의 동명 TextBlock 바인딩
	UPROPERTY(meta=(BindWidget), BlueprintReadWrite)
	UTextBlock* PotionQuantityText;
	
public:
	void SetPotionQuantity(const int InAmount) const;
};
