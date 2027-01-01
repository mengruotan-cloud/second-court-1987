#pragma once
#include "CourtPawn.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/Engine.h"
#include "Sound/SoundBase.h"

namespace SC=SecondCourt;
namespace CourtLocal
{
    inline FVector Cm(double X,double Y,double Z){return {Y*100.,X*100.,Z*100.};}
    inline FName N(const FString& S){return FName(*S);}
    inline bool Near(const SC::FHouseState& State,float X,float Y,float Range)
    {
        return SC::SqDist(State.X,State.Y,X,Y)<=Range*Range;
    }
    template<class T> T* Make(AActor* Owner,FVector Position)
    {
        T* Object=NewObject<T>(Owner);
        Object->SetupAttachment(Owner->GetRootComponent());
        Object->SetAbsolute(true,true,true);
        Object->SetMobility(EComponentMobility::Movable);
        Object->SetWorldLocation(Position);
        Owner->AddInstanceComponent(Object);
        Object->RegisterComponent();
        return Object;
    }
    template<class T> T* Load(const TCHAR* Folder,const FString& Key)
    {
        const FString Address=FString::Printf(TEXT("/Game/House/%s/%s.%s"),Folder,*Key,*Key);
        return LoadObject<T>(nullptr,*Address);
    }
    constexpr float X[3]={-3.69f,3.45f,-2.47f};
    constexpr float Y[3]={.014f,.017f,1.49f};
    constexpr int32 Room[3]={305,309,310};
    constexpr int32 Need[3]={SC::Transfer,SC::Statement,SC::Witness};
    inline FName ReplyName(int32 I){return N(FString::Printf(TEXT("Reply%d"),Room[I]));}
    inline FVector Knob(int32 I){return I==1?Cm(.282,-.19,.904):I==2?Cm(-.036,1.579,.905):Cm(3.232,1.58,.905);}
    inline FVector Tube(int32 I){return Cm(-5.485+.79*I,3.928,1.37);}
    inline const TCHAR* Texture(int32 Id,bool Back=false)
    {
        if(Back)
        {
            if(Id==23)return TEXT("Card87B");
            if(Id==24)return TEXT("TwinsB");
            if(Id==25)return TEXT("TraceFishB");
            if(Id==SC::Slip)return TEXT("SlipB");
            if(Id==SC::Statement)return TEXT("Letter");
            if(Id==SC::Witness)return TEXT("ProofB");
            return TEXT("Paper");
        }
        switch(Id)
        {
        case SC::Slip:return TEXT("SlipA");
        case SC::Transfer:return TEXT("Move");
        case SC::Housing:return TEXT("Wait");
        case SC::Receipt:return TEXT("Roster");
        case SC::Witness:return TEXT("Proof");
        case SC::Note:return TEXT("Notice");
        case SC::Statement:return TEXT("WitnessLine");
        case SC::Luggage:return TEXT("Luggage");
        case SC::Card305:return TEXT("Doorcard305");
        case SC::Card309:return TEXT("Doorcard309");
        case SC::Card310:return TEXT("Doorcard310");
        case 21:return TEXT("Calendar");
        case 23:return TEXT("Card87");
        case 24:return TEXT("Twins");
        case 25:return TEXT("TraceFish");
        default:return TEXT("Paper");
        }
    }
    inline const TCHAR* Paper(int32 Id)
    {
        switch(Id)
        {
        case SC::Cassette:return TEXT("西组 · 双面磁带");
        case SC::Slip:return TEXT("退回的借住单");
        case SC::Transfer:return TEXT("许家调动存根");
        case SC::Housing:return TEXT("困难户分房候补");
        case SC::Receipt:return TEXT("疏散点名回执");
        case SC::Witness:return TEXT("锅炉房交接联");
        case SC::Note:return TEXT("住房复核通知");
        case SC::Statement:return TEXT("赵师傅的证词");
        case SC::Luggage:return TEXT("行李牌");
        case SC::Card305:return TEXT("三〇五　钥匙交接联");
        case SC::Card309:return TEXT("三〇九　复查存根");
        case SC::Card310:return TEXT("三一〇　医务所留卡");
        case 21:return TEXT("十二月十七日");
        case 23:return TEXT("小禾的明信片");
        case 24:return TEXT("两张校运会家长票");
        case 25:return TEXT("三〇九 · 铅笔拓片");
        default:return TEXT("档案");
        }
    }
    inline FName ShiftClip(int32 I)
    {
        static const FName Names[]={TEXT("Lent"),TEXT("Seats"),TEXT("Wire"),TEXT("Repeat"),TEXT("Return"),TEXT("Blind"),TEXT("Final")};
        return I>=0&&I<7?Names[I]:NAME_None;
    }
    inline int32 Recording(FName K)
    {
        for(int32 I=0;I<7;++I)if(K==ShiftClip(I))return I;
        return INDEX_NONE;
    }
    inline int32 RoomAt(const SC::FHouseState& S){return SC::FNights::Room(S.X,S.Y);}
    inline int32 LightIndex(int32 Floor,int32 Room){return 6*FMath::Clamp(Floor-1,0,2)+FMath::Clamp(Room,0,5);}
    inline const TCHAR* Ending(int32 Id)
    {
        static const TCHAR* Names[]={TEXT(""),TEXT("照旧"),TEXT("补名"),TEXT("两个人作证"),TEXT("应声")};
        return Names[FMath::Clamp(Id,0,4)];
    }
}
