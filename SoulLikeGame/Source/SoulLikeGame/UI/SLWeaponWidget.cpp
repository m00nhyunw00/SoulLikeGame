#include "UI/SLWeaponWidget.h"

#include "Components/Image.h"

void USLWeaponWidget::SetWeaponImage(UTexture2D* InTexture) const
{
	WeaponImage->SetBrushFromTexture(InTexture);
}
