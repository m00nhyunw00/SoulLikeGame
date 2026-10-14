#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Data/SLCombatStatRows.h"
#include "SLDefine.h"
#include "SLStartMenuWidget.generated.h"

class UButton;
class UBorder;
class UCanvasPanelSlot;
class UTextBlock;
class UTexture2D;
class UWidgetSwitcher;

// 시작 화면과 보스전 장비 선택 화면
UCLASS()
class SOULLIKEGAME_API USLStartMenuWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	USLStartMenuWidget(const FObjectInitializer& ObjectInitializer);
	void ShowError(const FText& Message);

protected:
	virtual void NativeOnInitialized() override;
	virtual FReply NativeOnPreviewKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

private:
	// 실제 게임에서 촬영한 시작 화면 배경의 패키징 참조
	UPROPERTY(EditDefaultsOnly, Category = "Start Menu")
	TObjectPtr<UTexture2D> BackgroundTexture;
	UPROPERTY(Transient)
	TObjectPtr<UBorder> MenuCard;
	UPROPERTY(Transient)
	TObjectPtr<UCanvasPanelSlot> MenuCardSlot;
	UPROPERTY(Transient)
	TObjectPtr<UBorder> BackgroundShade;
	UPROPERTY(Transient)
	TObjectPtr<UWidgetSwitcher> Screens;
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> SummaryText;
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> ErrorText;
	UPROPERTY(Transient)
	TArray<TObjectPtr<UButton>> DifficultyButtons;
	UPROPERTY(Transient)
	TArray<TObjectPtr<UButton>> WeaponButtons;

	ESLEquipmentGrade SelectedGrade = ESLEquipmentGrade::Epic;
	ECombatType SelectedWeaponType = ECombatType::SwordShield;
	UButton* MakeButton(FName Name, const FText& Label, int32 FontSize = 22);
	UTextBlock* MakeText(FName Name, const FText& Label, int32 FontSize, bool bMuted = false);
	void RefreshSelections();
	void SetMenuPage(bool bBossOptions);

	UFUNCTION() void StartNormal();
	UFUNCTION() void QuitGame();
	UFUNCTION() void OpenBossOptions();
	UFUNCTION() void BackToMain();
	UFUNCTION() void StartBoss();
	UFUNCTION() void SelectHighest();
	UFUNCTION() void SelectHigh();
	UFUNCTION() void SelectMedium();
	UFUNCTION() void SelectLow();
	UFUNCTION() void SelectFists();
	UFUNCTION() void SelectOneHanded();
	UFUNCTION() void SelectTwoHanded();
};
