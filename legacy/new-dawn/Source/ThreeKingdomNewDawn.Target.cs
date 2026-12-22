using UnrealBuildTool;

public class ThreeKingdomNewDawnTarget : TargetRules
{
    public ThreeKingdomNewDawnTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_6;
        ExtraModuleNames.Add("ThreeKingdomNewDawn");
    }
}
