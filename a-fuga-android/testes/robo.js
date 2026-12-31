// robô: tenta atravessar cada fase jogando de verdade; mortal=false só conta dano. Confere se dá para terminar.
const {abrir}=require('./navegador.js');(async()=>{const f=+process.argv[2],mont=process.argv[3]==='m';const {p,fim}=await abrir();
const porao=process.argv[4]==='p';
const r=await p.evaluate(async({f,mont,porao})=>{window.semRelogio=true;if(f<0){let n=-f;await Telas.infinito({n})}else await Telas.jogar(f);if(porao){Jogo.entrarPorao(J.tocas[0])}const ruim={},t0=performance.now();let danos=0,quedas=0;const dn=Jogo.dano.bind(Jogo),cb=Jogo.caiuNoBuraco.bind(Jogo);
 const onde=()=>[...J.mapa.marcos].reverse().find(m=>m.x<=J.j.x)?.nome;
 Jogo.dano=(x,s)=>{const j=J.j;if(j.inv>0||j.turbo>0)return;danos++;ruim[onde()+':dano']=(ruim[onde()+':dano']||0)+1;const v=j.montado;dn(x,s);if(J&&!J.fim)J.j.vidas=3;};
 Jogo.caiuNoBuraco=()=>{quedas++;ruim[onde()+':queda']=(ruim[onde()+':queda']||0)+1;J.j.vidas=5;cb();J.j.vidas=3;J.j.x-=(quedas*17)%60;};
 let pul=0,parado=0,ux=0,tempoFase=0,tent=0,recuo=0;const S0=Controles.seguro={esq:false,dir:false,baixo:false,pulo:false};
 const passos=120*(J.mapa.rio?600:420);let i=0;
 for(;i<passos&&J&&!J.acabou&&!(porao&&!J.sala);i++){const j=J.j;if(mont&&!j.montado&&j.inv<=0&&!J.fim){j.montado=true}
  if(i%4===0){const s=S0;Controles.seguro=s;s.esq=s.baixo=false;s.dir=true;
   if(J.barco){const o=J.pedras.find(o=>!o.fora&&o.x>j.x&&o.x-j.x<(o.tronco?120:95));if(o&&j.chao&&J.rampas.every(q=>Math.abs(q.x-j.x)>60)){Controles.apertar('pulo');s.pulo=true;pul=60}const e=J.inimigos.find(e=>e.estado!=='voa'&&e.x>j.x&&e.x-j.x<150);if(e&&j.chao){Controles.apertar('pulo');s.pulo=true;pul=60}s.dir=false;if(pul>0){pul-=4;s.pulo=true}else s.pulo=false;}
   else if(j.sobre&&j.sobre.tipo==='Q'&&j.sobre.x<j.sobre.x2-6){J.alvoB=null;s.dir=j.x<j.sobre.x-20;s.esq=j.x>j.sobre.x+20}else{
   const pisoEm=(x)=>Jogo.temChao(x-12,x+12);
   if(!J.chefe&&!J.van){
    // buraco a frente?
    if(j.chao){const b=J.mapa.buracos.find(b=>b.x2>j.x&&b.x1<j.x+400);const sobre=j.sobre;
      const beira=sobre&&sobre.l?sobre.x+sobre.l/2-j.x:(b?b.x1-j.x:999);
      const alvos=J.barras.filter(q=>q.cai<1&&q!==sobre&&q.x-q.l/2>j.x+10&&q.x-q.l/2<j.x+300&&q.y>j.y-150&&q.y<j.y+200).sort((a,b)=>a.x-b.x);
      const naBeira=beira<26;
      if(naBeira&&b){const larg=b.x2-j.x;const direto=larg<215+(j.y<CHAO?40:0);
        if(direto||j.sobre&&larg<250){Controles.apertar('pulo');s.pulo=true;pul=60}
        else{const q=alvos[0];if(q){const v=j.montado?335:290;const subir=j.y-q.y;const tq=(j.montado?850:805)/2100;const tt=tq+Math.sqrt(Math.max(0,2*((j.montado?172:154)-subir)/2100));const al=v*tt;const w=1.25*Math.sqrt(J.fase.dif);const qx=q.tipo==='<'?q.x0+Math.sin((q.t+tt)*w)*66:q.x;const d=qx-j.x;if(d-q.l/2<al-10&&subir<140){Controles.apertar('pulo');s.pulo=true;pul=80;J.alvoB=q;J.alvoI=i}else s.dir=false}else{s.dir=false}}}
      else if(sobre&&sobre.l&&b&&!naBeira){}
      // caixa ou inimigo na frente
      const k=J.caixas.find(k=>k.x>j.x&&k.x-j.x<62&&k.y>j.y-j.a+6&&k.y-k.a<j.y-4);if(k)Controles.apertar('ataque');
      const e=J.inimigos.find(e=>e.estado!=='voa'&&e.tipo!=='patriota'&&Math.abs(e.x-j.x)<(j.montado?230:80)&&(e.x-j.x)*j.dir>0&&Math.abs(e.y-j.y)<70);if(e){Controles.apertar('ataque');if(!j.montado&&Math.abs(e.x-j.x)<70)s.dir=false}
      const t=J.tiros.find(t=>t.mau&&Math.abs(t.x-j.x)<130&&(t.x-j.x)*t.vx<0&&t.y>j.y-90);const m=J.motos.find(m=>m.estado==='vem'&&m.x-j.x<190&&m.x>j.x);if((t||m)&&!(b&&b.x1-j.x<260)){Controles.apertar('pulo');s.pulo=true;pul=60}
      const o=J.caindo.find(o=>(o.estado==='cai'||o.estado==='treme')&&o.x-j.x>-20&&o.x-j.x<90);if(o)s.dir=false;
    }else if(J.alvoB){const q=J.alvoB,dx=q.x-j.x;if(dx<4)s.dir=false;if(dx<-20)s.esq=true;if(j.sobre)J.alvoB=null}
    if(j.chao&&J.alvoB&&i-J.alvoI>30)J.alvoB=null;
   }else if(J.chefe){const c=J.chefe,d=c.x-j.x;s.dir=d>70;s.esq=d<-70;if(Math.abs(d)<130&&i%24===0){j.dir=Math.sign(d)||1;Controles.apertar('ataque')}const on=J.ondas.find(o=>o.tipo==='onda'&&Math.abs(o.x-j.x)<110)||J.tiros.find(t=>t.mau&&t.y>CHAO-60&&Math.abs(t.x-j.x)<120);if(on&&j.chao){Controles.apertar('pulo');s.pulo=true;pul=50}if(j.montado&&Math.abs(d)<240&&i%60===0)Controles.apertar('ataque')}
   if(pul>0){pul-=4;s.pulo=true}else s.pulo=false;
  }}
  Jogo.passo(PASSO);if(i%12===0)Jogo.desenhar(.1);
  if(i%120===0&&J){if(Math.abs(J.j.x-ux)<4)parado++;else parado=0;ux=J.j.x;if(parado>12&&!J.chefe&&!J.fim){const w=onde();ruim[w+':PRESO@'+Math.round((J.j.x-J.mapa.marcos.find(m=>m.nome===w).x)/48)+','+Math.round(J.j.y)]=1;J.j.x+=250;J.j.y=100;J.j.vy=0;parado=0;tent++;if(tent>14)break}}
 }
 return{f,mont,seg:Math.round(i/120),acabou:!!J?.acabou,x:J&&Math.round(J.j.x),fim:J?.mapa.fim,danos,quedas,ruim,moedas:J&&J.moedasPegas+'/'+J.totalMoedas,ms:Math.round(performance.now()-t0),sala:!!J?.sala,chefe:J?.chefe?.vida}},{f,mont,porao});
console.log(JSON.stringify(r),p.erros.slice(0,2));await fim()})()
