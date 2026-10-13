#pragma once

#include "CoreMinimal.h"
#include "Equipments/SLEquipment.h"
#include "GameFramework/Actor.h"
#include "Interfaces/SLInteract.h"
#include "SLPickupItem.generated.h"

/** 상호작용 인터페이스를 구현하는 월드 배치용 아이템 */
UCLASS()
class SOULLIKEGAME_API ASLPickupItem : public AActor, public ISLInteract
{
	GENERATED_BODY()
	
public:	
	ASLPickupItem();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void Tick(float DeltaTime) override;
	
	// 장비 클래스의 기본 메시를 픽업 외형에 반영
	virtual void OnConstruction(const FTransform& Transform) override;
	
	// 요청자를 Owner로 장비 생성 후 장착 및 픽업 액터 제거
	virtual void Interact(AActor* Interactor) override;
	
public:
	// 지연 스폰 완료 전에 장비 클래스 지정; 메시 반영은 OnConstruction에서 처리
	FORCEINLINE void SetEquipmentClass(const TSubclassOf<class ASLEquipment> NewEquipmentClass) { EquipmentClass = NewEquipmentClass; }

protected:
	// 아이템의 외형과 루트 역할을 담당하는 메시
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Item")
	UStaticMeshComponent* Mesh;
	
	// 픽업 외형의 기준이자 획득 시 생성할 장비 클래스
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Item")
	TSubclassOf<ASLEquipment> EquipmentClass;
	
	// 물리 동작 활성화 여부
	UPROPERTY(EditAnywhere, Category = "Item")
	bool bSimulatePickupPhysics = true;
};


