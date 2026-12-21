const $=id=>document.getElementById(id),{models:rows,legend}=JSON.parse($('records').textContent),name=r=>r.id.split('/')[1],num=x=>x.toLocaleString('en-US'),by=id=>rows.find(r=>r.id===id),opt=(s,i)=>'<option value="'+i+'">'+s+'</option>';
const colors={G:'#126960',L:'#586c90',D:'#377067',A:'#9b4927',Q:'#803f75',M:'#295c84',S:'#834671',C:'#2c7358',H:'#765324',W:'#536785',E:'#346b63',U:'#84567f',T:'#695789',B:'#924729',F:'#4a6770'};
const groups=[['Same depth',"Qwen/Qwen2-7B","Qwen/Qwen2-57B-A14B",'Identical attention geometry. A bank of feed-forward experts accounts for almost the entire difference in stored weights.'],['Same size class',"Qwen/Qwen3-32B","Qwen/Qwen3-30B-A3B",'Similar reported totals. One uses 64 dense blocks, the other selects eight experts in each of 48 narrower blocks.'],['Qwen → Qwen4',"Qwen/Qwen-7B","Qwen/Qwen4-35B-A3B",'The original 32 blocks all use global attention. Qwen4 interleaves 30 state updates with ten sparse reads.'],['Qwen 35B',"Qwen/Qwen3.5-35B-A3B","Qwen/Qwen4-35B-A3B",'Look at every fourth block. Same dimensions and routing, different access to the past.'],['Gemma 27B',"google/gemma-2-27b","google/gemma-3-27b-pt",'The deeper stack has 13 fewer global layers. Try the cache experiment below.'],['DeepSeek 61',"deepseek-ai/DeepSeek-V3","deepseek-ai/DeepSeek-V4-Pro",'Both have 61 blocks at width 7,168. The size of each expert, the routing pool and the way history is compressed have changed.'],['Reading vs writing',"deepseek-ai/DeepSeek-V4-Flash","deepseek-ai/DeepSeek-V4.1-Flash",'The newer model distinguishes the cost of processing incoming tokens from that of generating outgoing tokens.'],['Looped depth',"ByteDance/Ouro-2.6B","tomg-group-umd/huginn-0125",'Underlined blocks are the reused core. One model repeats its full stack. The other surrounds a small recurrent core with fixed outer blocks.']];
function show(r){
 const entries=[],pair=(a,b)=>entries.push('<dt>'+a+'</dt><dd>'+b+'</dd>'),n=r.blocks,exec=r.applications,head=!r.q_heads?'No attention heads':r.q_heads+' Q'+(r.kv_heads?' / '+r.kv_heads+' KV':'')+(r.head_dim?' · '+r.head_dim+' per head':'');
 const start=r.loop_core===4?2:0;
 let s='<div class="big">'+n+' blocks</div><div class="minor">'+(r.release_date||r.year)+' · '+num(r.width)+' wide · '+r.method+'</div>';
 s+='<div aria-hidden="true" class="strip">'+[...r.pattern].map((a,i)=>'<span class="'+(i>=start&&i<start+r.loop_core?'tied':'')+'" title="Block '+(i+1)+' · '+legend[a]+'" style="--c:'+colors[a]+'">'+a+'</span>').join('')+'</div>';
 s+='<div class="key">'+Object.entries(r.counts).map(([a,k])=>'<div><i style="--c:'+colors[a]+'">'+a+'</i><b>'+k+'</b> '+legend[a]+'</div>').join('')+'</div>';
 pair('Size',r.headline_b?num(r.headline_b)+'B · '+r.basis:'Unassigned');
 if(r.active_b)pair('Active',r.active_b+'B per token');
 if(r.effective_b)pair('Effective',r.effective_b+'B · memory convention');
 if(r.prefill_b)pair('Active',r.prefill_b+'B prefill / '+r.decode_b+'B decode');
 if(r.extra_lookup_b || r.extra_mtp_b)pair('Additional',[r.extra_lookup_b?r.extra_lookup_b+'B '+(r.family==='Qwen'?'n-grams':'Engram'):'',r.extra_mtp_b?r.extra_mtp_b+'B MTP':''].filter(Boolean).join(' · '));
 if(r.attention)pair('Attention',r.attention+(r.kv_shared_layers?' · '+r.kv_shared_layers+' layers reuse KV':''));
 if(r.per_layer_embedding)pair('Layer input',r.per_layer_embedding+' wide per layer');
 if(r.indexer_budget||r.index_topk)pair('Index budget',num(r.indexer_budget||r.index_topk));
 pair('Order', '<code>'+r.pattern+'</code>');
 if(r.moe_blocks)pair('Routing','From block '+r.moe_start+' · '+r.routing+'<meter min="0" max="'+r.pool+'" value="'+r.top_k+'"></meter> '+(100*r.top_k/r.pool).toFixed(2)+'% of pool per token');

 if(r.context_limit)pair('Position limit',num(r.context_limit));
 if(r.streams)pair('Residual streams',r.streams);
 pair('Heads',head+(r.global_dim_override?'<small>Global · '+(r.global_kv_override??r.kv_heads)+' KV × '+r.global_dim_override+'</small>':'')+(r.linear_key_heads?'<small>DeltaNet · '+r.linear_key_heads+' key / '+r.linear_value_heads+' value</small>':'')+(r.latent_rank?'<small>Latent KV rank '+r.latent_rank+'</small>':''));
 if(r.window)pair('Local window',num(r.window)+' tokens');
 if(r.moe_blocks)pair('Experts',r.top_k+' of '+r.pool+' routed · '+r.moe_blocks+' MoE blocks<small>'+num(r.expert_width)+' wide per expert'+(r.shared_count?' · '+r.shared_count+' shared':'')+(r.shared_width?' · shared width '+num(r.shared_width):'')+'</small>');
 else pair('Feed-forward','Dense'+(r.dense_width?' · '+num(r.dense_width)+' wide':''));
 if(r.loop_core)pair('Reused core',r.loop_core+' blocks × '+r.passes+' passes ('+r.execution+')');
 pair('Applications',exec+' · '+(r.execution==='decode'?'main decode path':r.execution==='mean'?'expected':'all passes'));
 if(r.aux_depth)pair('Auxiliary',r.aux_depth+' prediction '+(r.aux_depth===1?'block':'blocks')+' excluded');
 s+='<dl>'+entries.join('')+'</dl><p class="notes">'+r.note+'</p><div class="sources">';
 let links=[[r.config,'Config'],[r.card,'Model card'],[r.evidence.release?.url,'Release'],...r.references.map((u,i)=>[u,'Source '+(i+1)])];
 return s+links.filter(([u])=>u).map(([u,k])=>'<a href="'+u+'">'+k+'</a>').join('')+'</div>';
}
function draw(){
 const a=$('a').value,b=$('b').value,A=by(a),B=by(b);
 $('pa').innerHTML=show(A);$('pb').innerHTML=show(B);
 refreshExchange();
 let which=-1;
 groups.forEach((g,i)=>{const hit=a===g[1]&&b===g[2];$('pair'+i).setAttribute('aria-pressed',hit);if(hit)which=i});
 $('insight').textContent=which>=0?groups[which][3]:(A.blocks===B.blocks?'The two stacks have the same number of distinct blocks. ':'B has '+Math.abs(B.blocks-A.blocks)+' '+(B.blocks<A.blocks?'fewer':'more')+' distinct blocks compared with A. ')+(A.basis!==B.basis?'Size conventions differ. ':'')+'Compare the block mix and the width before drawing a cost conclusion.';
}
for(const id of ['a','b']){$(id).innerHTML=rows.map((r,i)=>opt(name(r),r.id)).join('');$(id).onchange=draw}
$('presets').innerHTML=groups.map(([label],i)=>'<button id="pair'+i+'">'+label+'</button>').join('');
groups.forEach(([,a,b],i)=>{ $('pair'+i).onclick=()=>{$('a').value=a;$('b').value=b;draw()} });$('pair0').click();
const families={'Qwen':'#136c60','Gemma':'#984023','DeepSeek':'#3c5e96','Loop studies':'#7c4180','Controls':'#785621'};
const choices=['All',...Object.keys(families)];
$('families').innerHTML=choices.map((f,i)=>'<button id="fam'+i+'">'+f+'</button>').join('')+'<style>#families button[aria-pressed=true]{color:white;background:#164b49}</style>';
function chart(f){
 activity(f);
 const x=p=>60+Math.log10(p)*238,y=b=>296-2.65*b,tx=(a,b,t,c='#466060',other='')=>'<text x="'+a+'" y="'+b+'" fill="'+c+'" font-family="system-ui" font-size="13" '+other+'>'+t+'</text>';
 let s=tx(20,18,'Unique blocks'),shown=rows.filter(r=>r.headline_b && (f==='All'||r.family===f));
 choices.forEach((v,i)=>$('fam'+i).setAttribute('aria-pressed',f===v));
 for(let l=0;l<=100;l+=20)s+='<path d="M 57 '+y(l)+' h 825" stroke="#d5dbd4"/>'+tx(24,y(l)+4,l);
 for(let p of [1,3,10,30,100,300,1000,2400])s+=tx(x(p),319,p+'B','#466060','text-anchor="middle"');
 for(const r of shown){
   const c=families[r.family],a=x(r.headline_b),b=y(r.blocks);
   s+='<circle cx="'+a+'" cy="'+b+'" stroke-width="2.6" stroke="'+c+'" fill="'+(r.moe_blocks?'#fffef9':c)+'" r="5"><title>'+name(r)+' · '+r.headline_b+'B · '+r.blocks+' blocks</title></circle>';
 }
 const mark=f==='Controls'?[]:f==='All'?["deepseek-ai/deepseek-llm-67b-base","Qwen/Qwen2-57B-A14B","deepseek-ai/DeepSeek-V4-Pro","Qwen/Qwen3.8-2.4T-A95B","tomg-group-umd/huginn-0125"]:f==='Gemma'?["google/gemma-2b","google/gemma-2-27b","google/gemma-3-27b-pt","google/gemma-4-26B-A4B-it"]:f==='DeepSeek'?["deepseek-ai/deepseek-llm-67b-base","deepseek-ai/deepseek-moe-16b-base","deepseek-ai/DeepSeek-V4-Pro","deepseek-ai/DeepSeek-V4.1-Flash"]:f==='Qwen'?["Qwen/Qwen-7B","Qwen/Qwen2-57B-A14B","Qwen/Qwen3-32B","Qwen/Qwen3-235B-A22B","Qwen/Qwen3.8-2.4T-A95B"]:["ByteDance/Ouro-2.6B","tomg-group-umd/huginn-0125"];
 for(const i of mark){
  const r=by(i),a=x(r.headline_b),b=y(r.blocks),right=a>700,txt=name(r).replace('deepseek-llm-','DeepSeek ').replace('-base','');
  s+=tx(a+(right?-9:9),b+(i==="Qwen/Qwen2-57B-A14B"?18:-8),txt,families[r.family],'text-anchor="'+(right?'end':'start')+'" style="paint-order:stroke;stroke:#fffef9;stroke-width:4px"');
 }
 s+=tx(452,342,'Parameter label · logarithmic scale','#466060','text-anchor="middle"');
 $('plot').innerHTML=s;
 $('chartNote').innerHTML=shown.length+' profiles plotted &nbsp; '+Object.entries(families).filter(([k])=>f==='All'||f===k).map(([k,v])=>'<strong style="color:'+v+'">● '+k+'</strong>').join(' &nbsp; ');
}
choices.forEach((f,i)=>$('fam'+i).onclick=()=>chart(f));chart('All');
function cache(){
 const n=+$('tokens').value;
 $('nTokens').textContent=num(n);
 $('kvResult').innerHTML=["google/gemma-2-27b","google/gemma-3-27b-pt"].map(i=>{
   const r=by(i),a=$('evict').checked?Math.min(n,r.window):n,p=r.counts.G*n+r.counts.L*a,m=p*2*r.kv_heads*r.head_dim*2/1048576;
   return '<div class="panel"><b>'+name(r)+'</b><div class="big">'+num(m)+' MiB</div><div class="bar"><b style="width:'+100*m/3968+'%;background:'+(m>1280?'#ab4324':'#087269')+'"></b></div>'+num(Math.abs(1280-m))+' MiB '+(m>1280?'over the allowance':'remaining')+'<div class="minor">'+r.counts.G+' × '+num(n)+' + '+r.counts.L+' × '+num(a)+' = '+num(p)+' retained positions</div></div>';
 }).join('');
}
$('tokens').oninput=cache;$('evict').onchange=cache;cache();
for(const i of ["ByteDance/Ouro-2.6B","tomg-group-umd/huginn-0125"]){
 const r=by(i),id='loops'+r.loop_core,base=r.blocks-r.loop_core;
 $('loopResult').insertAdjacentHTML('beforeend','<div class="panel"><label for="'+id+'">'+name(r)+' · '+r.blocks+' unique blocks</label><div class="values" id="calc'+r.loop_core+'" aria-live="polite"></div><input type="range" aria-label="'+name(r)+' core passes" id="'+id+'" min="1" max="'+(i==="ByteDance/Ouro-2.6B"?4:64)+'" value="'+r.passes+'"><div class="minor">'+(i==="ByteDance/Ouro-2.6B"?'Four configured passes':'32 passes at the configured mean')+'</div></div>');
 const refresh=()=>{$('calc'+r.loop_core).textContent=(base?'2 + ':'')+r.loop_core+' × '+$(id).value+(base?' + 2':'')+' = '+(base+r.loop_core*$(id).value)+' applications'};
 $(id).oninput=refresh;refresh();
}
const timeline=[...rows].sort((a,b)=>a.year-b.year||
 (a.release_date||'9999').localeCompare(b.release_date||'9999'));
let year="";
function index(){
 const term=$('search').value.toLowerCase().trim(),f=$('route').value;
 let n=0;
 $('allrows').innerHTML=timeline.map((r,i)=>{
 if((year&&r.year!==year)||!(r.id+' '+r.family).toLowerCase().includes(term)||(f==='moe'&&!r.pool)||(f==='dense'&&r.pool)||(f==='loops'&&!r.loop_core)||(f==='mixed'&&Object.keys(r.counts).length<2))return '';
 n++;
 return '<tr>'+[name(r),r.release_date||r.year,r.headline_b??'—',r.basis,r.prefill_b?r.prefill_b+' / '+r.decode_b:r.active_b??'—',r.blocks,num(r.width),r.pool?r.top_k+' / '+r.pool:'—','<div class="flex">'+['a','b'].map(k=>'<button data-id="'+r.id+'" data-side="'+k+'" aria-label="Load '+name(r)+' as '+k.toUpperCase()+'">'+k.toUpperCase()+'</button>').join('')+'</div>'].map(v=>'<td>'+v+'</td>').join('')+'</tr>';
 }).join('');
 $('nrows').textContent=n+' of '+rows.length;
}
$('search').oninput=index;$('route').onchange=index;
$('allrows').onclick=e=>{const {id,side}=e.target.dataset;if(side){$(side).value=id;draw();$('compare').scrollIntoView();$(side).focus({preventScroll:true})}};index();

// The exported object uses exact IDs and a small, recomputable set of assumptions.
function comparison(pair,tokens,retention){
 if(!Array.isArray(pair)||pair.length!==2||!pair.every(by)||
     !Number.isInteger(tokens)||tokens<1||tokens>1048576||!['bounded','full'].includes(retention))throw Error('inputs');
 function one(id){
   const r=by(id);
   let kv_bytes=null;
   if(/^[GL]+$/.test(r.pattern)&&!r.kv_shared_layers&&!r.loop_core&&!r.global_dim_override&&
       !r.attention_k_eq_v&&(!r.context_limit||tokens<=r.context_limit)){
     const slots=(r.counts.G||0)*tokens+(r.counts.L||0)*(retention==='bounded'?Math.min(tokens,r.window):tokens);
     kv_bytes=slots*4*r.head_dim*r.kv_heads;
   }
   function matrices(active){
     if(!['Qwen/Qwen2-7B','Qwen/Qwen2-57B-A14B'].includes(id))return null;
     return 3*r.blocks*r.width*(r.dense_width||r.shared_width+r.expert_width*(active?r.top_k:r.pool));
   }
   return {id,revision:r.revision,blocks:r.blocks,pattern:r.pattern,applications:r.applications,
     execution:r.execution,kv_bytes,ffn_stored:matrices(false),ffn_selected:matrices(true),
     evidence:[r.config,r.card,...r.references].filter(Boolean),
     unavailable:r.evidence.unresolved.concat(kv_bytes===null?['plain KV formula']:[])};
 }
 const difference={};
 for(const k of ['blocks','width','pattern','pool','top_k','kv_heads','head_dim','applications','headline_b','basis','active_b','prefill_b','decode_b']){
   const [x,y]=pair.map(id=>by(id)[k]);
   if(x!==y)difference[k]=[x,y];
 }
 return {formula:'architecture/1',snapshot:JSON.parse($('records').textContent).as_of,pair,tokens,retention,
   bytes_per_element:2,sequences:1,rows:pair.map(one),difference,
   unsupported:'Throughput and quality need matched workload, hardware, runtime and independent grades.'};
}
function selected(){
 return comparison([$('a').value,$('b').value],Number($('tokens').value),$('evict').checked?'bounded':'full');
}
function refreshExchange(){
 const c=selected();
 const p=new URLSearchParams({v:'1',a:c.pair[0],b:c.pair[1],tokens:c.tokens,retention:c.retention});
 $('share').href='?'+p+'#compare';
 $('message').textContent='';
 $('result').textContent='One BF16 sequence · '+num(c.tokens)+' tokens · '+c.retention+' retention. A / B — '+
   c.rows.map(r=>r.kv_bytes===null?'plain KV estimate unavailable':num(r.kv_bytes/1048576)+' MiB').join(' / ')+
   '. Fields changed — '+(Object.keys(c.difference).join(', ')||'none in this comparison')+'. '+c.unsupported;
}
function activity(family){
 const x=p=>70+Math.log10(p)*231,y=p=>253-Math.log10(p)*106;
 let s='<g font-size="13" font-family="system-ui" fill="#253b38"><text x="15" y="20">Active B</text>';
 for(const t of [1,10,100])s+='<text x="22" y="'+y(t)+'">'+t+'</text><path stroke="#cad6d0" d="M55 '+y(t)+'h840"/>';
 for(const t of [1,10,100,1000,2400])s+='<text x="'+x(t)+'" y="276">'+t+'B</text>';
 for(const r of rows.filter(r=>r.active_b&&r.headline_b&&(family==='All'||family===r.family))){
   s+='<circle cx="'+x(r.headline_b)+'" cy="'+y(r.active_b)+'" r="5" fill="'+families[r.family]+'"><title>'+name(r)+' · '+r.active_b+'B</title></circle>';
 }
 $('active').innerHTML=s+'<text x="400" y="296">Stored label · billions</text></g>';
}
function restore(c){
 if(c.tokens<512||c.tokens>8192||c.tokens%512)throw Error('outside slider range');
 $('a').value=c.pair[0];$('b').value=c.pair[1];
 $('tokens').value=c.tokens;$('evict').checked=c.retention==='bounded';
 draw();cache();
}
$('tokens').addEventListener('input',refreshExchange);
$('evict').addEventListener('change',refreshExchange);
$('export').onclick=()=>{
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify(selected(),null,2)],{type:'application/json'}));
 a.download='comparison.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
function sorted(o){
 return o&&typeof o==='object'?(Array.isArray(o)?o.map(sorted):
    Object.fromEntries(Object.keys(o).sort().map(k=>[k,sorted(o[k])]))):o;
}
$('import').onchange=async e=>{
 const file=e.target.files[0];
 if(!file)return;
 try{
   if(file.size>64000)throw Error('size');
   const obj=JSON.parse(await file.text());
   const c=comparison(obj.pair,obj.tokens,obj.retention);
   if(JSON.stringify(sorted(obj))!==JSON.stringify(sorted(c)))throw Error('changed');
   restore(c);$('message').textContent='Verified both profiles and the calculation.';
 }catch{$('message').textContent='Rejected. Check IDs, revisions, values and the 512–8,192 token slider steps.'}
 e.target.value='';
};
for(const y of ['',...new Set(rows.map(r=>r.year).sort())]){
 const b=document.createElement('button');
 b.textContent=y||'All years';
 b.onclick=()=>{
   year=y;
   for(const el of $('years').children)el.setAttribute('aria-pressed',el===b);
   index();
 };
 $('years').append(b);
}
const params=new URLSearchParams(location.search);
if(params.size){
 try{
   if(params.size!==5||params.get('v')!=='1')throw Error();
   restore(comparison([params.get('a'),params.get('b')],Number(params.get('tokens')),params.get('retention')));
 }catch{$('message').textContent='Unsupported comparison link. Showing the starting pair.'}
}
