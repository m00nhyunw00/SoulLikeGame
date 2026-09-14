using UnrealBuildTool;

public class MetaHumanWardrobeEditor : ModuleRules
{
    public MetaHumanWardrobeEditor(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "UnrealEd", "SubobjectDataInterface",
            "MetaHumanDefaultPipeline"
        });
    }
}
