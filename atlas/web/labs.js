// The reply contains only named, bounded assumptions and a recomputable outcome.
(async()=>{
 const data=await (await fetch(asiMount+'/explore/paths.json')).json();
 if(data.book!==document.querySelector('[name=book-revision]').content)return;
 for(const form of document.querySelectorAll('[data-lab]')){
   const id=form.dataset.lab,spec=data.controls[id],key='asi.lab.1.'+data.book+'.'+id;
   const $=s=>form.querySelector(s),control=k=>form.elements.namedItem(k);
   const status=s=>$('[role=status]').textContent=s;
   let receipt,previous;
   function reveal(){
     const inputs={};
     for(const [k,,value] of spec.fields)inputs[k]=typeof value==='number'?control(k).valueAsNumber:control(k).value;
     let result,summary;
     if(id==='newcomer'){
       const first=+inputs.number<17?'42':'17';
       result=[inputs.ticket,first].map(t=>t===inputs.cancel?'Rebook':'Keep');
       summary='Booked train '+(inputs.ticket==='42'?inputs.number:'17')+' · '+result[0]+'. Lowest number '+Math.min(17,+inputs.number)+' · '+result[1]+'.';
     }else if(id==='builder'){
       result=(data.payload[inputs.retention]||[]).map(cost=>[cost,cost<=inputs.budget]);
       summary=result.map(([cost,fit],i)=>'Gemma '+(3+i)+' · '+cost+' MiB · '+(fit?'fits':'over budget')).join(' / ')||'Unknown head geometry. No payload estimate.';
     }else if(id==='researcher'){
       const n=data.screen[inputs.menu];
       result=[n,n>=40000,12+Math.ceil(Math.log2(+inputs.lengths))];
       summary='Atlas · '+(n/1e6).toFixed(6)+' at a 0.04 gate · '+(result[1]?'continue':'stop')+'. Separate framing exercise · '+result[2]+' bits.';
     }else summary=result=spec.outcomes[Object.values(inputs)[0]];
     receipt={schema:'lab/1',book:data.book,id,inputs,result};
     $('output').textContent=summary+(previous&&previous!==summary?' Previously saved · '+previous:'');
     $('.because').hidden=false;$('.export').disabled=false;
     return summary;
   }
   form.hidden=false;
   form.onsubmit=e=>{e.preventDefault();reveal();status('Calculation ready. Personal responses stay here.')};
   form.oninput=e=>{
     if(e.target.tagName!=='TEXTAREA'){
       receipt=null;$('.export').disabled=true;$('output').textContent='';$('.because').hidden=true;
     }
     status('Unsaved change.');
   };
   $('.save').onclick=()=>{
     if(!form.reportValidity())return;
     try{
       const values=Object.fromEntries(new FormData(form));
       localStorage.setItem(key,JSON.stringify({values,open:!!receipt}));
       if(receipt)previous=reveal();status('Saved on this device. Reopen this step to resume.');
     }catch{status('Storage unavailable. Copy your reasoning before leaving.')}
   };
   $('.export').onclick=()=>{
     if(!receipt)return;
     const a=document.createElement('a');a.download=id+'.json';
     a.href=URL.createObjectURL(new Blob([JSON.stringify(receipt)]));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500);
   };
   try{
     const state=JSON.parse(localStorage.getItem(key));
     if(state){
       for(const k of ['prediction','transfer',...spec.fields.map(row=>row[0])])control(k).value=state.values[k];
       if(state.open&&form.checkValidity())previous=reveal();
       status('Reopened the saved case.');
     }
   }catch{status('Local recovery unavailable. Use the printed case below.')}
 }
})().catch(()=>{for(const p of document.querySelectorAll('[data-lab]'))p.before('Interactive data unavailable. Use the worked case below.')});
