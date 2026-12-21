#include "GardenArt.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"

AActor* GardenArt::Group(UWorld* World, FVector Origin)
{
    AActor* GroupActor = World->SpawnActor<AActor>();
    USceneComponent* Root = NewObject<USceneComponent>(GroupActor);
    GroupActor->SetRootComponent(Root);
    Root->RegisterComponent();
    GroupActor->SetActorLocation(Origin);
    return GroupActor;
}

UStaticMeshComponent* GardenArt::Shape(USceneComponent* Parent, const TCHAR* Mesh, FVector Offset,
    FVector Scale, uint32 RGB, FRotator Tilt, bool Solid)
{
    UStaticMeshComponent* Part = NewObject<UStaticMeshComponent>(Parent->GetOwner());
    Part->SetupAttachment(Parent);
    Part->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Mesh, Mesh)));
    Part->SetRelativeLocationAndRotation(Offset, Tilt);
    Part->SetRelativeScale3D(Scale);
    Part->SetCollisionProfileName(Solid ? TEXT("BlockAll") : TEXT("NoCollision"));
    Part->RegisterComponent();
    if (UMaterialInstanceDynamic* Paint = Part->CreateDynamicMaterialInstance(0))
    {
        Paint->SetVectorParameterValue(TEXT("Color"), FLinearColor::FromSRGBColor(
            FColor((RGB >> 16) & 255, (RGB >> 8) & 255, RGB & 255)));
    }
    return Part;
}
