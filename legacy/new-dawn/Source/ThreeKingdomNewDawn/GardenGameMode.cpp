#include "GardenGameMode.h"

#include "DawnFighter.h"
#include "GardenArt.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "GameFramework/PlayerStart.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"

AGardenGameMode::AGardenGameMode()
{
    DefaultPawnClass = ADawnFighter::StaticClass();
}

void AGardenGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
    Super::InitGame(MapName, Options, ErrorMessage);
    using GardenArt::Shape;
    UWorld* World = GetWorld();
    World->SpawnActor<APlayerStart>(FVector(0, 0, 98), FRotator::ZeroRotator);
    ADirectionalLight* Sun = World->SpawnActor<ADirectionalLight>(FVector(0, 0, 1400), FRotator(-48, 35, 0));
    UDirectionalLightComponent* Light = CastChecked<UDirectionalLightComponent>(Sun->GetLightComponent());
    Light->SetMobility(EComponentMobility::Movable);
    Light->SetAtmosphereSunLight(true);
    ASkyLight* Fill = World->SpawnActor<ASkyLight>();
    Fill->GetLightComponent()->SetMobility(EComponentMobility::Movable);
    AActor* Garden = GardenArt::Group(World, FVector::ZeroVector);
    USkyAtmosphereComponent* Sky = NewObject<USkyAtmosphereComponent>(Garden);
    Sky->SetupAttachment(Garden->GetRootComponent());
    Sky->RegisterComponent();
    Fill->GetLightComponent()->RecaptureSky();
    USceneComponent* Ground = Garden->GetRootComponent();
    Shape(Ground, TEXT("Cube"), {3500, 0, -20}, {115, 60, .4}, 0x819F57, FRotator::ZeroRotator, true);
    Shape(Ground, TEXT("Cylinder"), {160, 0, 0}, {10, 10, .02}, 0xDAB783);
    for (int32 i = 0; i < 20; ++i)
    {
        const float Angle = i * PI / 10;
        const FVector Point(1430 * FMath::Cos(Angle), 1430 * FMath::Sin(Angle), 0);
        if (Point.X > 0 && FMath::Abs(Point.Y) < 1100) continue;
        Shape(Ground, TEXT("Cylinder"), Point + FVector(0, 0, 120), {.55, .55, 2.4}, 0x6B3930);
        Shape(Ground, TEXT("Sphere"), Point + FVector(-48, 0, 260), {2.7, 3.5, 1.9}, 0xED89A4);
        Shape(Ground, TEXT("Sphere"), Point + FVector(65, 30, 320), {2.5, 2.8, 2.2}, 0xFFB8C0);
        Shape(Ground, TEXT("Sphere"), Point * 2.5, {22, 22, 12.0 + i % 4 * 3.0}, 0x568D7B);
    }
    Shape(Ground, TEXT("Cylinder"), {1000, -90, 60}, {.75,.75,1.2}, 0x744582);
    Shape(Ground, TEXT("Sphere"), {1000, -90, 142}, {.8,.8,.8}, 0xE9AE8B);
    Shape(Ground, TEXT("Cube"), {4850, 0, 0}, {13, 55, .02}, 0x409898);
    Shape(Ground, TEXT("Cube"), {4850, 0, 3}, {14, 5.7, .04}, 0x9A5335);
    Shape(Ground, TEXT("Cube"), {8000, 0, 60}, {1.5, 4.2, 1.2}, 0xA23228);
    Shape(Ground, TEXT("Cylinder"), {3100, 950, 90}, {1.2,1.2,1.7}, 0x983522);
    for (const int32 Side : {-1, 1})
    {
        Shape(Ground, TEXT("Cube"), {3450, 920.0 * Side, 160}, {4, 5.8, 3.2}, 0xD9B280);
        Shape(Ground, TEXT("Cone"), {3450, 920.0 * Side, 385}, {7, 8, 2.2}, 0x35545A);
        Shape(Ground, TEXT("Cube"), {4850, 295.0 * Side, 90}, {14, .2, .19}, 0xAB3124);
        Shape(Ground, TEXT("Cylinder"), {900, 180.0 * Side, 180}, {.33, .33, 3.6}, 0x9A3432);
        Shape(Ground, TEXT("Cube"), {900, 180.0 * Side, 270}, {.12, .88, 1.5}, 0xEDAC3B);
    }
    Shape(Ground, TEXT("Cube"), {900, 0, 370}, {1.2, 5.6, .4}, 0x35545A);
}
