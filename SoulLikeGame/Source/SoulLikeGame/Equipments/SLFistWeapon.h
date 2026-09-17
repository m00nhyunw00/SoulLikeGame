#pragma once

#include "CoreMinimal.h"
#include "Equipments/SLWeapon.h"
#include "SLFistWeapon.generated.h"

/**
 * 
 */
UCLASS()
class SOULLIKEGAME_API ASLFistWeapon : public ASLWeapon
{
	GENERATED_BODY()
	
public:
	ASLFistWeapon();
	
public:
	virtual void EquipItem() override;
	
};
