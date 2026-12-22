#pragma once

#include "CoreMinimal.h"

class UStaticMeshComponent;
class USceneComponent;

namespace GardenArt
{
    AActor* Group(UWorld* World, FVector Origin);
    UStaticMeshComponent* Shape(USceneComponent* Parent, const TCHAR* Mesh, FVector Offset,
        FVector Scale, uint32 RGB, FRotator Tilt = FRotator::ZeroRotator, bool Solid = false);
}
