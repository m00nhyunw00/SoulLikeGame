// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

// SoulLikeGame 모듈의 컴파일 방식과 의존성을 설정하는 UBT 빌드 규칙입니다.
public class SoulLikeGame : ModuleRules
{
	public SoulLikeGame(ReadOnlyTargetRules Target) : base(Target)
	{
		// 명시적 또는 공유 PCH를 사용해 컴파일 시간을 줄입니다.
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		// 모듈 루트부터 헤더 경로를 작성할 수 있게 합니다.
		PublicIncludePaths.AddRange(new string[] { "SoulLikeGame" });

		// 공개 헤더(.h)에서도 사용하는 모듈 의존성입니다.
		PublicDependencyModuleNames.AddRange(new string[]
			{
				"Core",          // 언리얼 기본 타입과 기능
				"CoreUObject",   // UObject와 리플렉션 시스템
				"Engine",        // Actor 등 핵심 게임 프레임워크
				"InputCore",     // 기본 입력 타입
				"EnhancedInput", // 향상된 입력 시스템
				"GameplayTags"   // 게임플레이 태그 시스템
			});

		// 구현 파일(.cpp) 내부에서만 사용할 의존성을 추가합니다.
		PrivateDependencyModuleNames.AddRange(new string[] {  });

		// Slate UI를 사용할 경우 활성화합니다.
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });

		// 온라인 기능을 사용할 경우 활성화합니다.
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// Steam 사용 시 .uproject에서 OnlineSubsystemSteam 플러그인도 활성화해야 합니다.
	}
}
