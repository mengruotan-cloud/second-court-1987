#include "../HouseCore.h"
#include <cstdio>
#include <cstdlib>
#include <initializer_list>
using namespace SecondCourt;
#define Check(x) do{if(!(x)){printf("FAILED at %d: %s\n",__LINE__,#x);return 2;}}while(false)
static void advance(FHouse& h,float t,float x=0,float y=0){for(int i=0;i<int(t*120+.5f);i++)h.Tick(x,y);}
int main(){
  FHouse h;h.Reset(2);auto& s=h.S;
  Check(h.Clear(s.X,s.Y));Check(!h.Clear(0,-.18f));Check(!h.Clear(-.32f,1.6f));
  s.X=.264f;s.Y=-.687f;h.Begin(Home,false);advance(h,.4f);Check(s.AngleA==0);
  h.Drag(180);advance(h,.85f);h.Release();
  Check(s.Phase==Coasting&&s.AngleA>38&&s.Alarm==2);Check(h.TakeEvents()&Creak);
  advance(h,5);Check(s.Phase==Waiting&&s.Left==1&&s.Right==1);
  h.Begin(Home,false);h.Drag(-210);advance(h,.8f);h.Release();Check(s.Shut&&s.AngleA<.3f);
  advance(h,3.92f);Check(s.Phase==WalkingBack);advance(h,.41f);Check(s.Phase==Sewing&&s.Rested);
  puts("Door A: no click animation, 28 deg/s squeal, 1.2s coast, step positions and 4.5s return OK");
  h.Reset(4);h.Begin(Home,true);h.Drag(340);advance(h,11.9f);h.Release();
  Check(s.AngleA>72&&s.Phase==Sewing);s.X=.12f;s.Y=-.6f;advance(h,.94f,0,1);
  Check(s.Y>.08f&&s.Quiet&&s.CanEnter);
  puts("Silent passage through the swing OK");
  h.Reset(3);Check(h.Knock()==-3);
  h.Mark(Signal);advance(h,.3f);Check(h.Knock()==1);advance(h,.24f);Check(h.Knock()==2);advance(h,.22f);Check(h.Knock()==-1);
  advance(h,3);Check(h.Knock()==1);advance(h,.25f);Check(h.Knock()==2);advance(h,.84f);Check(h.Knock()==3);
  advance(h,2);Check(s.CanEnter);h.Begin(Across,false);h.Drag(400);advance(h,1.3f);h.Release();Check(s.AngleB>83);
  puts("308: cadence failure/retry, retreat, latch, manual swing OK");
  h.Begin(PullOut,false);Check(s.Grip==0);h.Begin(Wheel,false);h.Drag(500);Check(s.WheelTurn==1);h.Begin(PullOut,false);h.Drag(194);Check(s.Drawer==1);
  for(int i=0;i<6;i++){
    h.Reset(i);auto pattern=h.Tone(0);Check(h.Strike(pattern)==0);h.Begin(TapValve,false);h.Drag(395);Check(s.Valve==1);
    Check(h.Strike((pattern+1)%3)==-1);for(int j=0;j<FHouse::Count;j++)Check(h.Strike(h.Tone(j))==j+1);
    Check(s.WaterDone&&h.Strike(0)==0);
    h.Begin(Hatch,false);h.Drag(200);Check(s.Hatch==1);
  }
  puts("Wheel, drawer, 6 pipe phrases with incorrect input and retry, hatch OK");
  Check(!h.Submit(3));for(int k:{Slip,Receipt,Heard})h.Mark(k);
  Check(!h.Eligible(1)&&!h.Eligible(2)&&!h.Eligible(3));h.Mark(Signal);Check(!h.Eligible(2));
  for(int j:{Housing,Transfer,Witness})h.Mark(j);
  Check(!h.Eligible(3));h.Begin(Cover,false);Check(s.Grip!=Cover);
  Check(h.Dial(-1,1)<0&&h.Dial(2,-1)==9);Check(h.Dial(2,-1)==8&&h.Dial(2,-1)==7);
  Check(!s.CaseOpen);for(int i=0;i<3;++i)h.Dial(0,1);h.Dial(1,1);Check(s.CaseOpen&&h.Dial(2,1)<0);
  h.Begin(Cover,false);h.Drag(263);Check(s.Lid==1);h.Release();h.Restore();Check(s.Lid==1&&s.CaseOpen);
  h.Mark(Statement);h.ToggleTV();Check(s.TVOff);h.ToggleTV();Check(!s.TVOff);
  s.X=2.93f;s.Y=.91f;Check(!h.Clear(2.93f,1.6f));h.Begin(Third,false);h.Drag(420);advance(h,1.21f);h.Release();
  Check(s.AngleC>92&&h.Clear(2.93f,1.6f));advance(h,2.2f,0,1);Check(s.Y>2.8f);
  puts("306: hinged leaf, 3 wheels, lid interlock, persistence, power OK");
  Check(!h.Eligible(3)&&!h.Submit(1));h.Mark(Letter);h.Mark(Card305);s.N.Bead=1;Check(h.Eligible(3));Check(h.Submit(3)&&!h.Submit(1));
  h.Reset(3);s.X=7.08f;s.Y=-2.54f;advance(h,.2f,0,-1);Check(s.Loops==1&&s.Y<-1&&s.X<.5f);
  puts("3 distinct filing decisions, resubmission lock & stair loop OK");
  h.Reset(4);Check(h.OfferPaper(-1,Statement)==-2&&!h.TakePaper(1));
  for(int j:{Slip,Signal,Receipt,Heard,Housing,Statement,Transfer,Witness})h.Mark(j);
  s.WaterDone=1;Check(!h.Eligible(4));Check(h.OfferPaper(0,Witness)==-1&&h.OfferPaper(2,Heard)==-1);
  const int list[]={Transfer,Statement,Witness};
  for(int k=0;k<3;++k){
    Check(h.OfferPaper(k,list[k])==1);Check(h.OfferPaper(k,list[k])==0);
    h.Begin(CardA+k,false);Check(!s.Grip&&!h.TakePaper(k));
    advance(h,1.61f);Check(s.CardPos[k]==.25f);h.Begin(CardA+k,false);
    h.Drag(-320);Check(s.CardPos[k]==.25f&&!h.TakePaper(k));
    h.Drag(269);Check(h.TakePaper(k)&&!h.TakePaper(k)&&!s.Grip);
  }
  Check(!h.Eligible(4));h.Mark(Letter);Check(!h.Eligible(4)&&h.FirstPass());s.N.Bead=1;Check(h.Eligible(4)&&h.Submit(4)&&!h.Submit(2));
  s.X=7.2f;s.Y=-2.449f;advance(h,.3f,0,-1);Check(s.End==4&&s.Loops==0&&(h.TakeEvents()&TrueLanding));
  puts("All three withheld statements, wrong evidence, grab limits & physical stair exit OK");
  h.Reset(5);h.Begin(Home,false);h.Drag(441);advance(h,1.2f);h.Release();h.Unlock();h.Begin(Across,false);h.Drag(441);advance(h,1.4f);h.Release();
  for(int m=0;m<20000;m++){h.Tick((std::rand()%5-2)*.8f,(std::rand()%5-2)*.8f);Check(h.Free(s.X,s.Y));}
  puts("20,000 collision steps OK");
  return 0;
}
