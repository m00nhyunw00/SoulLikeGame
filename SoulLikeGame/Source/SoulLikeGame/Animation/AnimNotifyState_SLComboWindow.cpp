// Fill out your copyright notice in the Description page of Project Settings.


#include "Animation/AnimNotifyState_SLComboWindow.h"

#include "Character/SLCharacter.h"

UAnimNotifyState_SLComboWindow::UAnimNotifyState_SLComboWindow(const FObjectInitializer& Initializer)
	: Super(Initializer)
{
}

void UAnimNotifyState_SLComboWindow::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
                                                 float TotalDuration, const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference);
	
	if (ASLCharacter* Character = Cast<ASLCharacter>(MeshComp->GetOwner()))
	{
		Character->EnableComboWindow();
	}
}

void UAnimNotifyState_SLComboWindow::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
	const FAnimNotifyEventReference& EventReference)
{
	Super::NotifyEnd(MeshComp, Animation, EventReference);
	
	if (ASLCharacter* Character = Cast<ASLCharacter>(MeshComp->GetOwner()))
	{
		Character->DisableComboWindow();
	}
}
