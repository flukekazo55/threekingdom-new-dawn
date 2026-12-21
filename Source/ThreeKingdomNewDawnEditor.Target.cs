using UnrealBuildTool;

public class ThreeKingdomNewDawnEditorTarget : TargetRules
{
    public ThreeKingdomNewDawnEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_6;
        ExtraModuleNames.Add("ThreeKingdomNewDawn");
    }
}
