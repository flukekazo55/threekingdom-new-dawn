#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GardenGameMode.generated.h"

UCLASS()
class THREEKINGDOMNEWDAWN_API AGardenGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AGardenGameMode();
    virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
};
