#include "GardenHUD.h"

#include "DawnFighter.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/Image.h"
#include "Components/ProgressBar.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Engine/Texture2D.h"

namespace
{
const FLinearColor Gold(1, .77f, .27f);
const FLinearColor Pink(1, .43f, .56f);
}

TSharedRef<SWidget> UGardenHUD::RebuildWidget()
{
    if (!WidgetTree->RootWidget)
    {
        UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>();
        WidgetTree->RootWidget = Root;
        UBorder* Frame = WidgetTree->ConstructWidget<UBorder>();
        Frame->SetBrushColor(FLinearColor(.015f, .045f, .055f, .87f));
        Frame->SetPadding(FMargin(16, 12));
        UCanvasPanelSlot* Corner = Root->AddChildToCanvas(Frame);
        Corner->SetAutoSize(true);
        Corner->SetPosition({22, 22});
        UVerticalBox* List = WidgetTree->ConstructWidget<UVerticalBox>();
        Frame->SetContent(List);
        auto Label = [this](UPanelWidget* Parent, int32 Size)
        {
            UTextBlock* Text = WidgetTree->ConstructWidget<UTextBlock>();
            auto Font = Text->GetFont();
            Font.Size = Size;
            Text->SetFont(Font);
            Parent->AddChild(Text);
            return Text;
        };
        auto Bar = [this, List](FLinearColor Color)
        {
            UProgressBar* Meter = WidgetTree->ConstructWidget<UProgressBar>();
            Meter->SetFillColorAndOpacity(Color);
            List->AddChild(Meter);
            return Meter;
        };
        Quest = Label(List, 15);
        for (int32 i = 0; i < 3; ++i)
        {
            UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>();
            List->AddChild(Row);
            UImage* Face = WidgetTree->ConstructWidget<UImage>();
            Face->SetDesiredSizeOverride({32, 32});
            Row->AddChild(Face);
            Faces.Add(Face);
            Members.Add(Label(Row, 15));
            Health.Add(Bar(FLinearColor(.12f, .82f, .46f)));
        }
        Oath = Label(List, 16);
        Oath->SetColorAndOpacity(FSlateColor(Pink));
        Enemy = Label(List, 15);
        EnemyHP = Bar(FLinearColor(.9f, .22f, .14f));
        Guard = Bar(Gold);
        Label(List, 13)->SetText(FText::FromString(TEXT("คลิกกลาง ล็อก   ซ้าย ฟัน   ขวา พิเศษ   Shift หลบ   Tab ทีม   F โต้ตอบ   H โรงเตี๊ยม")));
        Bonds = Label(List, 14);
    }
    return Super::RebuildWidget();
}

void UGardenHUD::Refresh(const ADawnFighter& Fighter)
{
    if (!Oath) return;
    const Dawn::Battle& B = Fighter.Combat;
    const auto& Story = B.story;
    const TCHAR* Hint[] = {TEXT(""), TEXT("F พัก"), TEXT("F รับคำขอจากหญิงชรา"), TEXT("F ช่วยหลาน"),
        TEXT("F ตัดเชือก"), TEXT("F ทำลายแท่น"), TEXT("F เปิดหีบ"), TEXT("F ซาลาเปา 10 เหรียญ"), TEXT("กำจัดศัตรูก่อน")};
    const TCHAR* Objective = !Story.has(Dawn::Request) ? TEXT("ไปที่ประตูสวนท้อ") :
        !Story.riverOpen() ? TEXT("ยุ้งฉางซ้ายหรือหอกลองขวา") :
        !Story.has(Dawn::Bridge) ? TEXT("กำจัดทหารบนสะพาน") :
        !Story.has(Dawn::DawnBreak) ? TEXT("หยุดพิธีเตียวก๊ก") : TEXT("เมื่อฟ้าสาง · สำรวจต่อ");
    Quest->SetText(FText::FromString(FString::Printf(TEXT("Lv.%d   %s   %s"), Story.level(), Objective,
        Fighter.bSaveError ? TEXT("เซฟผิดพลาด") : Hint[static_cast<int32>(B.interaction())])));
    const TCHAR* Names[] = {TEXT("เล่าปี่"), TEXT("กวนอู"), TEXT("เตียวหุย")};
    const TCHAR* Effects[] = {TEXT("โล่ทีม"), TEXT("ผ่าเกราะ"), TEXT("วงไฟ")};
    for (int32 i = 0; i < 3; ++i)
    {
        const Dawn::Member& M = B.party[i];
        const int32 Id = static_cast<int32>(M.id);
        const FDawnLook* Art = Fighter.Look(M.id);
        if (Art && Art->Portrait) Faces[i]->SetBrushFromTexture(Art->Portrait);
        else Faces[i]->SetVisibility(ESlateVisibility::Collapsed);
        Members[i]->SetColorAndOpacity(FSlateColor(B.active == i ? Gold : FLinearColor::White));
        Members[i]->SetText(FText::FromString(FString::Printf(
            TEXT("%s %d  %s   HP %.0f  +%.0f   E %.1f   Q %.1f   R %.0f   %s"),
            B.oath.has(M.id) ? TEXT("✿") : TEXT("◇"), i + 1, Names[Id], M.hp, M.shield + (i == B.active ? B.rallyShield : 0.f), M.cooldown, M.secondary, M.energy, Effects[Id])));
        Health[i]->SetPercent(M.hp / B.maxHp(M.id));
    }
    const auto& Link = B.oath;
    FString Notice = FString::Printf(TEXT("สลับ %.1f   กลีบท้อ %.1f   รอประสาน %.1f"), B.swapTime, Link.window, Link.cooldown);
    if (Link.flash > 0) Notice = FString::Printf(TEXT("สามใจหนึ่งคำสัตย์   ·   %s"), Effects[static_cast<int32>(Link.finisher)]);
    const TCHAR* Foes[] = {TEXT("หุ่นฝึก"), TEXT("พลหอก"), TEXT("พลธนู"), TEXT("นายกองโล่เหล็ก"), TEXT("บอส")};
    if (B.cursed) Notice = TEXT("เขตคำสาป · ฟื้นฟูลดลงครึ่งหนึ่ง");
    if (B.healTime > 0) Notice += FString::Printf(TEXT("   เขตฟื้นฟู %.1f"), B.healTime);
    if (B.action == Dawn::Action::Charging) Notice = FString::Printf(TEXT("จันทร์เสี้ยว %.0f%%"), B.actionTime * 100);
    if ((B.player - Dawn::RestPoint).length() <= 1.6f) Notice = TEXT("F พักและฟื้นฟูทีม");
    if (B.restFlash > 0) Notice = TEXT("บันทึกจุดพักแล้ว");
    for (const auto& Threat : B.enemies)
        if (Threat.warning > 0) Notice = FString::Printf(TEXT("ระวัง %s!"), Foes[static_cast<int32>(Threat.kind)]);
    if (B.parry > 0) Notice = TEXT("ป้องกันสำเร็จ");
    if (B.perfect > 0) Notice = TEXT("หลบสมบูรณ์แบบ   +10");
    Oath->SetText(FText::FromString(Notice));
    Bonds->SetVisibility(Fighter.bTeamOpen ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
    if (Fighter.bTeamOpen)
    {
        const TCHAR* Rules[] = {TEXT("เล่าปี่ + กวนอู   ลบตราคืนพลัง 10"),
            TEXT("เล่าปี่ + เตียวหุย   สวนเพื่อฟื้น HP 5%"),
            TEXT("กวนอู + เตียวหุย   ลดเกราะเป้าติดไฟเพิ่ม 25%"),
            TEXT("ครบสามพี่น้อง   ใช้ E ให้โดนใน 8 วิ")};
        FString Lines;
        for (int32 i = 0; i < 4; ++i)
        {
            const unsigned Missing = B.missing(static_cast<Dawn::Bond>(i));
            const double Time = i == 1 ? B.griefTime : i == 3 ? B.oath.cooldown : 0;
            Lines += FString(Rules[i]) + TEXT("   ");
            if (!Missing) Lines += Time > 0 ? FString::Printf(TEXT("%.1f วิ"), Time) : FString(TEXT("พร้อม"));
            else for (int32 j = 0; j < 3; ++j)
                if (Missing & (1u << j)) Lines += FString::Printf(TEXT("ขาด %s "), Names[j]);
            Lines += TEXT("\n");
        }
        Bonds->SetText(FText::FromString(Lines));
    }
    if (Fighter.bBagOpen)
    {
        const TCHAR* Items[] = {TEXT("กระบี่"),TEXT("ง้าว"),TEXT("ทวน"),TEXT("เกราะ"),TEXT("จี้"),TEXT("E"),TEXT("Q"),TEXT("R")};
        const int32 Item = Fighter.BagIndex;
        const int32 HeroId = static_cast<int32>(B.party[B.active].id);
        Bonds->SetVisibility(ESlateVisibility::Visible);
        Bonds->SetText(FText::FromString(FString::Printf(
            TEXT("เหรียญ %d   แร่ %d   ตำรา %d   ซาลาเปา %d\nเลือก %s   ขั้น %d   ขึ้น/ลง เลือก   Enter ใช้   U ตีบวก"),
            Story.coins, Story.ore, Story.books, Story.buns, Items[Item],
            Item < 5 ? Story.rank[Item] : Story.lessons[HeroId * 3 + Item - 5] + 1)));
    }
    if (Fighter.bInnOpen)
    {
        Bonds->SetVisibility(ESlateVisibility::Visible);
        Bonds->SetText(FText::FromString(FString::Printf(
            TEXT("ตั๋ว %d  อีก %d ถึงการันตี  ตรา %d  ตำรา %d\nกระบี่ ง้าว ทวน เกราะ จี้  ทั่วไป 80%% หายาก 17%%\nเล่าปี่ กวนอู เตียวหุย รวม 3%% โอกาสเท่ากัน  ซ้ำ +10 ตรา\nJ สุ่ม 1   K สุ่ม 10   P ทดลอง   C ใช้ 10 ตราแลกตำรา\n%s"),
            Story.tickets, 30 - Story.pity, Story.stamps, Story.books, *Fighter.InnResult)));
    }
    if (Fighter.bMapOpen)
    {
        Bonds->SetVisibility(ESlateVisibility::Visible);
        Bonds->SetText(FText::FromString(FString::Printf(
            TEXT("ระยะจากสวนท้อ %.0f ม.\nประตู 10 ม.  ร้านค้า 15 ม.  หีบ 23 ม.\nยุ้งฉางซ้ายและหอกลองขวา 31 ม.\nสะพาน 42 ม.  จุดพัก 59 ม.  แท่นพิธี 79 ม."), B.player.x)));
    }
    const int32 Target = B.locked >= 0 ? B.locked : B.nearest(32);
    if (Target < 0)
    {
        Enemy->SetText(FText::FromString(TEXT("จบการฝึก   T เริ่มใหม่")));
        EnemyHP->SetPercent(0);
        Guard->SetPercent(0);
        return;
    }
    const auto& E = B.enemies[Target];
    Enemy->SetText(FText::FromString(FString::Printf(TEXT("%s   HP %.0f   เกราะ %.1f  %s"),
        Foes[static_cast<int32>(E.kind)], E.hp, E.guard,
        E.broken > 0 ? TEXT("เกราะแตก") : E.burn > 0 ? TEXT("ติดไฟ") : E.mark > 0 ? TEXT("ตรา") : TEXT(""))));
    EnemyHP->SetPercent(E.hp / E.maxHp);
    Guard->SetPercent(E.guard / E.maxGuard);
}
