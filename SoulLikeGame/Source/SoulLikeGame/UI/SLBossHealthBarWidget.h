#pragma once

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Blueprint/UserWidget.h"
#include "SLBossHealthBarWidget.generated.h"

class USLAttributeComponent;
class USLStatBarWidget;
/**
 * 보스의 체력 변경 알림을 화면 체력바에 반영하는 위젯
 */
UCLASS()
class SOULLIKEGAME_API USLBossHealthBarWidget : public UUserWidget
{
	GENERATED_BODY()

protected:
	// 위젯 블루프린트의 같은 이름을 가진 체력 게이지와 연결
	UPROPERTY(meta=(BindWidget), BlueprintReadWrite)
	USLStatBarWidget* HealthBarWidget;

public:
	// 보스의 능력치 컴포넌트 연결과 최초 체력 표시 초기화
	void Init(USLAttributeComponent* AttributeComponent);

protected:
	void OnAttributeChanged(ESLAttributeType AttributeType, float InValue);
};
