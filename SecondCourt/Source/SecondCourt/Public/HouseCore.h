#pragma once
// Original simulation. Units are metres, seconds, degrees. Fixed step 120 Hz.
// No platform headers or engine symbols. Shared by native UE and WebAssembly builds.
namespace SecondCourt {
inline float FAbs(float v) {return v<0?-v:v;}
inline float MinVal(float x,float y){return x<y?x:y;}
inline float MaxVal(float x,float y){return x>y?x:y;}
inline float Limit(float v,float a=0,float b=1){return MinVal(b,MaxVal(a,v));}
inline float Ease(float t){t=Limit(t);return t*t*(3-2*t);}
inline float SinRad(float a){
    const float p=a*a;
    return a*(1.f+p*(-.1666666667f+p*(.00833333333f+p*(-.000198412698f+p*(.000002755732f-p*.0000000250521f)))));
}
inline float CosRad(float a){return SinRad(1.57079632679f-a);}
inline float Sqr(float a){return a*a;}
inline float SqDist(float X,float Y,float A,float B){return Sqr(X-A)+Sqr(Y-B);}
inline float Root(float a){
#if defined(_MSC_VER) && !defined(__clang__)
    if(a<=0)return 0;
    float r=a>1?a:1;
    for(int j=0;j<12;++j)r=(r+a/r)*.5f;
    return r;
#else
    return __builtin_sqrtf(a);
#endif
}
struct FPoint {float X,Y;};
struct FRect {float X0,Y0,X1,Y1;};
#include "NightShift.h"
#include "NightText.h"
enum EPhase { Sewing,Coasting,Listening,Coming,Waiting,WalkingBack,Unlatched };
enum ESignals : unsigned {
    Creak=1u, Stop=2u, Rise=4u, ShoeA=8u, ShoeB=16u, ShoeC=32u, ShoeD=64u,
    Resume=128u, ClunkHome=256u, ClunkOther=512u, CreakOther=1024u, CloseToHome=2048u,
    AtDoor=4096u, Retreat=8192u, Retreat2=16384u, LatchFree=32768u, Loop=65536u, HaltWater=131072u,
    JamRelease=262144u, DrawerFree=524288u, CaseFree=1048576u, GoodPipe=2097152u, FailPipe=4194304u, Wake=8388608u,
    ClunkC=16777216u,CreakC=33554432u,OpenLock=67108864u,LidStop=134217728u,TripTV=268435456u,TrueLanding=536870912u,SlipOut=1073741824u,NewFloor=2147483648u
};
enum EAction { None,Home,Across,Cloth,Wheel,PullOut,TapValve,Hatch,Third,Cover,CardA,CardB,CardC };
enum EFact { Slip=0,Signal=1,Cassette=2,Heard=3,Transfer=4,Housing=5,Receipt=6,Witness=7,Note=8,Eye=9,Shadow=10,Statement=11,Luggage=12,Letter=13,SentA=14,SentB=15,SentC=16,Card305=17,Card309=18,Card310=19 };
struct FHouseState {
    float X,Y,VX,VY,Time,Distance;
    float AngleA,AngleB,HandA,HandB,SpeedA,SpeedB,Grip,Soft;
    float Phase,PhaseTime,Still,Heat,Alarm,Quiet,Shut,Rested;
    float Left,Right,LeftZ,RightZ,CanEnter,BeatCount,BeatTime,LastKnock;
    float Curtain,WheelTurn,Drawer,Valve,Hatch,PipeStep,WaterDone,Seed;
    float Facts,Loops,CreakDelay,Bump,LastImpact,End,ChairDelay,HoldOpen;
    float HalfYear,AngleC,HandC,SpeedC,DigitA,DigitB,DigitC,CaseOpen,Lid,TVOff;
    float CardPos[3],Posted;
    FNights N;
};
static_assert(sizeof(FHouseState)==sizeof(float)*146,"State layout");
struct FHouse {
    FHouseState S{};
    unsigned Events=0;
    // The old reserved save word records the discovery. Exposure is intentionally transient.
    float TraceAge=0;
    void BeginLabel(){TraceAge=0;}
    float ReadMark(float normal,float lateral,float upright,bool torch,float dt){
        if(!Has(Cassette)||S.N.Coda){TraceAge=0;return 0;}
        const bool reverse=normal<-.52f&&normal>=-1.001f&&upright>.55f&&upright<=1.001f;
        const float angle=lateral<0?-lateral:lateral;
        const bool side=angle>=.375f&&angle<.793f;
        const bool lit=reverse&&(torch||side);
        const float delta=dt>0?MinVal(dt,.115f):0;
        if(lit)TraceAge=Limit(TraceAge+delta,0,.57f);
        else TraceAge=0;
        if(TraceAge>=.55f)S.HalfYear=1;
        if(!reverse)return 0;
        if(S.HalfYear==1)return lit?1.f:.69f;
        const float x=Limit(TraceAge/.55f);
        return x*x*(3.f-2.f*x);
    }
    // Reversible hardware above 305, 309 and 310. Each reopens when the passage is quiet.
    struct FSlattedBlind {
        float Charge=0,Travel=0,Keep=0,Rest=0;
        bool Shut=false;
    };
    FSlattedBlind Sashes[3]{};
    void ClearBlinds(){for(auto& b:Sashes)b=FSlattedBlind{};}
    static float SashX(int i){return i==0?-3.69f:i==1?3.45f:-2.47f;}
    static float SashY(int i){return i==2?1.522f:-.022f;}
    float BlindValue(int i)const{return i>=0&&i<3?Ease(Sashes[i].Travel):0;}
    unsigned SeeLight(float dt,float px,float py,float pz,float ux,float uy,float uz,int level,bool hall,bool torch){
        if(S.N.FloorNo!=3||S.N.Coda){ClearBlinds();return 0;}
        if(dt<=0||S.End||S.Posted)return 0;
        dt=Limit(dt,0,.115f);
        unsigned events=0;
        const bool corridor=py>.031f&&py<1.47f;
        // Test the actual ray at the glazing. The narrower spot reaches further.
        const float reach=level==0?2.38f:level==2?4.33f:3.12f;
        const float spill=level==0?.186f:level==2?.042f:.105f;
        for(int i=0;i<3;i++){
            auto& b=Sashes[i];
            float dx=SashX(i)-px,dy=SashY(i)-py;
            bool visible=corridor&&FAbs(uy)>.065f&&uy*dy>0;
            float depth=visible?dy/uy:0.f;
            bool closeTo=dx*dx+dy*dy<(i==0?4.21f:i==1?3.66f:3.136f);
            bool inBeam=visible&&torch&&depth<reach&&FAbs(dx-ux*depth)<.407f+spill*depth&&
                        FAbs(pz+depth*uz-2.235f)<.125f+spill*depth;
            bool trusted=Has(SentA+i);
            bool lit=!trusted&&(inBeam||(hall&&corridor&&closeTo));
            b.Rest=MaxVal(0,b.Rest-dt);
            if(!b.Shut){
                b.Charge=lit&&!b.Rest?b.Charge+dt:MaxVal(0,b.Charge-dt*2.8f);
                if(b.Charge>((inBeam?.56f:.945f)+.117f*i)){
                    b.Shut=true;b.Charge=0;b.Keep=2.391f+.511f*i;events|=1u<<i;
                }
            }else{
                if(trusted)b.Keep=0;
                else if(lit)b.Keep=MaxVal(2.132f,b.Keep);
                else b.Keep-=dt;
                if(b.Keep<=0){b.Shut=false;b.Rest=3.67f;events|=8u<<i;}
            }
            b.Travel=Limit(b.Travel+dt*(b.Shut?1.965f:-.874f));
        }
        return events;
    }
    static constexpr float Radius=.149f;
    static constexpr float Step=1.f/120.f;
    static constexpr float Deg=.0174532925199433f;
    static constexpr int Count=5;
    void Reset(int seed){
        S=FHouseState{};Events=0;BeginLabel();ClearBlinds();S.X=.378f;S.Y=-1.911f;S.Seed=float(unsigned(seed)%6u);
        S.N.Init(int(S.Seed));S.LastKnock=-2;S.LastImpact=-5;S.Phase=Sewing;
    }
    void StartCoda(int end,int privacy,int choice){
        Reset(0);
        S.X=5.975f;S.Y=.292f;
        S.N.StartCoda(end,privacy,choice);
        S.TVOff=1;S.CanEnter=1;
    }
    bool Has(int k)const{return k>=0&&k<20&&((int(S.Facts)&(1<<k))!=0);}
    void Mark(int k){if(k>=0&&k<=19)S.Facts=float(int(S.Facts)|(1<<k));}
    unsigned TakeEvents(){unsigned e=Events;Events=0;return e;}
    void SetPhase(EPhase q){S.Phase=float(q);S.PhaseTime=0;S.Still=0;}
    static FPoint PointOnLeaf(int which,float degrees,float along,float inset){
        float a=degrees*Deg;float c=CosRad(a),s=SinRad(a);
        float k=which==1?-1.f:1.f;
        return {(which==1?-.439f:(which==2?-.759f:2.501f))+along*c-inset*s,(which==1?-.18f:1.68f)+k*(along*s+inset*c)};
    }
    FPoint Handle(int which)const{
        bool inner=which==1?S.Y<-.107f:S.Y>1.56f;
        return PointOnLeaf(which,which==1?S.AngleA:(which==2?S.AngleB:S.AngleC),.734f,inner?.05f:-.08f);
    }
    static float DistanceLeaf(float x,float y,int which,float angle,FPoint* out=nullptr){
        auto h=PointOnLeaf(which,angle,0,-.021f);
        auto t=PointOnLeaf(which,angle,.878f,-.021f);
        float u=Limit(((x-h.X)*(t.X-h.X)+(y-h.Y)*(t.Y-h.Y))/.770884f);
        float a=h.X+(t.X-h.X)*u,b=h.Y+(t.Y-h.Y)*u;
        if(out)*out={a,b};
        return Root(SqDist(x,y,a,b));
    }
    int BlockingDoor()const{
        if(S.N.FloorNo!=3||S.Grip||S.End)return 0;
        for(int k=1;k<=3;k++){
            const float angle=k==1?S.AngleA:k==2?S.AngleB:S.AngleC;
            if(DistanceLeaf(S.X,S.Y,k,angle)<Radius+.05f)return k;
        }
        return 0;
    }
    static bool Zone(float x,float y){
        // A union of rooms with real wall depths and cut-through openings.
        return (x>=-6.32f&&x<=8.29f&&y>=0&&y<=1.50f)||
        (x>=-1.88f&&x<=1.86f&&y>=-4.25f&&y<=-.169f)||
        (x>=-.427f&&x<=.427f&&y>=-.246f&&y<=.053f)||
        (x>=-2.22f&&x<=1.64f&&y>=1.669f&&y<=5.28f)||
        (x>=-.747f&&x<=.107f&&y>=1.45f&&y<=1.705f)||
        (x>=1.985f&&x<=5.404f&&y>=1.669f&&y<=4.974f)||
        (x>=2.513f&&x<=3.367f&&y>=1.45f&&y<=1.705f)||
        (x>=-6.32f&&x<=-3.04f&&y>=1.665f&&y<=4.10f)||
        (x>=-5.416f&&x<=-3.984f&&y>=1.48f&&y<=1.677f)||
        (x>=5.40f&&x<=8.27f&&y>=-2.848f&&y<=.10f);
    }
    bool Free(float x,float y,float r=Radius)const{
        if(S.N.FloorNo<3)return FNights::Inside(int(S.N.FloorNo),x,y,r);
        if(!Zone(x,y)||!Zone(x-r,y)||!Zone(x+r,y)||!Zone(x,y-r)||!Zone(x,y+r))return false;
        float q=r*.70710678f;
        if(!Zone(x-q,y-q)||!Zone(x+q,y-q)||!Zone(x-q,y+q)||!Zone(x+q,y+q))return false;
        const FRect walls[]={
            {-1.856f,-2.369f,-1.255f,-1.256f},{-1.838f,-.38f,-.727f,-.161f},
            {.649f,-.854f,1.79f,-.182f},{-1.698f,-4.22f,.343f,-3.224f},{.765f,-4.12f,1.762f,-3.372f},
            {-2.21f,2.289f,-1.611f,4.18f},{-2.22f,1.666f,-1.91f,1.855f},
            {.947f,2.081f,1.62f,3.566f},{.384f,4.575f,1.502f,5.211f},
            {-1.132f,4.087f,.131f,4.67f},{-1.578f,3.369f,-1.065f,3.912f},
            {-6.31f,2.072f,-6.12f,3.427f},{-5.953f,3.208f,-3.421f,4.067f},
            {-6.148f,.012f,-5.628f,.428f},{-4.089f,1.181f,-3.776f,1.509f},
            {-3.667f,1.022f,-3.234f,1.502f},{-2.658f,.004f,-1.012f,.423f},
            {-1.934f,1.294f,-1.014f,1.51f},{-.94f,0,-.694f,.244f},
            {.571f,1.274f,1.586f,1.55f},{1.086f,0,1.82f,.231f},
            {1.791f,1.038f,2.234f,1.49f},{1.956f,0,2.731f,.467f},
            {4.086f,1.263f,4.877f,1.53f},{4.124f,.003f,4.962f,.383f},
            {6.253f,1.168f,7.079f,1.504f},{7.244f,.885f,8.237f,1.535f},
            {6.149f,-2.85f,6.311f,-.242f},{8.147f,-2.85f,8.24f,-.24f},
            {8.193f,-.739f,8.29f,1.513f},
            {2.221f,4.085f,3.57f,4.84f},{3.53f,4.22f,4.434f,4.9f},
            {4.48f,2.154f,5.333f,4.389f},{3.667f,1.679f,4.688f,2.224f},{2.10f,2.87f,2.58f,3.34f}
        };
        for(const FRect& w:walls){
            if(x<w.X0-r||y<w.Y0-r||x>w.X1+r||y>w.Y1+r)continue;
            if(SqDist(x,y,Limit(x,w.X0,w.X1),Limit(y,w.Y0,w.Y1))<r*r)return false;
        }
        if(x>=-1.8f+2.12f*S.Curtain*.85f-r&&x<=.394f+r&&FAbs(y+3.086f)<r+.033f)return false;
        if(x>=-.415f-r&&x<=-.032f+r&&y<4.125f&&y>4.086f-.324f*S.Drawer-r)return false;
        return true;
    }
    bool Clear(float x,float y)const{
        if(S.N.FloorNo<3)return Free(x,y);
        return Free(x,y)&&DistanceLeaf(x,y,1,S.AngleA)>=Radius+.027f&&DistanceLeaf(x,y,2,S.AngleB)>=Radius+.027f&&DistanceLeaf(x,y,3,S.AngleC)>=Radius+.027f;
    }
    bool MoveLeaf(int k,float a){
        FPoint nearest;
        float d=DistanceLeaf(S.X,S.Y,k,a,&nearest),safety=Radius+.028f;
        if(d>=safety)return true;
        if(d<.001f)return false;
        float X=nearest.X+(S.X-nearest.X)*safety/d,Y=nearest.Y+(S.Y-nearest.Y)*safety/d;
        if(Free(X,Y)&&(k==1||DistanceLeaf(X,Y,1,S.AngleA)>safety)&&
           (k==2||DistanceLeaf(X,Y,2,S.AngleB)>safety)&&(k==3||DistanceLeaf(X,Y,3,S.AngleC)>safety)){
            S.X=X;S.Y=Y;return true;
        }
        return false;
    }
    void Begin(int id,bool gentle){
        if(id<1||S.End>0||S.Posted>0)return;
        if(id>=13){if(S.N.CanHold(id-13)){S.Grip=float(id);S.Soft=gentle?1.f:0.f;}return;}
        if(S.N.FloorNo!=3)return;
        if(id==Across&&!S.CanEnter)return;
        if(id==PullOut&&S.WheelTurn<.999f)return;
        if(id>=CardA&&(!Has(SentA+id-CardA)||Has(Card305+id-CardA)||S.CardPos[id-CardA]<.25f))return;
        if(id==Cover&&!S.CaseOpen)return;
        if(id==Hatch&&!S.WaterDone)return;
        if(id==TapValve&&S.Valve>=.999f)return;
        S.Grip=float(id);S.Soft=gentle?1.f:0.f;
        S.HandA=S.AngleA;S.HandB=S.AngleB;S.HandC=S.AngleC;
    }
    void Release(){
        if(S.Grip>=13)S.N.LetGo(int(S.Grip)-13);
        S.Grip=0;S.Soft=0;S.HandA=S.AngleA;S.HandB=S.AngleB;S.HandC=S.AngleC;
        S.SpeedA*=.15f;S.SpeedB*=.15f;S.SpeedC*=.15f;
    }
    void Drag(float d){
        d=Limit(d,-800,800);
        if(S.Grip>=13){S.N.Pull(int(S.Grip)-13,d);return;}
        if(S.Grip==Home)S.HandA=Limit(S.HandA+d*.224f,0,94);
        if(S.Grip==Across)S.HandB=Limit(S.HandB+d*.224f,0,94);
        if(S.Grip==Third)S.HandC=Limit(S.HandC+d*.224f,0,94);
        if(S.Grip>=CardA&&S.Grip<=CardC){
            const int i=int(S.Grip)-CardA;
            auto& v=S.CardPos[i];const float prev=v;
            v=Limit(v+d/308.f,.25f,1);
            if(prev<.965f&&v>=.965f){v=1;Events|=SlipOut;}
        }
        if(S.Grip==Cover){
            float old=S.Lid;S.Lid=Limit(S.Lid+d/236.f);
            if(old<.94f&&S.Lid>=.94f)Events|=LidStop;
        }
        if(S.Grip==Cloth){
            float old=S.Curtain;S.Curtain=Limit(S.Curtain+d/346.f);
            if(!Free(S.X,S.Y))S.Curtain=old;
        }
        if(S.Grip==Wheel&&S.WheelTurn<.9999f){
            S.WheelTurn=Limit(S.WheelTurn+d/487.f);
            if(S.WheelTurn>=.9999f){S.WheelTurn=1;Events|=JamRelease;}
        }
        if(S.Grip==PullOut){
            float old=S.Drawer;S.Drawer=Limit(S.Drawer+d/189.f);
            if(!Free(S.X,S.Y))S.Drawer=old;
            if(old<.815f&&S.Drawer>=.815f)Events|=DrawerFree;
        }
        if(S.Grip==TapValve&&S.Valve<1){
            S.Valve=Limit(S.Valve+d/326.f);
            if(S.Valve>=.999f){S.Valve=1;Events|=HaltWater;}
        }
        if(S.Grip==Hatch){
            float old=S.Hatch;S.Hatch=Limit(S.Hatch+d/179.f);
            if(old<.78f&&S.Hatch>=.78f)Events|=CaseFree;
        }
    }
    int Dial(int index,int dir){
        if(index<0||index>2||dir==0||S.End||S.CaseOpen)return -1;
        float& d=index==0?S.DigitA:(index==1?S.DigitB:S.DigitC);
        d=float((int(d)+(dir>0?1:9))%10);
        if(S.DigitA==3&&S.DigitB==1&&S.DigitC==7){
            S.CaseOpen=1;Events|=OpenLock;
        }
        return int(d);
    }
    int OfferPaper(int row,int paper){
        if(S.End||S.Posted||row<0||row>2||!Has(Heard)||!Has(Receipt)||!Has(paper))return -2;
        if(Has(Card305+row)||Has(SentA+row))return 0;
        static constexpr int needed[3]={Transfer,Statement,Witness};
        if(paper!=needed[row])return -1;
        Mark(SentA+row);S.CardPos[row]=-.432f;return 1;
    }
    bool TakePaper(int row){
        if(S.End||S.Posted||row<0||row>2||Has(Card305+row)||!Has(SentA+row)||S.CardPos[row]<.965f)return false;
        Mark(Card305+row);Release();return true;
    }
    void ToggleTV(){
        if(S.End)return;
        S.TVOff=S.TVOff?0:1;Events|=TripTV;
    }
    void DoorAdvance(int k,float& angle,float& target,float& speed,float dt){
        const bool held=S.Grip==float(k==3?int(Third):k);
        const float cap=(held&&S.Soft)?6.45f:103.f;
        float want=held?Limit((target-angle)*17.6f,-cap,cap):0.f;
        speed+=(want-speed)*Limit(dt*(held?25.f:32.f));
        if(FAbs(speed)<.041f&&FAbs(want)<.04f)speed=0;
        float a=Limit(angle+speed*dt,0,94);
        if(a<.438f&&target<a&&speed<0&&target<.155f)a=0;
        if(FAbs(a-angle)>.000001f&&!MoveLeaf(k,a)){
            speed=0;target=angle;S.Bump=.4f;return;
        }
        if((a==0&&angle>.001f)||(angle>.438f&&a<=.438f&&target<.155f)){
            if(S.Time-S.LastImpact>.43f){Events|=(k==1?ClunkHome:(k==2?ClunkOther:ClunkC));S.LastImpact=S.Time;}
        }
        if(FAbs(speed)>28.f&&S.CreakDelay<=0&&FAbs(a-angle)>.01f){
            S.CreakDelay=1.33f;Events|=(k==1?Creak:(k==2?CreakOther:CreakC));
        }
        if(a<=0||a>=94)speed=0;
        angle=a;
        if(!held)target=angle;
    }
    void Unlock(){
        if(S.CanEnter)return;
        S.CanEnter=1;S.Left=0;S.Right=0;S.LeftZ=0;S.RightZ=0;S.BeatCount=0;
        SetPhase(Unlatched);Events|=LatchFree;
    }
    int Knock(){
        if(S.End>0||S.CanEnter)return 0;
        float t=S.Time-S.LastKnock;
        if(t<.082f)return -2;
        S.LastKnock=S.Time;
        if(!Has(Signal))return -3;
        if(S.BeatCount==0||t>2.54f){S.BeatCount=1;return 1;}
        if(S.BeatCount==1&&t<=.59f){S.BeatCount=2;return 2;}
        if(S.BeatCount==2&&t>=.62f&&t<=2.54f){
            S.BeatCount=0;S.HoldOpen=1;
            if(S.Phase!=WalkingBack){S.Shut=0;SetPhase(WalkingBack);Events|=Retreat;}
            return 3;
        }
        S.BeatCount=1;return -1;
    }
    int Tone(int i)const{
        if(i<0||i>=Count)return -1;
        const int patterns[6][Count]={{0,2,1,0,1},{1,0,2,2,0},{2,1,0,1,2},{0,1,0,2,1},{2,0,2,1,0},{1,2,1,0,2}};
        return patterns[int(Limit(S.Seed,0,5))][i];
    }
    int Strike(int i){
        if(S.Valve<1||S.WaterDone||i<0||i>2)return 0;
        if(i!=Tone(int(S.PipeStep))){S.PipeStep=0;Events|=FailPipe;return -1;}
        S.PipeStep+=1;
        if(S.PipeStep>=Count){S.WaterDone=1;Events|=GoodPipe;}
        return int(S.PipeStep);
    }
    bool FirstPass()const{
        return Has(Slip)&&Has(Receipt)&&Has(Heard)&&Has(Housing)&&Has(Transfer)&&Has(Statement)&&Has(Witness)&&Has(Letter)&&S.WaterDone>=1;
    }
    void Contact(int k){
        if(S.End||S.Posted||S.Grip||!S.N.Visible(k))return;
        if(S.N.View(k).Axis)Begin(k+13,false);
        else S.N.Hit(k,S.Time,S.Curtain>.67f,S.TVOff>0);
    }
    bool Eligible(int id)const{
        if(!S.N.CanPost()||!FirstPass())return false;
        if(!Has(Slip)||!Has(Receipt)||!Has(Heard))return false;
        if(id==1)return true;
        if(id==2)return Has(Signal)||S.Quiet>0;
        if(id==3)return Has(Card305)||Has(Card309)||Has(Card310);
        if(id==4)return Has(Letter)&&Has(Card305)&&Has(Card309)&&Has(Card310);
        return false;
    }
    bool Submit(int id){
        if(S.End!=0||S.Posted||!Eligible(id))return false;
        if(id==4){S.Posted=1;Release();return true;}
        S.End=float(id);Release();return true;
    }

    void ChangeFloor(int target){
        bool down=target<int(S.N.FloorNo);
        Release();S.VX=0;S.VY=0;S.N.Arrival=.72f;
        S.X=down?5.975f:7.248f;S.Y=.292f;
        S.N.FloorNo=float(target);
        if(target==3&&S.N.ReturnOK()&&!FNights::Bit(S.N.Flags,16)){
            S.Curtain=0;S.TVOff=0;
            FNights::Set(S.N.Flags,16);
        }
        Events|=NewFloor;
    }
    void Neighbor(float dt){
        S.PhaseTime+=dt;
        if(S.BeatCount>0&&S.Time-S.LastKnock>2.54f)S.BeatCount=0;
        if(S.CanEnter)return;
        const float old=S.PhaseTime-dt;
        if(S.Phase==Sewing){
            const float velocity=FAbs(S.SpeedA);
            S.Heat=Limit(S.Heat+dt*(MaxVal(0,velocity-7.25f)*.139f-.132f),0,3);
            const float gap=.878f*SinRad(S.AngleA*Deg);
            if(gap>=.03f&&(S.Heat>.126f||velocity>28.f)){
                S.Alarm=velocity>28.f?2.f:1.f;
                S.ChairDelay=S.Alarm==2?.93f:2.5f;
                S.Shut=0;SetPhase(Coasting);Events|=Stop;
            }else if(S.Y>.068f&&S.AngleA>25){
                S.Quiet=1;S.Alarm=0;Unlock();
            }
        }else if(S.Phase!=WalkingBack){
            if(S.AngleA<.35f&&S.Y<0){
                SetPhase(WalkingBack);S.Shut=1;Events|=Retreat;return;
            }
            if(S.Phase==Coasting&&S.PhaseTime>=1.2f)SetPhase(Listening);
            if(S.Phase==Listening){
                if(FAbs(S.SpeedA)<.9f)S.Still+=dt;else S.Still=0;
                if(S.Still>S.ChairDelay||S.PhaseTime>5.05f||S.Y>.24f){
                    SetPhase(Coming);Events|=Rise;
                }
            }else if(S.Phase==Coming){
                float t=S.PhaseTime;
                float left=t<1.54f?.58f*Ease((t-.48f)/.49f):.58f+.42f*Ease((t-1.54f)/.47f);
                float right=t<2.055f?.68f*Ease((t-.97f)/.54f):.68f+.32f*Ease((t-2.055f)/.55f);
                S.Left=left;S.Right=right;
                S.LeftZ=.04f*(SinRad(3.14159265f*Limit((t-.48f)/.49f))+SinRad(3.14159265f*Limit((t-1.54f)/.47f)));
                S.RightZ=.044f*(SinRad(3.14159265f*Limit((t-.97f)/.54f))+SinRad(3.14159265f*Limit((t-2.055f)/.55f)));
                if(old<.88f&&t>=.88f)Events|=ShoeA;
                if(old<1.42f&&t>=1.42f)Events|=ShoeB;
                if(old<1.92f&&t>=1.92f)Events|=ShoeC;
                if(old<2.515f&&t>=2.515f)Events|=ShoeD;
                if(t>=2.656f){S.Left=1;S.Right=1;S.LeftZ=S.RightZ=0;SetPhase(Waiting);Events|=AtDoor;}
            }
        }else{
            const float t=S.PhaseTime;
            S.LeftZ=0;S.RightZ=0;
            S.Left=MinVal(S.Left,1-Ease((t-.196f)/.96f));
            S.Right=MinVal(S.Right,1-Ease((t-.63f)/1.15f));
            if(old<.73f&&t>=.73f)Events|=Retreat2;
            if(S.HoldOpen&&t>=1.89f){Unlock();return;}
            if(S.Shut&&S.AngleA>2.0f&&t<4.5f){
                S.Shut=0;S.ChairDelay=.82f;SetPhase(Listening);return;
            }
            if(S.Shut&&t>=4.5f){
                S.Rested=1;S.Shut=0;S.Left=0;S.Right=0;S.Heat=0;
                SetPhase(Sewing);Events|=Resume;
                // After waiting out a full closed-door cycle the loose bolt can be bypassed with a silent exit.
            }
        }
    }
    void Tick(float dx,float dy,float dt=Step){
        if(S.End!=0)return;
        dt=Limit(dt,.0001f,.025f);
        S.Time+=dt;S.Bump=MaxVal(0,S.Bump-dt);S.CreakDelay=MaxVal(0,S.CreakDelay-dt);
        const float len=Root(dx*dx+dy*dy);if(len>1.94f){dx*=1.94f/len;dy*=1.94f/len;}
        float gain=Limit(dt*17.f);
        S.VX+=(dx-S.VX)*gain;S.VY+=(dy-S.VY)*gain;
        float x=S.X+S.VX*dt,y=S.Y+S.VY*dt;
        const float ox=S.X,oy=S.Y;
        if(Clear(x,S.Y))S.X=x;else S.VX=0;
        if(Clear(S.X,y))S.Y=y;else S.VY=0;
        S.Distance+=Root(SqDist(S.X,S.Y,ox,oy));
        S.N.Step(dt,S.Time,S.X,S.Y);
        if(S.N.FloorNo<3){
            if(S.N.Coda){
                if(S.N.Arrival<=0&&S.X>5.422f&&S.X<6.595f&&S.Y<-2.019f){
                    if(S.N.FloorNo==1&&S.N.Connected)ChangeFloor(2);
                    else{S.N.Tell(S.N.FloorNo==1?154:155,-1);S.Y=-1.44f;S.VY=0;}
                }else if(S.N.Arrival<=0&&S.N.FloorNo==2&&S.X>6.801f&&S.Y<-2.443f){
                    if(S.N.Stubs==2&&S.N.HasMap()&&!S.N.Connected)ChangeFloor(1);
                    else{S.N.Tell(153,-1);S.Y=-1.78f;S.VY=0;}
                }
                return;
            }
            if(S.N.Arrival<=0&&S.X>5.422f&&S.X<6.595f&&S.Y<-2.019f){
                if(S.N.FloorNo==1&&!S.N.Privacy){
                    S.N.Tell(127,-1);S.Y=-1.44f;S.VY=0;return;
                }
                if(S.N.FloorNo==2&&!S.N.ReturnOK()){
                    S.N.Tell(128,-1);S.Y=-1.44f;S.VY=0;return;
                }
                ChangeFloor(int(S.N.FloorNo)+1);
            }else if(S.N.Arrival<=0&&S.X>6.801f&&S.Y<-2.443f&&S.N.FloorNo==2){
                if(!S.N.CanDescend()||S.N.Privacy){
                    S.N.Tell(129,-1);S.Y=-1.782f;S.VY=0;return;
                }
                ChangeFloor(1);
            }
            return;
        }
        DoorAdvance(1,S.AngleA,S.HandA,S.SpeedA,dt);
        DoorAdvance(2,S.AngleB,S.HandB,S.SpeedB,dt);
        DoorAdvance(3,S.AngleC,S.HandC,S.SpeedC,dt);
        Neighbor(dt);
        for(int row=0;row<3;row++){
            if(Has(SentA+row)&&!Has(Card305+row)&&S.CardPos[row]<.25f)
                S.CardPos[row]=MinVal(.25f,S.CardPos[row]+dt*.453f);
        }
        if(S.N.Arrival<=0&&S.X>6.36f&&S.Y<-2.545f){
            if(S.Posted){S.End=4;S.VX=S.VY=0;Release();Events|=TrueLanding;return;}
            if(FirstPass()&&!S.N.ReturnOK()){ChangeFloor(2);return;}
            if(S.N.ReturnOK()){S.Y=-1.91f;S.VY=0;S.N.Tell(130,-1);return;}
            S.Loops+=1;S.X=.24f;S.Y=-1.833f;S.VX=S.VY=0;
            S.AngleA=S.HandA=S.SpeedA=0;
            S.Left=S.Right=S.LeftZ=S.RightZ=0;
            if(!S.CanEnter){S.Heat=0;S.Shut=0;S.HoldOpen=0;SetPhase(Sewing);}
            Release();Events|=Loop;
        }
    }
    void Restore(){
        BeginLabel();
        S.HalfYear=(S.HalfYear==1&&(Has(Cassette)||S.N.Coda))?1.f:0.f;
        ClearBlinds();
        S.VX=S.VY=S.SpeedA=S.SpeedB=S.SpeedC=S.Grip=S.End=0;
        S.HandA=S.AngleA=Limit(S.AngleA,0,94);S.HandB=S.AngleB=Limit(S.AngleB,0,94);
        S.Posted=0;
        for(int k=0;k<3;++k)S.CardPos[k]=Has(SentA+k)?Limit(S.CardPos[k],-.432f,1.f):0.f;
        S.HandC=S.AngleC=Limit(S.AngleC,0,94);
        S.DigitA=float(int(Limit(S.DigitA,0,9)));S.DigitB=float(int(Limit(S.DigitB,0,9)));S.DigitC=float(int(Limit(S.DigitC,0,9)));
        S.CaseOpen=(S.DigitA==3&&S.DigitB==1&&S.DigitC==7)?1.f:0.f;S.Lid=S.CaseOpen?Limit(S.Lid):0;
        if(S.N.FloorNo!=1&&S.N.FloorNo!=2&&S.N.FloorNo!=3)S.N.Init(int(Limit(S.Seed,0,5)));
        if(S.N.Coda){
            S.N.Coda=Limit(S.N.Coda,1,4);S.N.FloorNo=S.N.FloorNo==1?1.f:2.f;
            S.N.MicPan=Limit(S.N.MicPan);S.N.Rotary=Limit(S.N.Rotary);S.N.ReturnRotary=Limit(S.N.ReturnRotary,0,10);
            if(!S.N.ReturnRotary)S.N.Rotary=0;
        }
        S.N.CheckFish();
        S.N.ClockStep=Limit(S.N.ClockStep,0,3);
        S.N.CallSign=Limit(S.N.CallSign,0,5);
        S.N.Tray=Limit(S.N.Tray,0,3);S.N.Line=Limit(S.N.Line,0,3);
        if(!Clear(S.X,S.Y)){if(S.N.FloorNo<3){S.X=5.975f;S.Y=.292f;}else{S.X=.24f;S.Y=-1.833f;}}
        if(S.CanEnter){S.Phase=Unlatched;S.Left=S.Right=0;}
        Events=0;
    }
};
} // SecondCourt
