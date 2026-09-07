#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SLEquipment.generated.h"

/** 장비 메시 구성과 소유 캐릭터의 소켓 부착을 담당하는 기본 액터 */
UCLASS()
class SOULLIKEGAME_API ASLEquipment : public AActor
{
	GENERATED_BODY()
	
public:
	// 에디터에서 지정할 장비 메시 에셋
	UPROPERTY(EditAnywhere, Category = "Equipment | Mesh")
	UStaticMesh* MeshAsset;
	
	// 장비의 루트이자 화면 표시용 메시 컴포넌트
	UPROPERTY(VisibleAnywhere, Category = "Equipment | Mesh")
	UStaticMeshComponent* Mesh;

	
public:	
	ASLEquipment();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void Tick(float DeltaTime) override;

	// 에디터 변경 및 액터 생성 시 메시 에셋 반영
	virtual void OnConstruction(const FTransform& Transform) override;
	
public:
	// 파생 장비에서 구현할 장착 처리
	virtual void EquipItem();
	
	// 파생 장비에서 구현할 장착 해제 처리
	virtual void UnequipItem();
	
	// Owner 캐릭터의 스켈레탈 메시 소켓에 장비 부착
	virtual void AttachToOwner(FName SocketName);
};
