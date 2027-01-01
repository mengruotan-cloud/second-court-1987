#include "../HouseCore.h"
#include <cstdio>
#include <cstdlib>
using namespace SecondCourt;
using N=FNights;
#define TEST(x) do{if(!(x)){std::printf("check %d failure in %d %d %d, last %d %s\n",__LINE__,end,privacy,choice,int(n.NoticeNo),NightMessage(int(n.NoticeNo)));return EXIT_FAILURE;}}while(false)
int main(){
  for(int end=1;end<=4;++end)for(int privacy=1;privacy<=2;++privacy)for(int choice=1;choice<=2;++choice){
    FHouse h;h.StartCoda(end,privacy,choice);
    auto& s=h.S;auto& n=s.N;
    auto grab=[&](int k,float d=617){h.Contact(k);h.Drag(d);h.Release();};
    auto wait=[&](float t){for(int i=0;i<int(t*120.f+.5f);++i)h.Tick(0,0);};
    auto travel=[&](bool up){
      wait(.84f);s.X=up?6.07f:7.361f;s.Y=up?-1.993f:-2.391f;
      for(int i=0;i<18;++i)h.Tick(0,-1.203f);
    };
    TEST(n.Coda==end&&n.FloorNo==2&&h.Clear(s.X,s.Y));
    travel(true);TEST(n.FloorNo==2&&n.NoticeNo==155);
    travel(false);TEST(n.FloorNo==2&&!h.Eligible(1));
    grab(N::Pair);TEST(n.PairGrip==1);
    h.Contact(N::CheckPair);TEST(n.Stubs==1);
    grab(N::Wash0);TEST(!n.Washing[0]);n.Stubs=2;
    grab(N::Wash0);grab(N::Wash1);TEST(n.NoticeNo==(privacy==2?156:136));grab(N::Wash2);TEST(n.HasMap());
    travel(false);TEST(n.FloorNo==1);
    travel(true);TEST(n.FloorNo==1);
    h.Contact(N::Phone);
    grab(N::NumberPlate,182);TEST(n.ReturnRotary==4);
    grab(N::NumberPlate,125);TEST(n.ReturnRotary==4);
    wait(1.3f);TEST(n.Prefix==4);
    grab(N::NumberPlate,544);wait(1.4f);TEST(!n.Connected&&n.NoticeNo==142);
    grab(N::NumberPlate,110);wait(.5f);TEST(n.Prefix==2);
    h.Restore();TEST(n.Prefix==2);
    grab(N::NumberPlate,355);wait(.96f);TEST(n.Connected);
    travel(true);TEST(n.FloorNo==2);
    travel(false);TEST(n.FloorNo==2);
    h.Contact(N::PlaceB);grab(N::Vent);TEST(!n.Shutters);h.Contact(N::PlaceA);
    TEST(n.Places==3);
    grab(N::Vent);TEST(n.Shutters==1);
    grab(N::Microphone,467);h.Contact(N::Patch);TEST(!n.Relay);
    grab(N::Microphone,-151);TEST(n.MikeClear());
    h.Contact(N::Patch);TEST(n.Relay>0);
    wait(7.5f);h.Restore();h.Contact(N::Headset);TEST(!n.Reply);
    wait(12.23f);TEST(n.Relay>19.3f);
    h.Contact(N::Headset);wait(6);TEST(n.Reply&&n.CodaWatch>5.8f);
  }
  std::puts("All 16 relay variants passed: gating, stairs, wrong/overlapping digits, redial, saves, mic and receiver.");
}
