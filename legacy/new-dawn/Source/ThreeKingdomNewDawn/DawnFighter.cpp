#include "DawnFighter.h"

#include "GardenArt.h"
#include "DawnSave.h"
#include "Kismet/GameplayStatics.h"
#include "GardenHUD.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DrawDebugHelpers.h"
#include "Engine/LocalPlayer.h"
#include "Engine/SkeletalMesh.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
const FString SlotName = TEXT("NewDawn_Act1");
const FName HeroKeys[] = {TEXT("LiuBei"), TEXT("GuanYu"), TEXT("ZhangFei")};
FVector WorldPos(Dawn::Vec P, double Height = 0) { return FVector(100 * P.x, 100 * P.y, Height); }

Dawn::Balance LoadHeroes(UObject* Owner)
{
    FString CSV;
    UDataTable* Data = NewObject<UDataTable>(Owner);
    Data->RowStruct = FDawnHeroRow::StaticStruct();
    if (!FFileHelper::LoadFileToString(CSV, *(FPaths::ProjectContentDir() / TEXT("Data/Heroes.csv"))) ||
        Data->CreateTableFromCSVString(CSV).Num() || Data->GetRowNames().Num() != 3)
    {
        UE_LOG(LogTemp, Error, TEXT("Invalid Heroes.csv or duplicate IDs. Using garden defaults."));
        return Dawn::Defaults;
    }
    Dawn::Balance Result{};
    for (int32 Index = 0; Index < 3; ++Index)
    {
        const FDawnHeroRow* Row = Data->FindRow<FDawnHeroRow>(HeroKeys[Index], TEXT("Garden"));
        if (!Row || !(Row->MaxHp > 0 && Row->Cooldown > 0 && Row->Damage > 0 && Row->Stagger > 0 && Row->Range > 0 &&
            Row->SecondaryCooldown > 0 && Row->SpecialDamage > 0 && Row->UltimateDamage > 0))
        {
            UE_LOG(LogTemp, Error, TEXT("Invalid hero row %s. Using garden defaults."), *HeroKeys[Index].ToString());
            return Dawn::Defaults;
        }
        Result[Index] = {Row->MaxHp, Row->Cooldown, Row->Damage, Row->Stagger, Row->Range,
            Row->SecondaryCooldown, Row->SpecialDamage, Row->UltimateDamage};
    }
    return Result;
}
}

ADawnFighter::ADawnFighter()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(36, 80);
    GetCharacterMovement()->MaxWalkSpeed = Dawn::WalkSpeed * 100;
    GetCharacterMovement()->bOrientRotationToMovement = false;
    bUseControllerRotationYaw = false;
    Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("FollowArm"));
    Arm->SetupAttachment(RootComponent);
    Arm->TargetArmLength = 430;
    Arm->TargetOffset = FVector(0, 0, 45);
    Arm->bUsePawnControlRotation = true;
    UCameraComponent* Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
    Camera->SetupAttachment(Arm, USpringArmComponent::SocketName);
    Camera->FieldOfView = 72;
}

const FDawnLook* ADawnFighter::Look(Dawn::Hero Id) const
{
    return Looks.Find(HeroKeys[static_cast<int32>(Id)]);
}

void ADawnFighter::BeginPlay()
{
    Super::BeginPlay();
    Combat = Dawn::Battle(LoadHeroes(this));
    if (UGameplayStatics::DoesSaveGameExist(SlotName, 0))
    {
        const auto* Save = Cast<UDawnSave>(UGameplayStatics::LoadGameFromSlot(SlotName, 0));
        if (Save && (Save->Words.Num() == static_cast<int32>(LastSave.size()) ||
            (Save->Words.Num() == 30 && Save->Words[0] == 1)))
        {
            for (int32 i = 0; i < Save->Words.Num(); ++i) LastSave[i] = Save->Words[i];
            bSaveError = !Combat.restore(LastSave);
            if (!bSaveError) SetActorLocation(WorldPos(Combat.player, 82));
        }
        else bSaveError = true;
    }
    LastSave = Combat.story.save();
    BuildCast();
    UpdateArt();
}

void ADawnFighter::WriteProgress()
{
    const auto Values = Combat.story.save();
    if (bSaveError || Values == LastSave) return;
    auto* Save = NewObject<UDawnSave>();
    Save->Words.Append(Values.data(), static_cast<int32>(Values.size()));
    if (UGameplayStatics::SaveGameToSlot(Save, SlotName, 0)) LastSave = Values;
    else bSaveError = true;
}

void ADawnFighter::Recruit(int32 Count, bool bPractice)
{
    if (!bInnOpen || (bSaveError && !bPractice)) return;
    const auto Before = Combat.story;
    Dawn::Campaign Next = bPractice ? Dawn::Campaign{} : Before;
    if (bPractice) Next.tickets = 10;
    if (Count == 0 ? !Next.exchange() : !Next.recruit(Count, bPractice ? 731u : static_cast<unsigned>(FMath::Rand())))
    {
        InnResult = Count ? TEXT("ตั๋วไม่พอ") : TEXT("ต้องใช้ตราฝึก 10 ชิ้น");
        return;
    }
    if (!bPractice)
    {
        Combat.story = Next;
        WriteProgress();
        if (bSaveError) { Combat.story = Before; InnResult = TEXT("บันทึกไม่ได้"); return; }
    }
    if (Count == 0) { InnResult = TEXT("ได้รับตำราฝึก 1 เล่ม"); return; }
    const TCHAR* Prizes[] = {TEXT("กระบี่"), TEXT("ง้าว"), TEXT("ทวน"), TEXT("เกราะ"), TEXT("จี้"),
        TEXT("กระบี่หายาก"),TEXT("ง้าวหายาก"),TEXT("ทวนหายาก"),TEXT("เกราะหายาก"),TEXT("จี้หายาก"),
        TEXT("เล่าปี่"), TEXT("กวนอู"), TEXT("เตียวหุย")};
    InnResult = bPractice ? TEXT("ทดลอง  ") : TEXT("ได้รับ  ");
    for (int32 i = Next.draws-Count; i < Next.draws; ++i)
        InnResult += FString(Prizes[Next.history[i]]) + ((i+1)%5 == 0 ? TEXT("\n") : TEXT("  "));
}

void ADawnFighter::EndPlay(const EEndPlayReason::Type Reason)
{
    WriteProgress();
    if (Display) Display->RemoveFromParent();
    if (APlayerController* PC = Cast<APlayerController>(GetController()))
        if (auto* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
            if (Mapping) Subsystem->RemoveMappingContext(Mapping);
    for (AActor* Target : Targets) if (IsValid(Target)) Target->Destroy();
    Super::EndPlay(Reason);
}

void ADawnFighter::SetupPlayerInputComponent(UInputComponent* Input)
{
    Super::SetupPlayerInputComponent(Input);
    UEnhancedInputComponent* Enhanced = CastChecked<UEnhancedInputComponent>(Input);
    APlayerController* PC = CastChecked<APlayerController>(Controller);
    auto* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer());
    if (!Subsystem) return;
    if (Mapping) Subsystem->RemoveMappingContext(Mapping);
    Mapping = NewObject<UInputMappingContext>(this);
    auto Map = [this](FKey Key, EInputActionValueType Type = EInputActionValueType::Boolean)
    {
        UInputAction* InputAction = NewObject<UInputAction>(Mapping);
        InputAction->ValueType = Type;
        Mapping->MapKey(InputAction, Key);
        return InputAction;
    };
    const FKey Directions[] = {EKeys::W, EKeys::S, EKeys::D, EKeys::A};
    for (int32 i = 0; i < 4; ++i)
    {
        UInputAction* Direction = Map(Directions[i]);
        for (auto Event : {ETriggerEvent::Triggered, ETriggerEvent::Completed, ETriggerEvent::Canceled})
            Enhanced->BindAction(Direction, Event, this, &ADawnFighter::SetMove, i / 2, i % 2 ? -1.f : 1.f);
    }
    Enhanced->BindAction(Map(EKeys::MouseX, EInputActionValueType::Axis1D), ETriggerEvent::Triggered, this, &ADawnFighter::Turn, true);
    Enhanced->BindAction(Map(EKeys::MouseY, EInputActionValueType::Axis1D), ETriggerEvent::Triggered, this, &ADawnFighter::Turn, false);
    const FKey Buttons[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::LeftMouseButton, EKeys::E,
        EKeys::LeftShift, EKeys::MiddleMouseButton, EKeys::SpaceBar, EKeys::T, EKeys::RightMouseButton,
        EKeys::Q, EKeys::R, EKeys::F, EKeys::Tab, EKeys::B, EKeys::I, EKeys::Up, EKeys::Down, EKeys::Enter, EKeys::U,
        EKeys::H, EKeys::J, EKeys::K, EKeys::P, EKeys::C, EKeys::M};
    for (int32 i = 0; i < static_cast<int32>(UE_ARRAY_COUNT(Buttons)); ++i)
    {
        UInputAction* Mapped = Map(Buttons[i]);
        Enhanced->BindAction(Mapped, ETriggerEvent::Started, this, &ADawnFighter::Button, i);
        if (Buttons[i] == EKeys::RightMouseButton)
            Enhanced->BindAction(Mapped, ETriggerEvent::Completed, this, &ADawnFighter::Button, 26);
    }
    Subsystem->AddMappingContext(Mapping, 0);
    PC->SetControlRotation(FRotator(-21, 0, 0));
    if (!Display)
    {
        Display = CreateWidget<UGardenHUD>(PC, UGardenHUD::StaticClass());
        Display->AddToViewport();
    }
}

void ADawnFighter::SetMove(const FInputActionValue& Value, int32 Axis, float Sign)
{
    if (Value.Get<bool>()) Movement[Axis] = Sign;
    else if (Movement[Axis] == Sign) Movement[Axis] = 0;
}

void ADawnFighter::Turn(const FInputActionValue& Value, bool bYaw)
{
    if (!Controller) return;
    FRotator View = Controller->GetControlRotation();
    if (bYaw && Combat.locked < 0) View.Yaw += Value.Get<float>() * .24f;
    if (!bYaw) View.Pitch = FMath::Clamp(FRotator::NormalizeAxis(View.Pitch) + Value.Get<float>() * .24, -62., -6.);
    Controller->SetControlRotation(View);
}

void ADawnFighter::Button(const FInputActionValue&, int32 ButtonId)
{
    switch (ButtonId)
    {
        case 3: Combat.start(Dawn::Action::Normal); break;
        case 4: Combat.start(Dawn::Action::Skill); break;
        case 5:
        {
            const FVector Direction = MoveDirection();
            Combat.move = {float(Direction.X), float(Direction.Y)};
            Combat.start(Dawn::Action::Dodge);
            break;
        }
        case 6: Combat.toggleLock(); break;
        case 7: if (Combat.canWalk()) Jump(); break;
        case 8:
            Combat.restart();
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocation(FVector(0, 0, 82));
            Controller->SetControlRotation(FRotator(-21, 0, 0));
            break;
        case 9: Combat.start(Dawn::Action::Special); break;
        case 10: Combat.start(Dawn::Action::Secondary); break;
        case 11: Combat.start(Dawn::Action::Ultimate); break;
        case 12: Combat.interact(); break;
        case 13: bTeamOpen = !bTeamOpen; bInnOpen = bMapOpen = bBagOpen = false; break;
        case 14: Combat.useBun(); break;
        case 15: bBagOpen = !bBagOpen; bInnOpen = bMapOpen = bTeamOpen = false; break;
        case 16: if (bBagOpen) BagIndex = (BagIndex + 7) % 8; break;
        case 17: if (bBagOpen) BagIndex = (BagIndex + 1) % 8; break;
        case 18:
            if (bBagOpen)
            {
                const int32 Hero = static_cast<int32>(Combat.current().id);
                if (BagIndex < 5) Combat.story.equip(BagIndex, Hero);
                else Combat.story.train(Hero, BagIndex - 5);
            }
            break;
        case 19: if (bBagOpen && BagIndex < 5) Combat.story.upgrade(BagIndex); break;
        case 20: bInnOpen = !bInnOpen; bMapOpen = bBagOpen = bTeamOpen = false; break;
        case 21: Recruit(1, false); break;
        case 22: Recruit(10, false); break;
        case 23: Recruit(10, true); break;
        case 24: Recruit(0, false); break;
        case 25: bMapOpen = !bMapOpen; bInnOpen = bBagOpen = bTeamOpen = false; break;
        case 26: Combat.release(); break;
        default: Combat.select(ButtonId);
    }
}

FVector ADawnFighter::MoveDirection() const
{
    return FRotator(0, Controller->GetControlRotation().Yaw, 0)
        .RotateVector(FVector(Movement.X, Movement.Y, 0)).GetSafeNormal();
}

void ADawnFighter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Controller || Targets.Num() != Dawn::EnemyCount) return;
    const FVector Here = GetActorLocation();
    Combat.player = {float(Here.X * .01), float(Here.Y * .01)};
    const FVector Wish = MoveDirection();
    Combat.move = {float(Wish.X), float(Wish.Y)};
    if (Combat.canWalk()) AddMovementInput(Wish);
    else if (!GetCharacterMovement()->IsFalling()) GetCharacterMovement()->StopMovementImmediately();
    Combat.advance(DeltaSeconds, false);
    WriteProgress();
    const FVector Destination = WorldPos(Combat.player, Here.Z);
    if (!Here.Equals(Destination, .01)) SetActorLocation(Destination, true);
    const double Yaw = WorldPos(Combat.facing).Rotation().Yaw;
    SetActorRotation(FRotator(0, Yaw, 0));
    if (Combat.locked >= 0)
    {
        const FRotator View = Controller->GetControlRotation();
        Controller->SetControlRotation(FMath::RInterpTo(View, FRotator(View.Pitch, Yaw, 0), DeltaSeconds, 13.f));
    }
    UpdateArt();
    if (Display) Display->Refresh(*this);
}

void ADawnFighter::BuildCast()
{
    using GardenArt::Shape;
    const uint32 Robes[] = {0x1E9872, 0x176844, 0xAC3331};
    const uint32 Hats[] = {0xA63430, 0x168358, 0x43261B};
    for (int32 i = 0; i < 3; ++i)
    {
        USceneComponent* StandIn = NewObject<USceneComponent>(this);
        StandIn->SetupAttachment(GetRootComponent());
        StandIn->RegisterComponent();
        Doubles.Add(StandIn);
        Shape(StandIn, TEXT("Cylinder"), {0, 0, -43}, {.67, .67, .72}, Robes[i]);
        Shape(StandIn, TEXT("Sphere"), {0, 0, 9}, {.8, .8, .8}, 0xFFBB8D);
        Shape(StandIn, TEXT("Sphere"), {-7, 0, 29}, {.88, .88, .62}, Hats[i]);
        Shape(StandIn, TEXT("Cylinder"), {0, 0, 60}, {.3, .3, .22}, 0xF4B948);
        for (int32 Side : {-1, 1})
            Shape(StandIn, TEXT("Sphere"), {37, 12.0 * Side, 8}, {.06, .07, .13}, 0x37201A);
        if (i == 0)
            for (int32 Side : {-1, 1})
                Shape(StandIn, TEXT("Cube"), {33, 38.0 * Side, -6}, {.12, .05, .95}, 0x84EDCB, FRotator(-30, 0, 0));
        else
        {
            Shape(StandIn, TEXT("Cylinder"), {25, 28, -4}, {.07, .07, 1.9}, 0x58312B, FRotator(-25, 0, 0));
            Shape(StandIn, TEXT("Cone"), {70, 28, 90}, {i == 1 ? .31 : .14, .12, .48}, 0xD6E5CE, FRotator(-25, 0, 0));
        }
    }
    for (int32 i = 0; i < Dawn::EnemyCount; ++i)
    {
        AActor* Target = GardenArt::Group(GetWorld(), WorldPos(Combat.enemies[i].pos));
        Targets.Add(Target);
        USceneComponent* Root = Target->GetRootComponent();
        Shape(Root, TEXT("Cylinder"), {0, 0, 47}, {.55, .55, .94}, i ? 0x5F4335 : 0xAD663B);
        Shape(Root, TEXT("Cube"), {0, 0, 85}, {.18, 1.42, .16}, 0x7C4423);
        Shape(Root, TEXT("Sphere"), {0, 0, 117}, {.68, .68, .7}, i ? 0xFFBD90 : 0xE2AD69);
        Shape(Root, TEXT("Cylinder"), {0, 0, 130}, {.73, .73, .16}, i ? 0xFFCC1A : 0xBA3736);
        if (Combat.enemies[i].kind == Dawn::EnemyKind::Archer)
        {
            for (int32 Side : {-1, 1})
                Shape(Root, TEXT("Cylinder"), {49, 42, 85.0 + Side * 36}, {.07, .07, .88},
                    0x763F1D, FRotator(31.0 * Side, 0, 0));
            Shape(Root, TEXT("Cylinder"), {29, 42, 85}, {.02, .02, 1.5}, 0xFFE4B8);
        }
        else if (Combat.enemies[i].kind == Dawn::EnemyKind::Captain)
        {
            Shape(Root, TEXT("Cube"), {38, -23, 69}, {.2, 1.02, 1.3}, 0x364957);
            Shape(Root, TEXT("Cube"), {50, -23, 69}, {.06, .6, .6}, 0xFFBC56, FRotator(0, 0, 45));
            Target->SetActorScale3D(FVector(1.16));
        }
        else if (Combat.enemies[i].kind == Dawn::EnemyKind::Boss)
        {
            Shape(Root, TEXT("Cone"), {0, 0, 166}, {.7, .7, .45}, 0xD1A03B);
            for (int32 Side : {-1,1})
                Shape(Root, TEXT("Cube"), {19, 61.0 * Side, 83}, {.03, .21, .44}, 0xFF3F29);
        }
        else if (Combat.enemies[i].kind == Dawn::EnemyKind::Spear)
        {
            Shape(Root, TEXT("Cylinder"), {50, 40, 85}, {.06, .06, 2.2}, 0x633C27, FRotator(-90, 0, 0));
            Shape(Root, TEXT("Cone"), {164, 40, 85}, {.15, .15, .33}, 0xC9DCD5, FRotator(-90, 0, 0));
        }
    }
}

void ADawnFighter::UpdateArt()
{
    const Dawn::Hero Id = Combat.current().id;
    const int32 Index = static_cast<int32>(Id);
    const FDawnLook* Art = Look(Id);
    const bool bReal = Art && Art->Body;
    const bool bRunning = Combat.canWalk() && GetVelocity().SizeSquared2D() > 25;
    const bool bSwing = Combat.action != Dawn::Action::Idle && Combat.action != Dawn::Action::Dodge;
    const float Phase = Combat.duration > 0 ? static_cast<float>(Combat.actionTime / Combat.duration) : 0;
    if (Index != LastHero)
    {
        for (int32 i = 0; i < 3; ++i) Doubles[i]->SetVisibility(!bReal && i == Index, true);
        GetMesh()->SetVisibility(bReal);
        if (bReal)
        {
            GetMesh()->SetSkeletalMesh(Art->Body);
            GetMesh()->SetRelativeTransform(Art->MeshOffset);
            for (FName Bone : {FName(TEXT("phoenix_cross")), FName(TEXT("dragon_head")), FName(TEXT("imugi_head"))})
                if (GetMesh()->GetBoneIndex(Bone) != INDEX_NONE) GetMesh()->HideBoneByName(Bone, PBO_None);
        }
    }
    if (bReal && (Index != LastHero || LastAction != Combat.action || bWasMoving != bRunning))
    {
        UAnimSequence* Clip = bSwing ? Art->Attack.Get() : bRunning ? Art->Run.Get() : Art->Idle.Get();
        if (Clip) GetMesh()->PlayAnimation(Clip, !bSwing);
    }
    Doubles[Index]->SetRelativeRotation(FRotator(Combat.action == Dawn::Action::Dodge ? -32 : 0,
        bSwing ? 68 * FMath::Sin(PI * Phase) : 0, 0));
    LastHero = Index;
    LastAction = Combat.action;
    bWasMoving = bRunning;
    for (int32 i = 0; i < Dawn::EnemyCount; ++i)
    {
        const auto& Enemy = Combat.enemies[i];
        const FVector Pos = WorldPos(Enemy.pos);
        Targets[i]->SetActorHiddenInGame(!Enemy.alive());
        Targets[i]->SetActorLocation(Pos);
        if (Enemy.kind == Dawn::EnemyKind::Boss)
            Targets[i]->SetActorScale3D(FVector(Enemy.golden ? 1.65 : 1.38));
        const Dawn::Vec Aim = Enemy.warning > 0 ? Enemy.aim : Combat.player - Enemy.pos;
        if (Enemy.warning > 0)
        {
            const FVector Base = Pos + FVector(0, 0, 8);
            DrawDebugDirectionalArrow(GetWorld(), Base, Base + WorldPos(Aim) * Enemy.reach(), 60,
                FColor::Red, false, 0, 0, 7);
        }
        Targets[i]->SetActorRotation(FRotator(Enemy.hitFlash > 0 ? 8 : 0, WorldPos(Aim).Rotation().Yaw, 0));
        if (Combat.locked == i) DrawDebugSphere(GetWorld(), Pos + FVector(0, 0, 185), 12, 12, FColor::Yellow);
    }
    auto Zone = [this](Dawn::Vec Center, float Radius, FColor Color)
    {
        DrawDebugCircle(GetWorld(), WorldPos(Center, 7), Radius * 100, 48, Color,
            false, 0, 0, 5, FVector::ForwardVector, FVector::RightVector, false);
    };
    if (Combat.story.has(Dawn::Bridge)) Zone(Dawn::HillRest, 1.6f, FColor::Yellow);
    if (Combat.story.has(Dawn::Granary)) Zone(Dawn::Store, 1.7f, FColor::Green);
    if (!Combat.story.has(Dawn::Chest)) Zone(Dawn::Treasure, 1.5f, FColor::Yellow);
    if (Combat.curseTime > 0) Zone(Combat.darkZone, Dawn::FieldRadius, FColor::Purple);
    Zone(Dawn::CurseCenter, Dawn::FieldRadius, FColor::Purple);
    Zone(Dawn::RestPoint, 1.6f, Combat.rested ? FColor::Green : FColor::Yellow);
    if (Combat.healTime > 0) Zone(Combat.sanctuary, Dawn::FieldRadius, FColor::Green);
    if (Combat.current().shield > 0 || Combat.rallyShield > 0)
        DrawDebugCircle(GetWorld(), WorldPos(Combat.player, 24), 68, 32, FColor::Cyan,
            false, 0, 0, 5, FVector::ForwardVector, FVector::RightVector, false);
    if (Combat.oath.fireTime > 0)
        DrawDebugCircle(GetWorld(), WorldPos(Combat.oath.fireCenter, 10), 300, 48, FColor::Orange,
            false, 0, 0, 8, FVector::ForwardVector, FVector::RightVector, false);
}
