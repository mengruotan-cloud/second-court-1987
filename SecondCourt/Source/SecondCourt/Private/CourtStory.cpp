#include "CourtPawn.h"
#include "CourtPrivate.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Serialization/BufferArchive.h"
#include "Serialization/MemoryReader.h"
#include "Kismet/KismetSystemLibrary.h"

using CourtLocal::Cm;
using CourtLocal::N;

namespace CourtFile
{
    inline FString Path(){return FPaths::ProjectSavedDir()/TEXT("SaveGames/ThirdFloor.sav");}
    constexpr int32 Version=3112717;
    constexpr int32 MaxBits=(1<<20)-1;
    inline void IO(FArchive& A,int32& Id,SC::FHouseState& S,int32& Seen,FName& Sound,float& Offset,
                   float& Pitch,float& Yaw,bool& Crouch,bool& Flash,bool& Bulb,bool& Flicker,bool& Captions,float& Sway,float& Exposure)
    {
        A<<Id;
        A.Serialize(&S,sizeof(S));
        int32 Active=Sound==TEXT("MotherA")?1:Sound==TEXT("MotherB")?2:Sound==TEXT("MotherC")?3:0;
        if(CourtLocal::Recording(Sound)>=0)Active=CourtLocal::Recording(Sound)+4;
        A<<Seen<<Active<<Offset<<Pitch<<Yaw<<Crouch<<Flash<<Bulb<<Flicker<<Captions<<Sway<<Exposure;
        if(A.IsLoading())
        {
            const TCHAR* K[]={TEXT("None"),TEXT("MotherA"),TEXT("MotherB"),TEXT("MotherC")};
            Sound=Active>=4?CourtLocal::ShiftClip(Active-4):FName(K[FMath::Clamp(Active,0,3)]);
        }
    }
}

void ACourtPawn::WriteSave(bool OnlySeen)
{
    if(!OnlySeen&&Law.S.N.Coda){SaveTickets();return;}
    if(!OnlySeen)
    {
        if(Law.S.End||Law.S.Posted)return;
        SavePoint=Law.S;
        SavePoint.Grip=SavePoint.VX=SavePoint.VY=0;
        SaveTorch=Flash;SaveLight=Bulb;SaveCrouch=Crouch;SavedBits=LightBits;
        SavedYaw=TargetYaw;SavedPitch=TargetPitch;
        SavedVoice=Voice;SavedVoiceTime=VoiceTime;
        HasSave=true;
    }
    if(!HasSave)return;
    int32 Magic=CourtFile::Version;
    FBufferArchive B;
    CourtFile::IO(B,Magic,SavePoint,Seen,SavedVoice,SavedVoiceTime,SavedPitch,SavedYaw,SaveCrouch,SaveTorch,SaveLight,Flicker,SoundCaptions,Sway,ExposureOffset);
    int32 PackedLights=(SavedBits&0x3FFFF)|((BeamIndex+1)<<18)|(LastHalfYear?(1<<20):0);
    B<<PackedLights<<StartLit<<LastResult<<LastPrivacy<<LastChoice<<StartTorch<<LastFish;
    const FString File=CourtFile::Path(),Stage=File+TEXT(".pending");
    IFileManager::Get().MakeDirectory(*FPaths::GetPath(File),true);
    if(!FFileHelper::SaveArrayToFile(B,*Stage)||!IFileManager::Get().Move(*File,*Stage,true,true))
        Message(TEXT("本机存档写入失败。本次调查可继续。"),5);
    NextSaveAt=Now+10.75f;
}

void ACourtPawn::ReadSave()
{
    TArray<uint8> Bytes;
    HasSave=false;
    if(!FFileHelper::LoadFileToArray(Bytes,*CourtFile::Path())||Bytes.Num()<int32(sizeof(SavePoint))+4||Bytes.Num()>1024)return;
    int32 FileCode=0;
    FMemory::Memcpy(&FileCode,Bytes.GetData(),4);
    // FMemoryWriter serializes each boolean in a 32-bit slot in this format.
    constexpr int32 Body=int32(sizeof(SC::FHouseState));
    if(FileCode==CourtFile::Version-1)
    {
        if(Bytes.Num()!=Body-40+72&&Bytes.Num()!=Body-40+76)return;
        Bytes.InsertZeroed(4+Body-40,40);
        Bytes.AddZeroed(Body+80-Bytes.Num());
        FileCode=CourtFile::Version;
        FMemory::Memcpy(Bytes.GetData(),&FileCode,4);
    }
    if(FileCode!=CourtFile::Version||Bytes.Num()!=Body+80)return;
    FMemoryReader Read(Bytes);
    int32 Magic=0;
    CourtFile::IO(Read,Magic,SavePoint,Seen,SavedVoice,SavedVoiceTime,SavedPitch,SavedYaw,SaveCrouch,SaveTorch,SaveLight,Flicker,SoundCaptions,Sway,ExposureOffset);
    Read<<SavedBits<<StartLit<<LastResult<<LastPrivacy<<LastChoice<<StartTorch<<LastFish;
    if(Read.IsError()||Magic!=CourtFile::Version||Read.Tell()!=Read.TotalSize()){Seen=LastResult=LastPrivacy=LastChoice=SavedBits=0;LastFish=false;return;}
    LastResult=FMath::Clamp(LastResult,0,4);
    LastHalfYear=(SavedBits&(1<<20))!=0;
    const int32 SavedBeam=(uint32(SavedBits)>>18)&3;
    BeamIndex=SavedBeam?SavedBeam-1:1;
    FocusTilt=float(BeamIndex-1);
    SavedBits&=0x3FFFF;
    float Floats[sizeof(SavePoint)/sizeof(float)];
    FMemory::Memcpy(Floats,&SavePoint,sizeof(Floats));
    for(float Value:Floats)if(!FMath::IsFinite(Value)||FMath::Abs(Value)>1.1e6f)return;
    if(SavePoint.Facts<0||SavePoint.Facts>CourtFile::MaxBits||SavePoint.Seed<0||SavePoint.Seed>5)return;
    if(SavePoint.Phase<0||SavePoint.Phase>6||SavePoint.PipeStep<0||SavePoint.PipeStep>5)return;
    if(!FMath::IsFinite(SavedYaw)||!FMath::IsFinite(SavedPitch)||!FMath::IsFinite(SavedVoiceTime))return;
    if(!FMath::IsFinite(Sway)||!FMath::IsFinite(ExposureOffset)){Sway=1;ExposureOffset=0;return;}
    Sway=SC::Limit(Sway,0,1.4f);ExposureOffset=SC::Limit(ExposureOffset,-3,3);Seen&=15;
    HasSave=true;
}

void ACourtPawn::NewRun(bool Continue)
{
    ResetAudio();
    Law.Reset(FMath::RandRange(0,5));
    const bool Resume=Continue&&HasSave;
    if(Resume){Law.S=SavePoint;Law.Restore();}
    Now=Law.S.Time;
    Accum=0;StepsAt=Law.S.Distance+.4f;NextDrop=Now+3.2f;NextSaveAt=Now+7;
    Eye=Focused=false;
    LightBits=Resume?SavedBits:StartLit?0x3FFFF:0;
    Flash=Resume?SaveTorch:StartTorch;Bulb=Resume?SaveLight:StartLit;Crouch=Resume&&SaveCrouch;
    ResetStageView();
    Yaw=TargetYaw=Resume?SavedYaw:-9.61f;
    Pitch=TargetPitch=Resume?SavedPitch:-9.81f;
    Head=Crouch?89.9f:153.6f;WalkWeight=0;GazeX=GazeY=0;
    LagRotation=FRotator(Pitch,Yaw,0);LagPosition=Cm(Law.S.X,Law.S.Y,Head*.01);
    Voice=NAME_None;Beat=-1;SpotTone=-1;Spin=0;LastFacts=-1;
    DoorImpact=Law.S.Hatch>=.78f||Law.Has(SC::Witness);
    HoldShake=-10;FlashUntil=MessageUntil=NoiseUntil=SoundCooldown=0;
    Toast.Reset();Caption.Reset();Noise.Reset();Focused=false;ShowControls=true;
    Panel=EPanel::Walk;Sheet->SetVisibility(false);
    Menu(EPanel::Walk);StartAudio();
    if(Resume&&!SavedVoice.IsNone())Speak(SavedVoice,FMath::Max(0.f,SavedVoiceTime-.36f));
    else if(!Resume)Speak(TEXT("MotherA"));
    Camera(.05f);Aim();
    if(!Resume)WriteSave();
}

void ACourtPawn::Menu(EPanel What)
{
    Law.Release();Eye=Focused=false;Option=0;Rows.Reset();Panel=What;
    if(Panel!=EPanel::Walk)
    {
        Torch->SetVisibility(false);View->PostProcessSettings.WeightedBlendables.Array.Reset();
        Visible(TEXT("HandTorch"),false);Visible(TEXT("B_TrayHand"),false);
        if(Law.S.N.Tray)Visible(N(FString::Printf(TEXT("B_Meal%d"),int32(Law.S.N.Tray)-1)),false);
        if(HandlingLight)HandlingLight->SetIntensity(0);
    }
    if(Panel!=EPanel::Paper){Sheet->SetVisibility(false);HandTape->SetVisibility(false);}
    SuspendAudio(What!=EPanel::Walk&&What!=EPanel::Lock&&What!=EPanel::Resolving);
    switch(What)
    {
    case EPanel::Cover:
        LightBits=StartLit?0x3FFFF:0;
        if(HasSave)Rows.Add(1);
        Rows.Append({2,5,7,3});
        if(LastResult)Rows.Add(6);
        Rows.Add(4);break;
    case EPanel::Pause:Rows.Append({1,2,3,4,5,6,7});break;
    case EPanel::Ending:if(!Law.S.N.Coda)Rows.Add(3);Rows.Append({1,2});break;
    case EPanel::Visit:case EPanel::Log:
    {
        const int32 IDs[]={SC::Slip,SC::Receipt,SC::Transfer,SC::Witness,SC::Housing,SC::Statement,SC::Note,SC::Luggage,SC::Card305,SC::Card309,SC::Card310};
        for(int32 I=0;I<(What==EPanel::Log?11:6);++I)if(Law.Has(IDs[I]))Rows.Add(IDs[I]);
        if(What==EPanel::Log&&Law.Has(SC::Cassette))Rows.Add(SC::Cassette);
        if(What==EPanel::Log&&Law.S.N.Mail)Rows.Add(23);
        if(What==EPanel::Log&&Law.S.N.Stubs)Rows.Add(24);
        if(What==EPanel::Log&&Law.S.N.FishSeen&&!Law.S.N.Coda)Rows.Add(25);
        break;
    }
    case EPanel::Filing:Rows.Append({1,2,3,4});break;
    case EPanel::Confirm:Rows.Append({1,2});break;
    default:break;
    }
}

void ACourtPawn::ConfirmSelection()
{
    if(!Rows.IsValidIndex(Option))return;
    const int32 Id=Rows[Option];
    switch(Panel)
    {
    case EPanel::Cover:
        if(Id==1||Id==2)NewRun(Id==1);
        else if(Id==3)Flicker=!Flicker;
        else if(Id==5){StartLit=!StartLit;LightBits=StartLit?0x3FFFF:0;WriteSave(true);}
        else if(Id==7){StartTorch=!StartTorch;WriteSave(true);}
        else if(Id==6)BeginTickets(true);
        else UKismetSystemLibrary::QuitGame(this,Cast<APlayerController>(GetController()),EQuitPreference::Quit,false);
        break;
    case EPanel::Pause:
        if(Id==1)Menu(EPanel::Walk);
        if(Id==2)Flicker=!Flicker;
        if(Id==3)Sway=Sway>.5f?0:1;
        if(Id==4)SoundCaptions=!SoundCaptions;
        if(Id==5)ExposureOffset=ExposureOffset>.85f?-.5f:ExposureOffset+.5f;
        if(Id==6||Id==7)
        {
            if(!Law.S.Posted)WriteSave();else WriteSave(true);
            ResetAudio();Law.Reset(0);Law.S.AngleA=54.6f;Clock=0;
            View->SetWorldLocation(Cm(.484,-.831,1.30));
            View->SetWorldRotation((Cm(-.96,1.173,.91)-View->GetComponentLocation()).Rotation());
            View->SetFieldOfView(97.5f);Menu(EPanel::Cover);
            if(Id==7)UKismetSystemLibrary::QuitGame(this,Cast<APlayerController>(GetController()),EQuitPreference::Quit,false);
        }
        break;
    case EPanel::Visit:Respond(Id);break;
    case EPanel::Log:ShowPaper(Id,true);break;
    case EPanel::Filing:if(Law.Eligible(Id)){Which=Id;Menu(EPanel::Confirm);}break;
    case EPanel::Confirm:if(Id==1)Filing(Which);else Menu(EPanel::Filing);break;
    case EPanel::Ending:
        if(Id==1)NewRun(true);
        else if(Id==3)BeginTickets(false);
        else
        {
            ResetAudio();Law.Reset(0);Law.S.AngleA=54.6f;Clock=0;
            View->SetWorldLocation(Cm(.484,-.831,1.30));
            View->SetWorldRotation((Cm(-.96,1.173,.91)-View->GetComponentLocation()).Rotation());
            View->SetFieldOfView(97.5f);Menu(EPanel::Cover);
        }
        break;
    default:break;
    }
}

void ACourtPawn::Filing(int32 Id)
{
    WriteSave();
    if(!Law.Submit(Id))return;
    Menu(EPanel::Walk);
    if(Speech)Speech->Stop();
    Speech=nullptr;Voice=NAME_None;Caption.Reset();
    Play(TEXT("Cloth"),Cm(6.68,1.219,1.45),.27f,.78f);
    Play(TEXT("Close"),Cm(6.68,1.219,1.45),.39f,.83f,.344f);
    if(Id==4)
    {
        Message(TEXT("三道门闩都响了。这一次，亲自往下走。"),5);
        for(int32 I=0;I<3;I++)Play(TEXT("Latch"),Cm(CourtLocal::X[I],CourtLocal::Y[I],.98),.38f,.79f+I*.112f,.61f+.49f*I);
        return;
    }
    Resolve(Id);
}

void ACourtPawn::Resolve(int32 Id)
{
    LastFish=Law.S.N.FishStage==11;LastHalfYear=Law.S.HalfYear==1;
    LastResult=Id;LastPrivacy=int32(Law.S.N.Privacy);LastChoice=int32(Law.S.N.Choice);
    Which=Id;CutTime=Clock;Seen|=(1<<(Id-1));WriteSave(true);
    Menu(EPanel::Resolving);Filed(Id);
    for(auto& It:Loops)if(It.Value)It.Value->FadeOut(1.18f,0);
    Loops.Reset();
    const FVector Pos=View->GetComponentLocation();
    if(Id==4)
    {
        for(float D:{.53f,.756f,1.731f})Play(TEXT("Knock"),Cm(7.197,-1.963,1.11),.328f,.95f,D);
        Play(TEXT("Answer"),Cm(7.28,-1.8,.53),.52f,1.f,2.13f);
        return;
    }
    for(int32 I=0;I<(Id==1?6:7);I++)Play(TEXT("Tick"),Pos,.18f,.93f-.018f*I,1.13f+.32f*I);
    if(Id==1)Play(TEXT("Knock"),Pos,.37f,.661f,3.718f);
    if(Id==2){Play(TEXT("Drop"),Pos,.24f,.66f,3.749f);Play(TEXT("Foot5"),Pos,.33f,1.01f,4.21f);}
    if(Id==3)Play(TEXT("Answer"),Pos,.51f,1,3.31f);
}
void ACourtPawn::Mark(int32 Fact)
{
    if(!Law.Has(Fact))Law.Mark(Fact);
}
void ACourtPawn::Message(const FString& S,float Seconds){Toast=S;MessageUntil=Now+Seconds;}
void ACourtPawn::Cue(const FString& S,float Seconds){Noise=S;NoiseUntil=Now+Seconds;}

void ACourtPawn::BeatPattern()
{
    if(Law.S.Valve<1){Message(TEXT("水声太响。先拧紧总阀。"));return;}
    if(Law.S.WaterDone){Message(TEXT("东梯值班柜的锁已经松开。"));return;}
    Law.S.PipeStep=0;Beat=0;NextBeat=Now+.734f;
    Message(TEXT("听完五下，照顺序敲回去。"));
}
void ACourtPawn::HitPipe(int32 I)
{
    if(Law.S.Valve<1){Message(TEXT("先拧紧红色总阀。"));return;}
    if(Beat>=0){Cue(TEXT("先听完"),.75f);return;}
    Play(N(FString::Printf(TEXT("Pipe%d"),I)),CourtLocal::Tube(I),.47f,.974f);
    if(Law.S.WaterDone)return;
    if(Law.Strike(I)>0)Cue(FString::Printf(TEXT("敲管　%d / 5"),int32(Law.S.PipeStep)),1.5f);
}

void ACourtPawn::Move(float Delta,APlayerController* PC)
{
    const auto& S=Law.S;
    const bool Low=Crouch||PC->IsInputKeyDown(EKeys::LeftShift)||PC->IsInputKeyDown(EKeys::RightShift);
    const float Speed=Eye?0:S.Grip?.26f:Focused?.59f:Low?.738f:1.621f;
    const float Fwd=float(PC->IsInputKeyDown(EKeys::W))-float(PC->IsInputKeyDown(EKeys::S));
    const float Side=float(PC->IsInputKeyDown(EKeys::D))-float(PC->IsInputKeyDown(EKeys::A));
    const float Scale=Speed/FMath::Max(1.f,FMath::Sqrt(Fwd*Fwd+Side*Side));
    const float Angle=FMath::DegreesToRadians(Yaw);
    const float X=(FMath::Sin(Angle)*Fwd+FMath::Cos(Angle)*Side)*Scale;
    const float Y=(FMath::Cos(Angle)*Fwd-FMath::Sin(Angle)*Side)*Scale;
    Accum=FMath::Min(Accum+Delta,.158f);
    while(Accum>=SC::FHouse::Step)
    {
        Law.Tick(X,Y);Accum-=SC::FHouse::Step;
    }
    Now=S.Time;
    const uint32 Changes=Law.TakeEvents();
    if(Changes)Signals(Changes);
    if(Panel!=EPanel::Walk)return;
    if(S.Grip==SC::Home||S.Grip==SC::Across||S.Grip==SC::Third)
    {
        const auto H=Law.Handle(S.Grip==SC::Third?3:int32(S.Grip));
        if(!CourtLocal::Near(S,H.X,H.Y,1.879f)){Law.Release();Message(TEXT("够不着了，再靠近点。"));}
    }
    Stuck=(FMath::Abs(Fwd)+FMath::Abs(Side)>.3f&&S.VX*S.VX+S.VY*S.VY<.0324f&&Law.BlockingDoor()&&!Eye)?Stuck+Delta:0;
    if(Stuck>.53f&&Now>DoorReminder)
    {
        DoorReminder=Now+5.36f;
        Message(Law.BlockingDoor()==2&&!S.CanEnter?TEXT("门从里面闩着。先敲暗号。"):TEXT("门板挡住了。退半步，握住把手向右拖。"),3.12f);
    }
    HandleShift();
    if(Panel!=EPanel::Walk)return;
    if(Now>NextSaveAt&&!S.Posted)WriteSave();
    if(Beat>=0&&Now>=NextBeat)
    {
        if(Beat<SC::FHouse::Count)
        {
            SpotTone=Law.Tone(Beat);BeatHighlight=Now+.69f;
            Play(N(FString::Printf(TEXT("Pipe%d"),SpotTone)),CourtLocal::Tube(SpotTone),.54f);
            const TCHAR* Names[]={TEXT("左管　低"),TEXT("中管　中"),TEXT("右管　高")};
            Cue(FString::Printf(TEXT("%s　　%d / 5"),Names[SpotTone],Beat+1),.763f);
            NextBeat=Now+(Beat==4?.613f:.844f);++Beat;
        }
        else {Beat=-1;Message(TEXT("轮到我了。1 左　2 中　3 右　空格重听。"));}
    }
    UpdateSound(Delta);
    if(LastFacts!=int32(S.Facts)){LastFacts=int32(S.Facts);EvidenceChanged(LastFacts);}
}

void ACourtPawn::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if(Panel==EPanel::Failure)return;
    APlayerController* PC=Cast<APlayerController>(GetController());
    if(!PC)return;
    const float Delta=SC::Limit(DeltaSeconds,.0001f,.115f);
    Clock+=Delta;
    Input(PC,Delta);
    if(Panel==EPanel::Paper){RenderPaper(Delta);return;}
    if(Panel==EPanel::Walk)
    {
        Move(Delta,PC);
        if(Panel==EPanel::Walk){Camera(Delta);Aim();}
    }
    if(Panel==EPanel::Lock){Camera(Delta);UpdateSound(Delta);}
    if(Panel==EPanel::Resolving)
    {
        const float T=Clock-CutTime;
        const FVector EndPos=Which==4?Cm(7.284,-1.647,.392):Cm(6.571,.523,1.46);
        const FVector Target=Which==4?Cm(7.287,-2.789,.056):Cm(6.68,1.238,1.392);
        FVector P=FMath::VInterpTo(View->GetComponentLocation(),EndPos,Delta,5.2f);
        View->SetWorldLocationAndRotation(P,(Target-P).Rotation());
        View->SetFieldOfView(FMath::FInterpTo(View->FieldOfView,Which==4?61.3f:74.6f,Delta,5.5f));
        UpdateSound(Delta);
        if(T>(Which==4?6.4f:Which==3?7.52f:5.33f))Menu(EPanel::Ending);
    }
    if(Panel==EPanel::Walk||Panel==EPanel::Cover||Panel==EPanel::Lock||Panel==EPanel::Resolving)Animate(Delta);
}

FString ACourtPawn::Goal() const
{
    const auto& S=Law.S;
    if(S.Posted)return TEXT("从红箱旁走向窗下，沿东梯走下十二级台阶。");
    if(S.N.FloorNo<3||S.N.IsFinal())return FString(UTF8_TO_TCHAR(SC::NightGoal(S.N,false)));
    for(int I=0;I<3;++I)
        if(Law.Has(SC::SentA+I)&&!Law.Has(SC::Card305+I))
            return FString::Printf(TEXT("低头，抽出 %d 门底下的回条，松手再收好。"),CourtLocal::Room[I]);
    if(!Law.Has(SC::Slip))return S.Curtain>.48f?TEXT("低头，看看叠好的被褥上压着的单子。"):TEXT("在三〇七转身找到蓝布帘，按住左键向左拉开。");
    if(!S.CanEnter&&!Law.Has(SC::Signal))return TEXT("按 Tab 查看借住单，用空格翻到背面。");
    if(!S.CanEnter)
    {
        if(S.HoldOpen)return TEXT("等三〇八门后的人退开。");
        if(S.Shut)return TEXT("等四秒半，听见机针声再慢慢拉门。");
        if(S.Y<0&&S.AngleA<22)return TEXT("走近把手，下拉开三〇七。按住 Shift 可轻手拉。");
        if(S.Y<0&&S.Phase>=SC::Coasting)return TEXT("留意门下暖光。合上门等，或出去敲暗号。");
        return TEXT("三〇八门前快敲两下，等一秒，再敲一下。");
    }
    if(!Law.Has(SC::Cassette))
    {
        if(S.AngleB<22&&S.Y<1.5)return TEXT("推开三〇八，找窗下的缝纫机。");
        if(S.WheelTurn<1)return TEXT("顺着红线找到机头右边的飞轮，向下倒转两圈。");
        if(S.Drawer<.675)return TEXT("拉开飞轮下的小抽屉。");
        return TEXT("拿走抽屉里的西组磁带。");
    }
    if(!Law.Has(SC::Heard))return Voice==TEXT("MotherB")?TEXT("听完母亲的口供。"):TEXT("回三〇七，把磁带放进日历下的收录机。");
    if(!Law.Has(SC::Receipt))return TEXT("从三〇七出来向右走。东梯值班桌上有点名回执。");
    if(!Law.Has(SC::Witness))
    {
        if(S.WaterDone)return TEXT("东梯值班柜开锁了，掀开盖取交接联。");
        if(S.Valve<1)return TEXT("去西边水房关掉红阀门，找炉房旁证。");
        return TEXT("敲回五下管声，数字键 1、2、3 分别敲左中右管。");
    }
    if(!Law.Has(SC::Transfer))return TEXT("三〇八窗下，缝纫机右手矮柜上有许家调动存根。");
    if(!Law.Has(SC::Housing))return TEXT("看看三〇六和东梯之间，暖气片上方的候补表。");
    if(!Law.Has(SC::Statement))return !S.CaseOpen?TEXT("三〇六旅行箱的锁。头一位是人数，后两位是排号。"):TEXT("向上掀旅行箱盖，拿起赵师傅的证词。");
    if(!Law.Has(SC::Letter))return TEXT("证词背面还有一封小禾的信。");
    if(!S.N.Bead)return FString(UTF8_TO_TCHAR(SC::NightGoal(S.N,false)));
    for(int I=0;I<3;++I)if(!Law.Has(SC::Card305+I))
        return FString::Printf(TEXT("可先投递。还有人醒着，去 %d 敲门问证。"),CourtLocal::Room[I]);
    return TEXT("三户都签了。到东梯的红箱决定交什么。");
}
