#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SLPotion.generated.h"

class UStaticMesh;
class UStaticMeshComponent;

// 음용 연출에 사용할 포션 메시 액터
UCLASS()
class SOULLIKEGAME_API ASLPotion : public AActor
{
	GENERATED_BODY()

protected:
	UPROPERTY(EditAnywhere)
	UStaticMeshComponent* Mesh;

public:
	ASLPotion();

	// 픽업 외형에 사용할 포션 메시 에셋 조회
	UStaticMesh* GetMeshAsset() const;

};
