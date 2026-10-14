#include "UI/SLEquipmentWidget.h"

#include "Components/Border.h"
#include "Components/Image.h"

void USLEquipmentWidget::NativePreConstruct()
{
	Super::NativePreConstruct();

	// 디자이너에서 슬롯별 기본 아이콘과 빈 슬롯 테두리 미리보기
	if (IsDesignTime())
	{
		SetEquipmentDisplay(nullptr, ESLEquipmentGrade::Unspecified);
	}
}

void USLEquipmentWidget::SetWeaponImage(UTexture2D* InTexture) const
{
	if (!IsValid(WeaponImage))
	{
		return;
	}

	// 장비 아이콘이 없으면 해당 슬롯의 기본 아이콘 사용
	UTexture2D* DisplayTexture = InTexture ? InTexture : DefaultIcon;
	WeaponImage->SetBrushFromTexture(DisplayTexture);

	// 이미지가 없는 경우에도 슬롯 크기와 테두리 유지
	WeaponImage->SetVisibility(DisplayTexture ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
}

void USLEquipmentWidget::SetEquipmentDisplay(UTexture2D* InTexture, ESLEquipmentGrade InGrade) const
{
	SetWeaponImage(InTexture);

	if (IsValid(GradeBorder))
	{
		GradeBorder->SetBrushColor(GetGradeColor(InGrade));
	}
}

FLinearColor USLEquipmentWidget::GetGradeColor(ESLEquipmentGrade InGrade)
{
	switch (InGrade)
	{
	case ESLEquipmentGrade::Normal:
		return FLinearColor::FromSRGBColor(FColor::FromHex(TEXT("#3B82F6")));

	case ESLEquipmentGrade::Rare:
		return FLinearColor::FromSRGBColor(FColor::FromHex(TEXT("#FF0000")));

	case ESLEquipmentGrade::Epic:
		return FLinearColor::FromSRGBColor(FColor::FromHex(TEXT("#A855F7")));

	case ESLEquipmentGrade::Legendary:
		return FLinearColor::FromSRGBColor(FColor::FromHex(TEXT("#F59E0B")));

	case ESLEquipmentGrade::Unspecified:
	default:
		return FLinearColor::FromSRGBColor(FColor::FromHex(TEXT("#6B7280")));
	}
}
