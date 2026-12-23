(() => {
  'use strict';
  const get=id=>document.getElementById('tool-'+id);
  const revision=document.querySelector('[name=book-revision]').content;
  const form=get('form'), operation=get('name'), input=get('input'), status=get('status');
  const output=get('result'), follow=get('follow');
  const comparison={revision,first:'google/gemma-3-12b-pt',second:'google/gemma-4-12B-it',tokens:8192,retention:'bounded'};
  const examples={
    search:{query:'asi-is-a-stack-not-a-model#core-claim'},
    passage:{revision,id:'asi-is-a-stack-not-a-model#core-claim'},
    inspect_claim:{revision,id:'governed-usefulness.held-out-local-policy-effect'},
    trace_correction:{revision},
    compare_checkpoints:comparison,
    prepare_replay:{revision,id:'scifact-release-replay.zip'}
  };
  const packet=(name,args)=>({jsonrpc:'2.0',id:1,method:'tools/call',params:{name,arguments:args}});
  const read=async path=>{
    const response=await fetch(asiMount+'/'+path,{redirect:'error'});
    if(!response.ok)throw Error('Missing file');
    return response.arrayBuffer();
  };
  if(typeof rpc!=='function'||trustedEdition.book!==revision||
      trustedEdition.frontend!==document.querySelector('[name=atlas-build]').content)return;
  for(const {name} of descriptions)operation.add(new Option(name.replaceAll('_',' '),name));
  let pending=0, last;
  function reset(){
    pending++;
    status.textContent='';output.hidden=true;output.textContent='';follow.hidden=true;
    get('rpc').textContent='';
  }
  function request(){
    const value=packet(operation.value,JSON.parse(input.value));
    get('rpc').textContent=JSON.stringify(value,null,2);
    return value;
  }
  async function load(scenario){
    reset();
    const id=pending, name=operation.value;
    input.value='';
    get('help').textContent=descriptions.find(d=>d.name===name).description;
    let args=examples[name];
    try{
      if(name==='validate_result'){
        if(!scenario){
          const result=await research('compare_checkpoints',comparison,revision,read);
          scenario=result.record;
        }
        args={revision,scenario};
      }
      if(id!==pending)return;
      input.value=JSON.stringify(args,null,2);
      request();
    }catch{if(id===pending)status.textContent='Example unavailable. Check the edition and reload.'}
  }
  input.oninput=()=>{reset();try{request()}catch{status.textContent='Enter valid JSON.'}};
  form.onsubmit=async e=>{
    e.preventDefault();reset();
    const id=pending;
    status.textContent='Checking this edition…';
    try{
      const value=request();
      const {result}=await rpc(value,revision,read);
      if(id!==pending)return;
      const text=result.content[0].text;
      if(result.isError){status.textContent='Rejected · '+text;return}
      last=JSON.parse(text);
      output.textContent=JSON.stringify(last,null,2);output.hidden=false;
      status.textContent='Completed locally · '+last.revision.slice(0,9);
      follow.hidden=operation.value!=='compare_checkpoints';
    }catch{if(id===pending)status.textContent='Could not read the request. Check the JSON or reload this edition.'}
  };
  operation.onchange=get('reset').onclick=()=>load();
  follow.onclick=()=>{operation.value='validate_result';load(last.record);input.focus()};
  get('fallback').hidden=true;form.hidden=false;load();
})();
