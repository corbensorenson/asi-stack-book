(() => {
  "use strict";
  const revision = document.querySelector('meta[name="book-revision"]')?.content;
  async function legacy() {
    if (!/^#(read|map|compare|home)(\/|$)/.test(location.hash)) return;
    const [mode,...args] = location.hash.slice(1).split('/');
    try {
      const data = await (await fetch('/explore/data/legacy.json')).json();
      const demand = ok => {if (!ok) throw Error('Invalid saved location')};
      const number = (n,max,min=0) => {
        demand(/^\d+$/.test(n) && +n>=min && +n<=max);
        return +n;
      };
      let url = '/explore/';
      if (mode==='read'||mode==='map') {
        demand(args.length<=(mode==='map'?1:2));
        const unit = data.units[number(args[0]??1,26,1)];
        url = mode==='map'?'/explore/map/#'+unit.id:'/'+unit.path+(args.length===2?'#'+unit.anchors[number(args[1],unit.anchors.length-1)]:'');
      } else if (mode==='compare') {
        demand(args.length===0 || (args.length>=2 && args.length<=6));
        const [a,b] = [args[0]??27,args[1]??33].map(x=>data.models[number(x,data.models.length-1)]);
        const retention=args[3]??'bounded';
        demand(a!==b && ['bounded','full'].includes(retention));
        const params=new URLSearchParams({v:2,a,b,tokens:number(args[2]??8192,1048576,1),retention});
        [a,b].forEach((id,i)=>{
          const k=data.loops[id]?.[0], x=args[i+4];
          if (x!==undefined) {
            if (k) params.set('passes'+k,number(x,k===48?4:64,1));
            else demand(x==='0');
          }
        });
        url='/architecture/?'+params+'#compare';
      } else demand(args.length===0);
      location.replace(url);
    } catch {
      const banner=document.createElement('div');
      banner.setAttribute('role','alert');
      banner.innerHTML='Could not restore this link. Check the original numbers and limits. <a href="/explore/">Open the guide</a> or <button>Retry</button>';
      banner.querySelector('button').onclick=()=>location.reload();
      document.body.prepend(banner);
    }
  }
  if (['/','/index.html','/explore/','/explore/index.html'].includes(location.pathname)) {
    addEventListener('hashchange',legacy);
    legacy();
  }
})();
(() => {
  const bar=document.getElementById('atlas-bar')||document.querySelector('header .actions');
  if(!bar)return;
  const theme=document.createElement('button');
  const apply=dark=>{theme.textContent=dark?'Light':'Dark';document.body.classList.toggle('atlas-night',dark);document.documentElement.dataset.theme=dark?'dark':'light'};
  let dark=false;try{dark=localStorage.getItem('atlas.theme')==='dark'}catch{}
  apply(dark);bar.append(theme);
  theme.onclick=()=>{dark=!dark;apply(dark);try{localStorage.setItem('atlas.theme',dark?'dark':'light')}catch{}};
  const prev=document.referrer;
  if(prev && new URL(prev).origin===location.origin && new URL(prev).pathname!==location.pathname){
    const a=document.createElement('a');a.textContent='Return to passage';a.href=prev;
    a.onclick=e=>{if(history.length>1){e.preventDefault();history.back()}};bar.append(a);
  }
})();
if(document.getElementById('all-tokens')){
  const el=document.getElementById('all-tokens'),launch=document.getElementById('launch');
  el.onchange=()=>{
    document.getElementById('bill').textContent=el.checked?'3,072 and 2,688 MiB · neither fits':'832 and 448 MiB · only Gemma 4 fits';
    const u=new URL(launch.href);u.searchParams.set('retention',el.checked?'full':'bounded');launch.href=u.href;
  };el.onchange();
}
