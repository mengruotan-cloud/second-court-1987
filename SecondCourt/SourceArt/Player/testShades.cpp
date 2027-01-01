#include "../HouseCore.h"
#include <cstdio>
using namespace SecondCourt;
#define REQUIRE(x) do{if(!(x)){std::printf("blind check line %d failed\n",__LINE__);return 1;}}while(false)
int main(){
 int cases=0;
 for(int order=0;order<3;order++)for(int detent=0;detent<3;detent++)for(int mode=0;mode<2;mode++)for(int rate=0;rate<4;rate++){
    FHouse h;h.Reset(3);
    const float X=h.SashX(order),Y=.748f,Z=1.534f;
    const float dy=h.SashY(order)-Y,dz=2.235f-Z,L=Root(dy*dy+dz*dz);
    const int hz=rate==0?15:rate==1?30:rate==2?60:120;
    auto exposure=[&](float seconds,bool hall,bool beam,float z=0.f){
       unsigned e=0;
       for(int i=0;i<int(seconds*hz);i++)e|=h.SeeLight(1.f/hz,X,Y,Z,0,dy/L,z,detent,hall,beam);
       return e;
    };
    unsigned shut=1u<<order,op=shut<<3;
    REQUIRE(exposure(1.5f,false,true,-dz/L)==0);
    REQUIRE(exposure(.29f,false,true,dz/L)==0);
    REQUIRE(exposure(2.f,mode==1,mode==0,dz/L)&shut);
    REQUIRE(h.BlindValue(order)>.99f);
    REQUIRE((exposure(7.f,mode==1,mode==0,dz/L)&(shut|op))==0);
    REQUIRE((exposure(1.74f,false,false)&op)==0);
    REQUIRE(exposure(3.57f,false,false)&op);
    REQUIRE(!h.BlindValue(order));
    REQUIRE(!(exposure(.79f,true,false)&shut));
    REQUIRE(exposure(6.f,false,true,dz/L)&shut);
    h.Mark(SentA+order);
    REQUIRE(exposure(.26f,true,true,dz/L)&op);
    REQUIRE(!(exposure(12.f,true,true,dz/L)&shut));
    REQUIRE(!h.BlindValue(order));
    h.S.N.FloorNo=1;
    REQUIRE(exposure(4.f,true,true,dz/L)==0);
    REQUIRE(!h.BlindValue(-1)&&!h.BlindValue(3));
    cases++;
 }
 std::printf("PASS %d upper window cases: three households, beam and corridor, quick sweep, cooldown, consent, floor isolation, 15-120 Hz\n",cases);
 return 0;
}
