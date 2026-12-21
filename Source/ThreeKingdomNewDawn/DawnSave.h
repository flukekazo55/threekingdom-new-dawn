#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "DawnSave.generated.h"

UCLASS()
class THREEKINGDOMNEWDAWN_API UDawnSave : public USaveGame
{
    GENERATED_BODY()
public:
    UPROPERTY(SaveGame) TArray<int32> Words;
};
