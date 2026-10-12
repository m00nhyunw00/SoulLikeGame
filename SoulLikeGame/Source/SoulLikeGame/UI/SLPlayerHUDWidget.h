#pragma once

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Blueprint/UserWidget.h"
// Unreal Header Tool 생성 코드. 항상 마지막 include로 유지
#include "SLPlayerHUDWidget.generated.h"

class USLPotionWidget;
class USLStatBarWidget;
class USLWeaponWidget;

/** 캐릭터 능력치와 포션 보유량을 화면에 반영하는 플레이어 HUD */
UCLASS()
class SOULLIKEGAME_API USLPlayerHUDWidget : public UUserWidget
{
	GENERATED_BODY()
	
protected:
	// 동일한 이름의 WBP 자식 위젯과 자동 바인딩
	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLStatBarWidget* StaminaBarWidget;
	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLStatBarWidget* HealthBarWidget;
	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLPotionWidget* PotionWidget;
	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLWeaponWidget* ShieldWidget;
	UPROPERTY(meta = (BindWidget), BlueprintReadWrite)
	USLWeaponWidget* WeaponWidget;
	
	// 무기/방패가 없을 때의 아이콘
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	UTexture2D* BlankIcon;
	
public:
	USLPlayerHUDWidget(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());

public:
	virtual void NativeConstruct() override;
	
protected:
	// Attribute 타입에 맞는 HUD 요소 갱신
	void OnAttributeChanged(ESLAttributeType AttributeType, float InValue);
	// 인벤토리 수량 알림을 포션 표시 위젯에 전달
	void OnPotionQuantityChanged(int32 InAmount);
	// 무기 아이콘 위젯에 전달
	void OnWeaponChanged();
};
