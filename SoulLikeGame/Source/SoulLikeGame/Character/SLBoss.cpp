#include "Character/SLBoss.h"

#include "UI/SLBossHealthBarWidget.h"

void ASLBoss::SeeTarget(AActor* InTargetActor)
{
	// 유효한 타깃 감지 알림을 받으면 보스 체력바 표시
	if (IsValid(InTargetActor))
	{
		BossHealthBarWidget->SetVisibility(ESlateVisibility::Visible);
	}
}

void ASLBoss::BeginPlay()
{
	Super::BeginPlay();

	// 화면 고정형 보스 체력바로 대체할 머리 위 체력바 제거
	if (HealthBarWidgetComponent)
	{
		HealthBarWidgetComponent->DestroyComponent();
	}

	if (BossHealthBarWidgetClass)
	{
		// 보스 체력바 생성
		BossHealthBarWidget = CreateWidget<USLBossHealthBarWidget>(GetWorld(), BossHealthBarWidgetClass);

		if (BossHealthBarWidget)
		{
			// 보스의 능력치 변경을 구독하고 화면에 등록
			BossHealthBarWidget->Init(AttributeComponent);
			BossHealthBarWidget->AddToViewport();
			// 타깃 감지 전까지 보스 체력바 숨김
			BossHealthBarWidget->SetVisibility(ESlateVisibility::Hidden);
		}
	}
}

void ASLBoss::OnDeath()
{
	// 기본 적의 사망 처리 후 화면의 보스 체력바 숨김
	Super::OnDeath();

	if (BossHealthBarWidget)
	{
		BossHealthBarWidget->SetVisibility(ESlateVisibility::Hidden);
	}
}
