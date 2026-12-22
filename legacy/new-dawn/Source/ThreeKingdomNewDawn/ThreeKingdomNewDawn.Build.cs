using UnrealBuildTool;

public class ThreeKingdomNewDawn : ModuleRules
{
    public ThreeKingdomNewDawn(ReadOnlyTargetRules target) : base(target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "UMG", "SlateCore", "Slate"
        });
    }
}
