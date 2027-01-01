#include "CourtPawn.h"
#include "CourtPrivate.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Serialization/BufferArchive.h"
#include "Serialization/MemoryReader.h"

namespace CourtTickets
{
    constexpr int32 Version=122089;
    FString File(){return FPaths::ProjectSavedDir()/TEXT("SaveGames/FamilyTickets.sav");}
    void Serial(FArchive& Ar,int32& Mark,bool& Active,SC::FHouseState& State,int32& Power,
                float& Pitch,float& Yaw,bool& Crouch,bool& Torch)
    {
        Ar<<Mark<<Active;
        Ar.Serialize(&State,sizeof(State));
        Ar<<Power<<Pitch<<Yaw<<Crouch<<Torch;
    }
}
void ACourtPawn::SaveTickets()
{
    RelayAvailable=Law.S.N.Reply==0;
    RelaySave=Law.S;
    RelaySave.Grip=RelaySave.VX=RelaySave.VY=0;
    RelayBits=LightBits;RelayTorch=Flash;RelayCrouch=Crouch;
    RelayYaw=TargetYaw;RelayPitch=TargetPitch;
    int32 Code=CourtTickets::Version;
    FBufferArchive Ar;
    CourtTickets::Serial(Ar,Code,RelayAvailable,RelaySave,RelayBits,RelayPitch,RelayYaw,RelayCrouch,RelayTorch);
    const FString File=CourtTickets::File(),Tmp=File+TEXT(".pending");
    IFileManager::Get().MakeDirectory(*FPaths::GetPath(File),true);
    if(!FFileHelper::SaveArrayToFile(Ar,*Tmp)||!IFileManager::Get().Move(*File,*Tmp,true,true))
        Message(TEXT("两张票的进度无法写入。主线存档仍然保留。"));
    NextSaveAt=Now+8.25f;
}

void ACourtPawn::ReadTickets()
{
    RelayAvailable=false;
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*CourtTickets::File())||Bytes.Num()<8||Bytes.Num()>1024)return;
    int32 FileId=0;
    FMemory::Memcpy(&FileId,Bytes.GetData(),4);
    constexpr int32 Body=int32(sizeof(SC::FHouseState));
    if(FileId==CourtTickets::Version-1&&Bytes.Num()==Body-40+28)
    {
        Bytes.InsertZeroed(8+Body-40,40);
        FileId=CourtTickets::Version;
        FMemory::Memcpy(Bytes.GetData(),&FileId,4);
    }
    if(FileId!=CourtTickets::Version||Bytes.Num()!=Body+28)return;
    FMemoryReader R(Bytes);
    int32 Code=0;bool Active=false;
    CourtTickets::Serial(R,Code,Active,RelaySave,RelayBits,RelayPitch,RelayYaw,RelayCrouch,RelayTorch);
    if(R.IsError()||Code!=CourtTickets::Version||!Active||R.Tell()!=R.TotalSize())return;
    if(!FMath::IsFinite(RelayYaw)||!FMath::IsFinite(RelayPitch))return;
    if(RelaySave.N.Coda<1||RelaySave.N.Coda>4||RelaySave.N.Reply!=0)return;
    float Values[sizeof(RelaySave)/sizeof(float)];
    FMemory::Memcpy(Values,&RelaySave,sizeof(Values));
    for(float Value:Values)if(!FMath::IsFinite(Value)||FMath::Abs(Value)>1.1e6f)return;
    RelayBits&=0x3FFFF;
    RelayAvailable=true;
}

void ACourtPawn::ResetStageView()
{
    LastFloor=0;LastNotice=int32(Law.S.N.Serial);
    BeforeDial=Law.S.N.Rotary;BeforeBeat=-.02f;LastFoot=-1;
    DoorReminder=Stuck=VoiceDelay=0;
    for(float& R:RecordPosition)R=0;
    SelectFloor(int32(Law.S.N.FloorNo));
}

void ACourtPawn::BeginTickets(bool Continue)
{
    if(!LastResult)return;
    const bool bLoad=Continue&&RelayAvailable;
    ResetAudio();
    Law.StartCoda(LastResult,LastPrivacy,LastChoice);
    Law.S.HalfYear=LastHalfYear?1.f:0.f;
    if(LastFish){Law.S.N.FishStage=11;Law.S.N.FishKnot=1;}
    if(bLoad){Law.S=RelaySave;Law.Restore();}
    Now=Law.S.Time;Accum=0;StepsAt=Law.S.Distance+.4f;NextDrop=Now+5.7f;NextSaveAt=Now+8;
    Eye=Focused=false;
    LightBits=bLoad?RelayBits:StartLit?0x3FFFF:0;
    Flash=bLoad?RelayTorch:StartTorch;Crouch=bLoad&&RelayCrouch;
    Yaw=TargetYaw=bLoad?RelayYaw:-75.17f;Pitch=TargetPitch=bLoad?RelayPitch:-4.815f;
    Head=Crouch?89.9f:153.6f;WalkWeight=0;GazeX=GazeY=0;
    LagRotation=FRotator(Pitch,Yaw,0);
    LagPosition=CourtLocal::Cm(Law.S.X,Law.S.Y,Head*.01);
    Voice=NAME_None;Beat=-1;SpotTone=-1;Spin=0;LastFacts=-1;
    HoldShake=-10;FlashUntil=MessageUntil=NoiseUntil=SoundCooldown=0;
    Toast.Reset();Caption.Reset();Noise.Reset();ShowControls=true;
    ResetStageView();
    Menu(EPanel::Walk);StartAudio();
    if(Law.S.N.Relay>0&&Law.S.N.Relay<18.8f)BeginRelayAudio(Law.S.N.Relay);
    Camera(.05f);Aim();
    if(!bLoad){Message(TEXT("小禾今天跑接力。妈还在医院。"),5.7f);SaveTickets();}
}

void ACourtPawn::NewFloor()
{
    const FName Clip=Voice;
    const float Offset=VoiceTime;
    ResetAudio();
    Eye=Crouch=Focused=false;
    Yaw=TargetYaw=-75.52f;Pitch=TargetPitch=-5.67f;
    Head=153.6f;WalkWeight=GazeX=GazeY=0;
    LagRotation=FRotator(Pitch,Yaw,0);
    LagPosition=CourtLocal::Cm(Law.S.X,Law.S.Y,1.536);
    MessageUntil=NoiseUntil=0;Beat=-1;SpotTone=-1;
    LastFoot=-1;StepsAt=Law.S.Distance+.37f;NextDrop=Now+4.79f;
    SelectFloor(int32(Law.S.N.FloorNo));
    StartAudio();
    if(!Clip.IsNone())Speak(Clip,Offset);
    const auto& Q=Law.S.N;
    Play(TEXT("Foot1"),LagPosition,.316f,.85f);
    Play(TEXT("Foot6"),LagPosition,.266f,.91f,.312f);
    if(Q.Coda)
        Cue(Q.FloorNo==1?TEXT("总机的拨号盘回到了原位"):TEXT("窗下有轻轻的呼吸声"));
    else if(Q.FloorNo==3)Cue(TEXT("电视重新响了。蓝帘又合上了。"));
    else if(Q.FloorNo==2)Cue(!Q.Privacy?TEXT("楼梯到了二楼。里面有人在敲饭盒。"):
        Q.Privacy==2?TEXT("楼道喇叭里响起三个外号。"):TEXT("听筒扣了回去。这一层很静。"));
    else
    {
        Cue(TEXT("一〇七，电话响了。"));
        for(int32 I=0;I<8;++I)Play(I%2?TEXT("Pipe2"):TEXT("Pipe1"),CourtLocal::Cm(.037,-3.647,1.32),.171f,I%2?1.31f:1.64f,.14f+.067f*I);
    }
    WriteSave();
}
