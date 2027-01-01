#include "../HouseCore.h"
using namespace SecondCourt;
static FHouse House;
extern "C" {
FHouseState* startCourt(int seed){House.Reset(seed);return &House.S;}
void beginRelay(int outcome,int privacy,int choice){House.StartCoda(outcome,privacy,choice);}
void stepHouse(float dx,float dy){House.Tick(dx,dy);}
unsigned shadePassage(float dt,float x,float y,float z,float a,float b,float c,int level,int hall,int beam){
    return House.SeeLight(dt,x,y,z,a,b,c,level,hall!=0,beam!=0);
}
float blindDepth(int i){return House.BlindValue(i);}
void beginLabel(){House.BeginLabel();}
float readMark(float normal,float lateral,float upright,int torch,float dt){
    return House.ReadMark(normal,lateral,upright,torch!=0,dt);
}
unsigned consume(){return House.TakeEvents();}
void startHand(int act,int soft){House.Begin(act,soft!=0);}
void endHand(){House.Release();}
void handMotion(float d){House.Drag(d);}
int spinDial(int i,int d){return House.Dial(i,d);}
int showPaper(int i,int f){return House.OfferPaper(i,f);}
int takeReply(int i){return House.TakePaper(i);}
void flipTV(){House.ToggleTV();}
int tapDoor(){return House.Knock();}
int tapPipe(int i){return House.Strike(i);}
int needTone(int i){return House.Tone(i);}
int readyForStairs(){return House.FirstPass();}
int reachNight(float x,float y,float z,float a,float b,float c){return House.S.N.Reach(x,y,z,a,b,c);}
int nightAxis(int k){return House.S.N.View(k).Axis;}
const char* nightVerb(int k){return House.S.N.View(k).Verb;}
const char* nightMessage(int msg){return NightMessage(msg);}
const char* chapterHead(){return NightChapter(House.S.N);}
const char* nightHint(int detail){return NightGoal(House.S.N,detail!=0);}
int activeNight(){return House.S.N.IsFinal();}
void contactNight(int k){House.Contact(k);}
float handPct(int k){return House.S.N.Control(k);}
float gaugeAt(int j){return House.S.N.TargetDial(j);}
int wireAt(int j){return House.S.N.SoundAt(j);}
float guideFish(int i){return FNights::TargetFish(i);}
int joinFish(int i){return House.S.N.FishFit(i);}
void turnFishPage(){House.S.N.ReadTracing();}
const char* fishMemo(){return FishHint(House.S.N);}
int voiceReady(){return House.S.N.NeedVoice();}
void heardMore(int j){House.S.N.Heard(j);}
int canFinish(int i){return House.Eligible(i);}
int finishCourt(int i){return House.Submit(i);}
int hasFact(int i){return House.Has(i);}
void addFact(int i){House.Mark(i);}
float getKnobX(int k){return House.Handle(k).X;}
float getKnobY(int k){return House.Handle(k).Y;}
int blockingDoor(){return House.BlockingDoor();}
int canStand(float x,float y){return House.Clear(x,y);}
void repairState(){House.Restore();}
void* memset(void *p,int c,__SIZE_TYPE__ n){
  auto* ptr=(volatile unsigned char*)p;
  for(__SIZE_TYPE__ i=0;i<n;++i)ptr[i]=(unsigned char)c;
  return p;
}
void* memcpy(void* p,const void* q,__SIZE_TYPE__ n){
  auto* pt=(volatile unsigned char*)p;
  auto* src=(const volatile unsigned char*)q;
  for(__SIZE_TYPE__ i=0;i<n;++i)pt[i]=src[i];
  return p;
}
}
