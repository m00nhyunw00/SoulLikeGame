// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Animation/AnimNotifies/AnimNotifyState.h"
#include "AnimNotifyState_SLWeaponCollision.generated.h"

/** 전투 인터페이스를 통한 애니메이션 구간별 무기 타격 판정 제어 */
UCLASS(meta=(DisplayName="Weapon Collision"))
class SOULLIKEGAME_API UAnimNotifyState_SLWeaponCollision : public UAnimNotifyState
{
	GENERATED_BODY()
	
protected:
	// 이 Notify 구간에서 사용할 주·보조 타격 판정 선택
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	EWeaponCollisionType CollisionType = EWeaponCollisionType::MainCollision;
	
public:
	UAnimNotifyState_SLWeaponCollision(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());
	// 구간 시작 시 선택한 타격 판정 활성화 요청
	virtual void NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference) override;
	// 구간 종료 시 선택한 타격 판정 비활성화 요청
	virtual void NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
};
