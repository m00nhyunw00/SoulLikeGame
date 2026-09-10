// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotifyState.h"
#include "AnimNotifyState_SLWeaponCollision.generated.h"

/** 애니메이션의 지정 구간에서 주 무기의 타격 트레이스를 활성화하는 NotifyState */
UCLASS(meta=(DisplayName="Weapon Collision"))
class SOULLIKEGAME_API UAnimNotifyState_SLWeaponCollision : public UAnimNotifyState
{
	GENERATED_BODY()
	
public:
	UAnimNotifyState_SLWeaponCollision(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());
	// 구간 시작 시 타격 기록 초기화 및 트레이스 활성화
	virtual void NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference) override;
	// 구간 종료 시 트레이스 비활성화
	virtual void NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
};
