#include "UI/SLPotionWidget.h"

#include "Components/TextBlock.h"
#include "Kismet/KismetTextLibrary.h"

void USLPotionWidget::SetPotionQuantity(const int InAmount) const
{
	PotionQuantityText->SetText(UKismetTextLibrary::Conv_IntToText(InAmount));
}
