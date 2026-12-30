#include<mujoco/mujoco.h>
#include<cmath>
#include<algorithm>
using namespace std;
extern "C" double run(mjModel*m,mjData*d,double*p,double*o,double*tr){
mj_resetDataKeyframe(m,d,0);int l=mj_name2id(m,mjOBJ_BODY,"left_foot_link"),r=mj_name2id(m,mjOBJ_BODY,"right_foot_link");double last=0,cost=0;int i=0;
for(;i<5200;i++){
double t=.002*i-.35,a=clamp(t*5.,0.,1.),ph=6.283185*t/clamp(p[0],.38,.95),u=a*sin(ph),v=a*cos(ph),P=d->xmat[11]+.12*d->qvel[4],R=-d->xmat[14]+.12*d->qvel[3];
for(int j=0;j<2;j++){
int k=11+j*6;double s=j?-1:1,b=.4+p[1]+p[2]*max(0.,s*u),h=-b*.5+p[3]+s*(p[4]*v+p[5]*u);
double Q[]={h+p[6]*P,p[7]*u+p[8]*v+p[9]*R,0,b,-h-b+p[10]+p[11]*P,p[12]*u+p[13]*v+p[14]*R},K[]={145,120,90,160,48,48};
for(int l=0;l<6;l++)d->ctrl[k+l]=K[l]*(Q[l]-d->qpos[k+l+7])-(l<4?3.:1.3)*d->qvel[k+l+6];}
mj_step(m,d);
if(tr&&i%16==0)copy(d->qpos,d->qpos+m->nq,tr+i/16*m->nq);
if(i==4699)last=d->qpos[0];
cost+=fabs(d->qpos[1])+.5*fabs(d->qvel[1])+.5*fabs(d->qvel[0]-.33)+2*(1-d->xmat[17]);
if(d->qpos[2]<.62*.516||d->xmat[17]<.65)break;}
o[0]=i*.002;o[1]=d->qpos[0];o[2]=o[1]-last;o[3]=d->xmat[17];o[4]=(i==5200&&o[1]>=2&&o[2]>.1&&o[3]>.85);o[5]=d->qpos[1];
return i*.00035+4*min(d->xpos[3*l],d->xpos[3*r])-cost*.00045-fabs(o[5])+o[4]*10;}
