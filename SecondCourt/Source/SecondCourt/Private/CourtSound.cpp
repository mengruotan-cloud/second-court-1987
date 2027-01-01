#include "CourtPawn.h"
#include "CourtPrivate.h"
#include "Sound/SoundAttenuation.h"

using CourtLocal::Cm;
using CourtLocal::N;

namespace CourtAcoustics
{
    int Zone(float X,float Y)
    {
        if(Y<-.08f&&X<5)return 1;
        if(Y>1.54f)return X<-3?4:X>1.91f?3:2;
        return 0;
    }
    float Transmission(const SC::FHouseState& S,FVector Point)
    {
        if(S.N.FloorNo!=3)
        {
            const int32 Here=CourtLocal::RoomAt(S);
            const int32 There=SC::FNights::Room(float(Point.Y)*.01f,float(Point.X)*.01f);
            return Here==There?1.f:(!Here||!There)?.582f:.243f;
        }
        const int A=Zone(S.X,S.Y),B=Zone(float(Point.Y)*.01f,float(Point.X)*.01f);
        if(A==B)return 1;
        float F=1;
        if(A==1||B==1)F*=.322f+.678f*FMath::Pow(SC::Limit(S.AngleA/50),.55f);
        if(A==2||B==2)F*=.422f+.578f*FMath::Pow(SC::Limit(S.AngleB/52),.68f);
        if(A==3||B==3)F*=.247f+.753f*FMath::Pow(SC::Limit(S.AngleC/51),.634f);
        if(A==4||B==4)F*=.624f;
        return F;
    }
}

UAudioComponent* ACourtPawn::Emit(FName Name,FVector Pos,float Level,float PitchScale,float Offset,bool Persist)
{
    USoundBase* Sound=Clips.FindRef(Name);
    if(!Sound)return nullptr;
    const bool bTalk=Name==TEXT("MotherA")||Name==TEXT("MotherB")||Name==TEXT("MotherC")||Name==TEXT("Answer")||CourtLocal::Recording(Name)!=INDEX_NONE;
    auto* A=NewObject<UAudioComponent>(this);
    A->SetAutoActivate(false);
    A->bAutoDestroy=!Persist;
    A->bStopWhenOwnerDestroyed=true;
    A->SetupAttachment(GetRootComponent());
    A->SetAbsolute(true,true,true);
    A->SetWorldLocation(Pos);
    A->SetSound(Sound);
    FSoundAttenuationSettings Att;
    Att.bAttenuate=true;Att.bSpatialize=true;
    Att.AttenuationShape=EAttenuationShape::Sphere;
    Att.AttenuationShapeExtents=FVector(bTalk?202.f:116.f,0,0);
    Att.DistanceAlgorithm=EAttenuationDistanceModel::Linear;
    Att.FalloffDistance=bTalk?2480.f:1510.f;
    A->AdjustAttenuation(Att);
    const float Loss=bTalk?1.f:CourtAcoustics::Transmission(Law.S,Pos);
    A->SetLowPassFilterEnabled(true);
    A->SetLowPassFilterFrequency(Name==TEXT("Relay")?(Pos.X<480?1962.f:5481.f):bTalk?5360.f:18200.f*(.039f+.961f*Loss*Loss));
    A->SetVolumeMultiplier(Level*(.31f+.69f*Loss));
    A->SetPitchMultiplier(PitchScale);
    A->RegisterComponent();
    A->Play(FMath::Max(0.f,Offset));
    Playing.Add(A);
    return A;
}

void ACourtPawn::Play(FName Name,FVector Pos,float Level,float PitchScale,float Delay)
{
    if(Delay>0)Schedule.Add(FTimed{Clock+Delay,Level,PitchScale,Name,Pos});
    else Emit(Name,Pos,Level,PitchScale);
}

void ACourtPawn::SuspendAudio(bool Pause)
{
    if(AudioPaused==Pause)return;
    if(Pause)LastName=Clock;
    else for(auto& Stamp:Schedule)Stamp.At+=Clock-LastName;
    AudioPaused=Pause;
    for(UAudioComponent* A:Playing)if(IsValid(A))A->SetPaused(Pause);
}
void ACourtPawn::ResetAudio()
{
    for(UAudioComponent* A:Playing)
    {
        if(!IsValid(A))continue;
        A->Stop();
        if(IsValid(A)&&!A->bAutoDestroy)A->DestroyComponent();
    }
    AudioPaused=false;Loops.Reset();Playing.Reset();Schedule.Reset();Speech=nullptr;
    Voice=NAME_None;VoiceTime=VoiceEnd=0;Caption.Reset();
}
void ACourtPawn::StartAudio()
{
    auto Bed=[this](FName Id,FName Clip,FVector Pos,float Level,float Speed=1.f){
        if(UAudioComponent* A=Emit(Clip,Pos,Level,Speed,0,true))Loops.Add(Id,A);
    };
    const auto& Q=Law.S.N;
    if(Q.FloorNo==2)
    {
        Bed(TEXT("Hall"),TEXT("Ballast"),Cm(.216,.707,2.481),.012f,.999f);
        Bed(TEXT("East"),TEXT("Ballast"),Cm(4.81,.719,2.46),.009f,1.003f);
        Bed(TEXT("Air"),TEXT("Air"),View->GetComponentLocation(),.057f,.864f);
        Bed(TEXT("Sew"),TEXT("Needle"),Cm(4.19,3.64,1.22),Q.Watch?0.f:.21f,.89f);
        Bed(TEXT("Water"),TEXT("Steam"),Cm(-5.901,2.228,1.02),.061f,.864f);
        Bed(TEXT("Class"),TEXT("Wall"),Cm(3.236,-2.786,1.48),.031f);
        if(Q.Coda)Bed(TEXT("Yard"),TEXT("Yard"),Cm(-.27,5.27,1.68),.072f,.972f);
        return;
    }
    if(Q.FloorNo==1)
    {
        Bed(TEXT("West"),TEXT("Ballast"),Cm(-4.18,.725,2.47),.012f);
        Bed(TEXT("East"),TEXT("Ballast"),Cm(4.81,.719,2.46),.009f,.985f);
        Bed(TEXT("Air"),TEXT("Air"),View->GetComponentLocation(),.058f,.932f);
        Bed(TEXT("Line"),TEXT("Wall"),Cm(.22,-3.689,1.34),.104f,.88f);
        Bed(TEXT("Water"),TEXT("Steam"),Cm(-5.61,3.765,.91),.215f,.814f);
        Bed(TEXT("Reel"),TEXT("Wall"),Cm(3.511,3.257,1.02),.06f,1.283f);
        return;
    }
    Bed(TEXT("Sew"),TEXT("Needle"),Cm(-.48,3.302,.85),.53f);
    Bed(TEXT("Hall"),TEXT("Ballast"),Cm(.216,.707,2.481),.044f);
    Bed(TEXT("West"),TEXT("Ballast"),Cm(-4.18,.725,2.47),.034f,1.003f);
    Bed(TEXT("East"),TEXT("Ballast"),Cm(4.81,.719,2.46),.034f,.996f);
    Bed(TEXT("Television"),TEXT("Wall"),Cm(3.91,4.3,1.02),.106f,.927f);
    Bed(TEXT("Water"),TEXT("Steam"),Cm(-4.68,3.79,1.03),.327f);
    Bed(TEXT("Air"),TEXT("Air"),View->GetComponentLocation(),.066f,.937f);
}

void ACourtPawn::Speak(FName Name,float Offset)
{
    if(IsValid(Speech))Speech->Stop();
    const FVector Stations[]={Cm(0,-3.481,1.121),Cm(-.167,4.68,.907),Cm(-.793,-3.38,1.22),
                              Cm(3.54,-2.749,1.341),Cm(6.8,1.12,1.24),Cm(6.8,1.12,1.24),Cm(.811,-3.49,1.11)};
    const int32 Extra=CourtLocal::Recording(Name);
    const FVector Deck=Extra>=0?Stations[Extra]:Cm(1.19,-.675,.944);
    const USoundBase* Sound=Clips.FindRef(Name);
    if(!Sound)return;
    VoiceEnd=Sound->GetDuration();
    VoiceTime=FMath::Clamp(Offset,0.f,FMath::Max(0.f,VoiceEnd-.02f));
    Play(TEXT("Tick"),Deck,.31f,1.03f);
    Speech=Emit(Name,Deck,Extra>=0?.47f:.56f,1,VoiceTime);
    Voice=Name;Caption.Reset();
}

void ACourtPawn::UpdateSound(float Delta)
{
    if(AudioPaused)return;
    const auto& S=Law.S;
    Playing.RemoveAll([](const TObjectPtr<UAudioComponent>& Sound){return !IsValid(Sound.Get());});
    for(int32 J=Schedule.Num()-1;J>=0;--J)
    {
        const FTimed Stamp=Schedule[J];
        if(Clock>=Stamp.At){Schedule.RemoveAtSwap(J);Emit(Stamp.Name,Stamp.Pos,Stamp.Volume,Stamp.Pitch,Stamp.Offset);}
    }
    if(Panel==EPanel::Resolving)return;
    auto Level=[&](FName Key,float Amp,float Cut=15100.f)
    {
        auto* A=Loops.FindRef(Key).Get();
        if(!IsValid(A))return;
        if(Key==TEXT("Air"))A->SetWorldLocation(View->GetComponentLocation());
        const float F=CourtAcoustics::Transmission(S,A->GetComponentLocation());
        A->SetVolumeMultiplier(Amp*(.31f+.69f*F)*(Voice.IsNone()?1.f:.47f));
        A->SetLowPassFilterFrequency(Cut*(.036f+.964f*F*F));
    };
    const auto& Q=S.N;
    const float Hum=(.21f+.79f*Grid[0])*(.95f+.05f*FMath::Cos(S.Time*6.7f));
    const float Quiet=Q.Coda?.143f:1.f;
    Level(TEXT("Hall"),(Q.FloorNo==2?.04f:.044f)*Hum);
    Level(TEXT("West"),(Q.FloorNo==1?.056f:.035f)*Hum);
    Level(TEXT("East"),(Q.FloorNo==1?.028f:.035f)*Hum);
    Level(TEXT("Air"),(Q.FloorNo==3?.067f:.058f)*(Crouch?.46f:1.f));
    if(Q.FloorNo==3)
    {
        const bool Moving=(S.Phase==SC::Sewing||S.Phase==SC::Unlatched)&&S.WheelTurn<.02f;
        Level(TEXT("Sew"),Moving?(S.AngleB>39?.407f:.565f):0);
        Level(TEXT("Television"),S.TVOff?0:.105f);
        Level(TEXT("Water"),.327f*FMath::Pow(1-S.Valve,1.41f));
    }
    else if(Q.FloorNo==2)
    {
        Level(TEXT("Sew"),Q.Watch?0.f:.263f*Quiet);
        Level(TEXT("Water"),.061f*Quiet);Level(TEXT("Class"),.031f*Quiet);
        if(Q.Coda)
        {
            const float Pickup=FMath::Exp(-FMath::Square((Q.MicPan-.689f)/.152f));
            const float Open=Q.Shutters*(.35f+.65f*Pickup);
            Level(TEXT("Yard"),(.055f+.151f*Open)*(Q.Relay?.157f:1.f),681.f+3692.f*Open);
        }
    }
    else
    {
        Level(TEXT("Line"),.104f*Quiet);Level(TEXT("Water"),.215f*Quiet);Level(TEXT("Reel"),.06f*Quiet);
    }
    if(S.Distance>StepsAt)
    {
        auto* PC=Cast<APlayerController>(GetController());
        const bool Soft=Crouch||(PC&&(PC->IsInputKeyDown(EKeys::LeftShift)||PC->IsInputKeyDown(EKeys::RightShift)));
        Play(N(FString::Printf(TEXT("Foot%d"),1+Foot%6)),Cm(S.X+(Foot%2?.09:-.09),S.Y,.06),Soft?.118f:.274f,Soft?.85f:FMath::FRandRange(.92f,1.06f));
        StepsAt=S.Distance+(Soft?.398f:.557f);++Foot;
    }
    if(Now>NextDrop)
    {
        Play(TEXT("Drop"),FMath::FRand()<.55f?Cm(-1.857,1.389,.19):Cm(-4.49,3.686,.737),.215f,FMath::FRandRange(.786f,1.13f));
        NextDrop=Now+FMath::FRandRange(7.f,13.f);
    }
    if(!Voice.IsNone())
    {
        VoiceTime+=Delta;
        Caption.Reset();
        auto Say=[this](float From,float To,const TCHAR* Text){if(VoiceTime>=From&&VoiceTime<To)Caption=Text;};
        if(Voice==TEXT("MotherA"))
        {
            Say(.20f,3.61f,TEXT("小青，妈今晚出不了院了。"));Say(4.f,8.88f,TEXT("蓝布帘子后头，有张单子，你替我找出来。"));
            Say(9.28f,13.68f,TEXT("听见对门停了针，先把门带上。"));Say(14.f,17.92f,TEXT("等她接着踩，你再出去。"));
        }
        if(Voice==TEXT("MotherB"))
        {
            Say(.32f,5.26f,TEXT("六年前那天，烟直往走廊里灌。"));
            Say(5.57f,10.94f,TEXT("我点了六个名儿。楼下，也站着六个人。"));
            Say(11.55f,18.43f,TEXT("老赵都下楼了，又折回去，把小禾从帘子后头抱了出来。"));
            Say(18.88f,24.88f,TEXT("我怕你许姨丢了房子，没敢往表上添她闺女的名儿。"));
            Say(25.7f,31.9f,TEXT("小青，名单上没有她，我们就把她忘在楼上了。"));
        }
        if(Voice==TEXT("MotherC"))
        {
            Say(.16f,5.62f,TEXT("可每年一到这天，水房那几根管子，还是响。"));
            Say(6.36f,9.26f,TEXT("听见了，就敲回去。"));Say(9.41f,12.28f,TEXT("别再让她等了。"));
        }
        if(Voice==TEXT("Lent"))
        {
            Say(0.220f,3.710f,TEXT("小青，去二楼灶间看看。"));
            Say(4.220f,10.830f,TEXT("以前一下夜班，我先摸那三个饭盒。哪个凉了，哪个就没来。"));
            Say(11.710f,15.460f,TEXT("那阵儿咱们倒班，谁有空，谁带孩子。"));
            Say(16.180f,20.980f,TEXT("厂里托儿所，天一黑就关门了。"));
        }
        if(Voice==TEXT("Seats"))
        {
            Say(0.310f,5.080f,TEXT("红扣子那个，一睡着就磨牙。"));
            Say(5.350f,10.770f,TEXT("怕吵着人，她自个儿把行军床拖到窗户底下。"));
            Say(11.540f,15.420f,TEXT("我给她挪回去，第二天又在那儿了。"));
            Say(16.270f,19.890f,TEXT("后来，我就没再挪。"));
        }
        if(Voice==TEXT("Wire"))
        {
            Say(0.220f,4.790f,TEXT("楼下值班室那个小总机，你还会接吧？"));
            Say(5.140f,11.670f,TEXT("有一阵儿，谁家没人，就把白天录好的动静，顺着线送上去。"));
            Say(12.290f,16.680f,TEXT("查铺的在门口一听，屋里有人呢。"));
            Say(18.180f,22.660f,TEXT("连我，都有两回叫它给蒙了。"));
        }
        if(Voice==TEXT("Repeat"))
        {
            Say(0.920f,4.110f,TEXT("先别忙着把线拔了。你听。"));
            Say(4.870f,10.150f,TEXT("搪瓷缸子掉在地上，磕了两下。"));
            Say(11.090f,14.830f,TEXT("隔一会儿，又是那么两下。"));
            Say(15.280f,20.210f,TEXT("那天，我听了三遍才觉得不对。"));
        }
        if(Voice==TEXT("Return"))
        {
            Say(0.310f,4.550f,TEXT("小禾今年来过一趟。她自己来的。"));
            Say(4.860f,11.900f,TEXT("我给她底下垫了个小板凳，她嫌矮，给我踢桌子底下去了。"));
            Say(12.350f,17.550f,TEXT("她说，唐姨，我今年都十三了。"));
            Say(18.510f,23.400f,TEXT("你们怎么还替我拿主意啊？"));
        }
        if(Voice==TEXT("Blind"))
        {
            Say(0.410f,4.370f,TEXT("我说，我挨家挨户给你作证去。"));
            Say(5.020f,11.940f,TEXT("她说，那您先问问，另外那俩愿不愿意。"));
            Say(12.980f,16.700f,TEXT("我连他们的小名儿都快忘了。"));
            Say(17.440f,20.080f,TEXT("她还记着。"));
        }
        if(Voice==TEXT("Final"))
        {
            Say(0.310f,5.380f,TEXT("小青，别照着门牌挨个儿数。"));
            Say(6.070f,11.440f,TEXT("床在谁家，就到谁家床跟前去，看一眼。"));
            Say(12.430f,15.470f,TEXT("有个孩子，睡得可沉了。"));
            Say(16.750f,22.950f,TEXT("叫一遍不答应，你就掀开帘子，再叫一遍。"));
        }
        if(VoiceTime>=VoiceEnd)
        {
            const FName Played=Voice;
            Speech=nullptr;Voice=NAME_None;Caption.Reset();
            const int32 TrackNo=CourtLocal::Recording(Played);
            if(TrackNo>=0)
            {
                Play(TEXT("Tick"),View->GetComponentLocation(),.155f,.94f);
                Law.S.N.Heard(TrackNo);
                VoiceDelay=Now+.338f;
                WriteSave();
            }
            else Play(TEXT("Tick"),Cm(1.19,-.675,.944),.24f,.94f);
            if(Played==TEXT("MotherB")){Mark(SC::Heard);Speak(TEXT("MotherC"));WriteSave();}
            if(Played==TEXT("MotherC"))Play(TEXT("Pipe0"),CourtLocal::Tube(0),.51f,.67f,.38f);
        }
    }
}

void ACourtPawn::Signals(uint32 E)
{
    CourtSignal(int32(E));
    if(E&SC::NewFloor)NewFloor();
    if(E&SC::Creak){Play(TEXT("Squeal"),Cm(-.428,-.158,1.022),.147f,.87f);Cue(TEXT("左边的合页响了"));}
    if(E&SC::Stop){Play(TEXT("Wheel"),Cm(-.48,3.302,.85),.328f);Cue(TEXT("三〇八的针停了，飞轮还在转"));}
    if(E&SC::Rise){Play(TEXT("Chair"),Cm(-.613,3.23,.633),.584f);Cue(TEXT("对面有人起身"));}
    for(int32 I=0;I<4;++I)
    {
        if(E&(uint32(SC::ShoeA)<<I))
        {
            Play(N(FString::Printf(TEXT("Foot%d"),I+1)),Cm(I%2?-.188:-.426,2.88-I*.327,.056),.693f);
            Cue(I<2?TEXT("布鞋正往门边来"):TEXT("脚步停在门后"),1.6f);
        }
    }
    if(E&SC::Resume){Cue(TEXT("机针又响了"));Message(TEXT("现在放轻脚步，慢慢拉门。"));}
    if(E&SC::ClunkHome)Play(TEXT("Close"),CourtLocal::Knob(1),.32f,.93f);
    if(E&SC::ClunkOther)Play(TEXT("Close"),CourtLocal::Knob(2),.32f,.95f);
    if(E&SC::ClunkC)Play(TEXT("Close"),CourtLocal::Knob(3),.393f,.937f);
    if(E&SC::CreakOther)Play(TEXT("Hinge"),Cm(-.75,1.69,.977),.18f,.796f);
    if(E&SC::CreakC)Play(TEXT("Hinge"),Cm(2.516,1.661,.987),.25f,.85f);
    if(E&SC::AtDoor){if(auto* A=Emit(TEXT("Air"),Cm(-.3,1.81,1.52),.19f,.853f))A->FadeOut(1.48f,0.f);FlashUntil=Now+.485f;Cue(TEXT("隔着门，一声很轻的呼吸"));}
    if(E&SC::Retreat)Play(TEXT("Cloth"),Cm(-.166,1.84,.223),.19f,.79f);
    if(E&SC::Retreat2)Play(TEXT("Foot6"),Cm(-.421,2.22,.06),.29f,.854f);
    if(E&SC::LatchFree)
    {
        Play(TEXT("Tick"),CourtLocal::Knob(2),.242f,.81f);
        Message(Law.S.Quiet?TEXT("门闩还虚搭着。"):TEXT("门闩松了。抓住三〇八的门，往里推。"));
        WriteSave();
    }
    if(E&SC::Loop)
    {
        Yaw=TargetYaw=-8.1f;Pitch=TargetPitch=-9.8f;Head=153.6f;
        Play(TEXT("Close"),CourtLocal::Knob(1),.313f,.67f);
        Play(TEXT("Pipe0"),Cm(-.216,-2.151,.419),.212f,.52f,.32f);
        for(float T:{.884f,1.197f,2.205f})Play(TEXT("Knock"),Cm(-.76,-3.52,.62),.233f,.76f,T);
        Message(TEXT("走了十二级台阶。怎么又回到了三〇七？"),5);
        WriteSave();
    }
    if(E&SC::HaltWater){Play(TEXT("Tick"),CourtLocal::Tube(1),.296f,.796f);BeatPattern();NextBeat=Now+1.079f;WriteSave();}
    if(E&SC::JamRelease)
    {
        Play(TEXT("Latch"),Cm(-.319,4.261,.946),.274f,.768f);
        Play(TEXT("Cloth"),Cm(-.319,4.261,.946),.16f,1.01f,.297f);
        Message(TEXT("红线松了。飞轮底下有只小抽屉。"));WriteSave();
    }
    if(E&SC::DrawerFree){Play(TEXT("Close"),Cm(-.242,3.928,.638),.161f,1.29f);Message(TEXT("一盘磁带压在针线下面。"));}
    if((E&SC::CaseFree)&&!DoorImpact)
    {
        DoorImpact=true;HoldShake=Now;
        const FVector Box=Cm(7.612,1.353,1.347);
        Play(TEXT("Tick"),Box,.315f,1.038f);
        Play(TEXT("Close"),Box,.369f,.662f,.052f);
        Play(TEXT("Pipe0"),Box,.227f,.633f,.083f);
        Cue(TEXT("铁盖弹到头，弹簧撞响铁皮"));
    }
    if(E&SC::GoodPipe)
    {
        FlashUntil=Now+1.64f;
        for(int32 I=0;I<7;I++)Play(N(FString::Printf(TEXT("Pipe%d"),(I+1)%3)),Cm(-4.694+I*1.97,I==6?1.296:1.409,I==6?1.38:2.085),.47f,1.f-I*.033f,.46f+I*.425f);
        Play(TEXT("Latch"),Cm(7.612,1.353,1.347),.57f,.75f,3.34f);
        Message(TEXT("最后一声传到了东梯的值班柜。"));WriteSave();
    }
    if(E&SC::FailPipe)
    {
        Play(TEXT("Knock"),CourtLocal::Tube(1),.282f,.59f,.226f);
        BeatPattern();NextBeat=Now+1.67f;Message(TEXT("对面没接上。再听一遍。"),2.46f);
    }
    if(E&SC::OpenLock)WriteSave();
    if(E&SC::LidStop)Play(TEXT("Close"),Cm(2.937,4.179,.917),.212f,1.17f);
    if(E&SC::TripTV)
    {
        Play(TEXT("Tick"),Cm(3.91,4.301,1.02),.324f,.78f);
        if(Law.S.TVOff)
        {
            for(float D:{.48f,.716f,1.71f})Play(TEXT("Knock"),Cm(3.672,1.72,1.3),.23f,.86f,D);
            Cue(TEXT("雪花声停了。身后，两短，一长。"),3.6f);
        }
        WriteSave();
    }
    if(E&SC::SlipOut){Play(TEXT("Cloth"),View->GetComponentLocation(),.22f,1.1f);Message(TEXT("松手，再点一下收好回条。"));}
    if(E&SC::TrueLanding)Resolve(4);
}
