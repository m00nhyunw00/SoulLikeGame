#include "UI/SLStartMenuWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateColorBrush.h"
#include "Components/Border.h"
#include "Components/Button.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/ScaleBox.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/WidgetSwitcher.h"
#include "InputCoreTypes.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Engine/Texture2D.h"
#include "Player/SLPlayerController.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	FButtonStyle MenuButtonStyle(bool bSelected)
	{
		FButtonStyle Style;
		Style.Normal = FSlateColorBrush(bSelected ? FLinearColor(0.20f, 0.14f, 0.065f, 0.95f) : FLinearColor(0.055f, 0.050f, 0.041f, 0.82f));
		Style.Hovered = FSlateColorBrush(FLinearColor(0.24f, 0.18f, 0.095f, 0.96f));
		Style.Pressed = FSlateColorBrush(FLinearColor(0.31f, 0.23f, 0.11f));
		Style.Disabled = FSlateColorBrush(FLinearColor(0.04f, 0.04f, 0.04f));
		Style.NormalPadding = FMargin(18.f, 16.f);
		Style.PressedPadding = Style.NormalPadding;
		return Style;
	}

	void AddLine(UVerticalBox* Parent, UWidget* Child, float BottomPadding = 18.f)
	{
		Parent->AddChildToVerticalBox(Child)->SetPadding(FMargin(0.f, 0.f, 0.f, BottomPadding));
	}

	void AddChoice(UHorizontalBox* Parent, UButton* Button, bool bLast)
	{
		UHorizontalBoxSlot* Slot = Parent->AddChildToHorizontalBox(Button);
		Slot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
		Slot->SetPadding(FMargin(0.f, 0.f, bLast ? 0.f : 10.f, 0.f));
	}
}

USLStartMenuWidget::USLStartMenuWidget(const FObjectInitializer& ObjectInitializer) : Super(ObjectInitializer)
{
	static ConstructorHelpers::FObjectFinder<UTexture2D> Background(TEXT("/Game/_Game/UI/Textures/T_StartMenuBackground.T_StartMenuBackground"));
	if (Background.Succeeded()) BackgroundTexture = Background.Object;
}

UTextBlock* USLStartMenuWidget::MakeText(FName Name, const FText& Label, int32 FontSize, bool bMuted)
{
	UTextBlock* Text = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), Name);
	Text->SetText(Label);
	FSlateFontInfo Font = Text->GetFont();
	Font.Size = FontSize;
	Text->SetFont(Font);
	Text->SetColorAndOpacity(FSlateColor(bMuted ? FLinearColor(0.58f, 0.63f, 0.69f) : FLinearColor(0.94f, 0.91f, 0.84f)));
	Text->SetAutoWrapText(true);
	return Text;
}

UButton* USLStartMenuWidget::MakeButton(FName Name, const FText& Label, int32 FontSize)
{
	UButton* Button = WidgetTree->ConstructWidget<UButton>(UButton::StaticClass(), Name);
	Button->SetStyle(MenuButtonStyle(false));
	UTextBlock* Text = MakeText(FName(*(Name.ToString() + TEXT("Label"))), Label, FontSize);
	Text->SetAutoWrapText(false);
	Text->SetJustification(ETextJustify::Center);
	Button->AddChild(Text);
	return Button;
}

void USLStartMenuWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();
	SetIsFocusable(true);

	UCanvasPanel* Canvas = WidgetTree->ConstructWidget<UCanvasPanel>();
	WidgetTree->RootWidget = Canvas;
	UBorder* Background = WidgetTree->ConstructWidget<UBorder>();
	Background->SetBrushColor(FLinearColor(0.008f, 0.012f, 0.020f, 1.f));
	UCanvasPanelSlot* BackgroundSlot = Canvas->AddChildToCanvas(Background);
	BackgroundSlot->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	BackgroundSlot->SetOffsets(FMargin(0.f));

	// 화면 비율이 달라도 사진이 늘어나지 않도록 비율 유지 후 화면 채우기
	if (BackgroundTexture)
	{
		UScaleBox* PhotoScale = WidgetTree->ConstructWidget<UScaleBox>();
		PhotoScale->SetStretch(EStretch::ScaleToFill);
		PhotoScale->SetClipping(EWidgetClipping::ClipToBounds);
		PhotoScale->SetVisibility(ESlateVisibility::HitTestInvisible);
		UCanvasPanelSlot* PhotoSlot = Canvas->AddChildToCanvas(PhotoScale);
		PhotoSlot->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
		PhotoSlot->SetOffsets(FMargin(0.f));
		UImage* Photo = WidgetTree->ConstructWidget<UImage>();
		Photo->SetBrushFromTexture(BackgroundTexture, true);
		// 오른쪽 아래를 기준으로 확대하여 전투 장면을 화면 중앙에 배치
		Photo->SetRenderTransformPivot(FVector2D(1.f, 1.f));
		Photo->SetRenderScale(FVector2D(1.18f, 1.18f));
		PhotoScale->AddChild(Photo);
	}
	BackgroundShade = WidgetTree->ConstructWidget<UBorder>();
	BackgroundShade->SetVisibility(ESlateVisibility::HitTestInvisible);
	UCanvasPanelSlot* ShadeSlot = Canvas->AddChildToCanvas(BackgroundShade);
	ShadeSlot->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	ShadeSlot->SetOffsets(FMargin(0.f));

	UScaleBox* Scale = WidgetTree->ConstructWidget<UScaleBox>();
	Scale->SetStretch(EStretch::ScaleToFit);
	UCanvasPanelSlot* ScaleSlot = Canvas->AddChildToCanvas(Scale);
	ScaleSlot->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	ScaleSlot->SetOffsets(FMargin(24.f));
	USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>();
	Size->SetWidthOverride(1920.f);
	Size->SetHeightOverride(1080.f);
	Scale->AddChild(Size);
	UCanvasPanel* Layout = WidgetTree->ConstructWidget<UCanvasPanel>();
	Size->AddChild(Layout);
	MenuCard = WidgetTree->ConstructWidget<UBorder>();
	MenuCard->SetPadding(FMargin(48.f));
	MenuCardSlot = Layout->AddChildToCanvas(MenuCard);
	MenuCardSlot->SetAlignment(FVector2D(0.5f, 0.5f));
	UVerticalBox* Content = WidgetTree->ConstructWidget<UVerticalBox>();
	MenuCard->AddChild(Content);
	Screens = WidgetTree->ConstructWidget<UWidgetSwitcher>(UWidgetSwitcher::StaticClass(), TEXT("StartScreens"));
	Content->AddChildToVerticalBox(Screens)->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
	ErrorText = MakeText(TEXT("StartError"), FText::GetEmpty(), 18);
	ErrorText->SetColorAndOpacity(FSlateColor(FLinearColor(1.f, 0.30f, 0.25f)));
	ErrorText->SetVisibility(ESlateVisibility::Collapsed);
	AddLine(Content, ErrorText, 0.f);

	UVerticalBox* Main = WidgetTree->ConstructWidget<UVerticalBox>();
	// 화면 중앙에 모인 제목과 버튼의 가운데 정렬
	UBorder* MainAlignment = WidgetTree->ConstructWidget<UBorder>();
	MainAlignment->SetBrushColor(FLinearColor::Transparent);
	MainAlignment->SetPadding(FMargin(0.f));
	MainAlignment->SetVerticalAlignment(VAlign_Center);
	MainAlignment->AddChild(Main);
	Screens->AddChild(MainAlignment);
	UTextBlock* Title = MakeText(TEXT("MainTitle"), FText::FromString(TEXT("THE KNIGHT")), 84);
	Title->SetJustification(ETextJustify::Center);
	Title->SetAutoWrapText(false);
	Title->SetShadowOffset(FVector2D(2.f, 2.f));
	Title->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.8f));
	FSlateFontInfo TitleFont = Title->GetFont();
	TitleFont.LetterSpacing = 120;
	Title->SetFont(TitleFont);
	AddLine(Main, Title, 140.f);
	UButton* Normal = MakeButton(TEXT("StartNormalButton"), FText::FromString(TEXT("처음부터 플레이")), 24);
	Normal->OnClicked.AddDynamic(this, &ThisClass::StartNormal);
	USizeBox* NormalSize = WidgetTree->ConstructWidget<USizeBox>();
	NormalSize->SetWidthOverride(440.f);
	NormalSize->SetHeightOverride(88.f);
	NormalSize->AddChild(Normal);
	UVerticalBoxSlot* NormalSlot = Main->AddChildToVerticalBox(NormalSize);
	NormalSlot->SetHorizontalAlignment(HAlign_Center);
	NormalSlot->SetPadding(FMargin(0.f, 0.f, 0.f, 20.f));
	UButton* Boss = MakeButton(TEXT("BossOptionsButton"), FText::FromString(TEXT("보스전")), 24);
	Boss->OnClicked.AddDynamic(this, &ThisClass::OpenBossOptions);
	USizeBox* BossSize = WidgetTree->ConstructWidget<USizeBox>();
	BossSize->SetWidthOverride(440.f);
	BossSize->SetHeightOverride(88.f);
	BossSize->AddChild(Boss);
	UVerticalBoxSlot* BossSlot = Main->AddChildToVerticalBox(BossSize);
	BossSlot->SetHorizontalAlignment(HAlign_Center);
	BossSlot->SetPadding(FMargin(0.f, 0.f, 0.f, 20.f));
	UButton* Quit = MakeButton(TEXT("QuitGameButton"), FText::FromString(TEXT("게임 종료")), 24);
	Quit->OnClicked.AddDynamic(this, &ThisClass::QuitGame);
	USizeBox* QuitSize = WidgetTree->ConstructWidget<USizeBox>();
	QuitSize->SetWidthOverride(440.f);
	QuitSize->SetHeightOverride(88.f);
	QuitSize->AddChild(Quit);
	Main->AddChildToVerticalBox(QuitSize)->SetHorizontalAlignment(HAlign_Center);

	UVerticalBox* Options = WidgetTree->ConstructWidget<UVerticalBox>();
	Screens->AddChild(Options);
	AddLine(Options, MakeText(TEXT("BossTitle"), FText::FromString(TEXT("보스전 준비")), 36), 10.f);
	AddLine(Options, MakeText(TEXT("BossDescription"), FText::FromString(TEXT("난이도에 따라 시작 장비 등급과 포션 수량이 달라집니다.")), 18, true), 24.f);
	AddLine(Options, MakeText(TEXT("DifficultyTitle"), FText::FromString(TEXT("난이도")), 22), 12.f);
	UHorizontalBox* DifficultyRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	const TCHAR* DifficultyLabels[] = { TEXT("최상\nNormal 장비\n포션 1개"), TEXT("상\nRare 장비\n포션 2개"), TEXT("중\nEpic 장비\n포션 3개"), TEXT("하\nLegendary 장비\n포션 4개") };
	for (int32 Index = 0; Index < 4; ++Index)
	{
		UButton* Button = MakeButton(FName(*FString::Printf(TEXT("Difficulty%d"), Index)), FText::FromString(DifficultyLabels[Index]), 18);
		DifficultyButtons.Add(Button);
		AddChoice(DifficultyRow, Button, Index == 3);
	}
	DifficultyButtons[0]->OnClicked.AddDynamic(this, &ThisClass::SelectHighest);
	DifficultyButtons[1]->OnClicked.AddDynamic(this, &ThisClass::SelectHigh);
	DifficultyButtons[2]->OnClicked.AddDynamic(this, &ThisClass::SelectMedium);
	DifficultyButtons[3]->OnClicked.AddDynamic(this, &ThisClass::SelectLow);
	AddLine(Options, DifficultyRow, 24.f);
	AddLine(Options, MakeText(TEXT("WeaponTitle"), FText::FromString(TEXT("무기")), 22), 12.f);
	UHorizontalBox* WeaponRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	const TCHAR* WeaponLabels[] = { TEXT("주먹"), TEXT("한손무기"), TEXT("두손무기") };
	for (int32 Index = 0; Index < 3; ++Index)
	{
		UButton* Button = MakeButton(FName(*FString::Printf(TEXT("WeaponChoice%d"), Index)), FText::FromString(WeaponLabels[Index]), 22);
		WeaponButtons.Add(Button);
		AddChoice(WeaponRow, Button, Index == 2);
	}
	WeaponButtons[0]->OnClicked.AddDynamic(this, &ThisClass::SelectFists);
	WeaponButtons[1]->OnClicked.AddDynamic(this, &ThisClass::SelectOneHanded);
	WeaponButtons[2]->OnClicked.AddDynamic(this, &ThisClass::SelectTwoHanded);
	AddLine(Options, WeaponRow, 16.f);
	AddLine(Options, MakeText(TEXT("LoadoutHint"), FText::FromString(TEXT("동일 등급의 선택한 무기 종류 중 하나를 무작위로 지급합니다. 주먹에는 등급 제한이 없으며, 방패와 방어구는 선택한 난이도를 따릅니다.")), 16, true), 18.f);
	SummaryText = MakeText(TEXT("SelectionSummary"), FText::GetEmpty(), 20);
	AddLine(Options, SummaryText, 24.f);
	UHorizontalBox* Actions = WidgetTree->ConstructWidget<UHorizontalBox>();
	UButton* Back = MakeButton(TEXT("BackButton"), FText::FromString(TEXT("뒤로")));
	Back->OnClicked.AddDynamic(this, &ThisClass::BackToMain);
	AddChoice(Actions, Back, false);
	UButton* Begin = MakeButton(TEXT("StartBossButton"), FText::FromString(TEXT("보스전 시작")));
	Begin->SetStyle(MenuButtonStyle(true));
	Begin->OnClicked.AddDynamic(this, &ThisClass::StartBoss);
	AddChoice(Actions, Begin, true);
	AddLine(Options, Actions, 0.f);
	SetMenuPage(false);
	RefreshSelections();
}

void USLStartMenuWidget::SetMenuPage(bool bBossOptions)
{
	Screens->SetActiveWidgetIndex(bBossOptions ? 1 : 0);
	MenuCardSlot->SetPosition(FVector2D(960.f, 540.f));
	MenuCardSlot->SetSize(bBossOptions ? FVector2D(960.f, 760.f) : FVector2D(900.f, 720.f));
	MenuCard->SetPadding(FMargin(bBossOptions ? 40.f : 36.f));
	MenuCard->SetBrushColor(FLinearColor(0.009f, 0.011f, 0.013f, bBossOptions ? 0.94f : 0.f));
	BackgroundShade->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, bBossOptions ? 0.38f : 0.18f));
}

void USLStartMenuWidget::RefreshSelections()
{
	const int32 DifficultyIndex = static_cast<int32>(SelectedGrade) - 1;
	const int32 WeaponIndex = SelectedWeaponType == ECombatType::MeleeFists ? 0 : SelectedWeaponType == ECombatType::SwordShield ? 1 : 2;
	for (int32 Index = 0; Index < DifficultyButtons.Num(); ++Index) DifficultyButtons[Index]->SetStyle(MenuButtonStyle(Index == DifficultyIndex));
	for (int32 Index = 0; Index < WeaponButtons.Num(); ++Index) WeaponButtons[Index]->SetStyle(MenuButtonStyle(Index == WeaponIndex));
	const TCHAR* DifficultyNames[] = { TEXT("최상"), TEXT("상"), TEXT("중"), TEXT("하") };
	const TCHAR* WeaponNames[] = { TEXT("주먹"), TEXT("한손무기"), TEXT("두손무기") };
	SummaryText->SetText(FText::FromString(FString::Printf(TEXT("선택: %s · %s · 포션 %d개"), DifficultyNames[DifficultyIndex], WeaponNames[WeaponIndex], DifficultyIndex + 1)));
	ErrorText->SetVisibility(ESlateVisibility::Collapsed);
}

void USLStartMenuWidget::ShowError(const FText& Message)
{
	ErrorText->SetText(Message);
	ErrorText->SetVisibility(ESlateVisibility::HitTestInvisible);
}

void USLStartMenuWidget::StartNormal() { if (ASLPlayerController* PC = Cast<ASLPlayerController>(GetOwningPlayer())) PC->StartNormalPlay(); }
void USLStartMenuWidget::QuitGame() { UKismetSystemLibrary::QuitGame(this, GetOwningPlayer(), EQuitPreference::Quit, false); }
void USLStartMenuWidget::OpenBossOptions() { SetMenuPage(true); RefreshSelections(); }
void USLStartMenuWidget::BackToMain() { SetMenuPage(false); ErrorText->SetVisibility(ESlateVisibility::Collapsed); }
void USLStartMenuWidget::StartBoss() { if (ASLPlayerController* PC = Cast<ASLPlayerController>(GetOwningPlayer())) PC->StartBossBattle(SelectedGrade, SelectedWeaponType); }
void USLStartMenuWidget::SelectHighest() { SelectedGrade = ESLEquipmentGrade::Normal; RefreshSelections(); }
void USLStartMenuWidget::SelectHigh() { SelectedGrade = ESLEquipmentGrade::Rare; RefreshSelections(); }
void USLStartMenuWidget::SelectMedium() { SelectedGrade = ESLEquipmentGrade::Epic; RefreshSelections(); }
void USLStartMenuWidget::SelectLow() { SelectedGrade = ESLEquipmentGrade::Legendary; RefreshSelections(); }
void USLStartMenuWidget::SelectFists() { SelectedWeaponType = ECombatType::MeleeFists; RefreshSelections(); }
void USLStartMenuWidget::SelectOneHanded() { SelectedWeaponType = ECombatType::SwordShield; RefreshSelections(); }
void USLStartMenuWidget::SelectTwoHanded() { SelectedWeaponType = ECombatType::TwoHanded; RefreshSelections(); }

FReply USLStartMenuWidget::NativeOnPreviewKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (InKeyEvent.GetKey() == EKeys::Escape && Screens->GetActiveWidgetIndex() == 1)
	{
		BackToMain();
		return FReply::Handled();
	}
	return Super::NativeOnPreviewKeyDown(InGeometry, InKeyEvent);
}
