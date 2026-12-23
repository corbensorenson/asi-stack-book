(()=>{
  const nav=document.querySelector('[data-course][data-lessons]'),done=document.getElementById('course-done');
  if(!nav||!done)return;
  const {course,page,lessons}=nav.dataset,all=lessons.split(' '),guide=!all.includes(page);
  const key='asi.course.'+document.querySelector('[name=book-revision]').content+'.'+course;
  const status=nav.querySelector('.course-state');
  let completed=[],last,temporary=false;
  try{
    const data=JSON.parse(localStorage.getItem(key)||'{}');
    completed=all.filter(x=>data.completed?.includes(x));
    if(all.includes(data.last))last=data.last;
  }catch{temporary=true}
  function show(){
    status.textContent=completed.length+' of '+all.length+' lessons marked complete.'+(temporary?' Progress is temporary.':'');
    done.hidden=guide;
    done.textContent=completed.includes(page)?'Mark incomplete':'Mark lesson complete';
    if(guide&&last){
      const a=document.createElement('a');a.href=last;
      a.textContent='Resume lesson '+(all.indexOf(last)+1);
      status.append(' ',a);
    }
  }
  function keep(){
    last=page;
    try{localStorage.setItem(key,JSON.stringify({last,completed}))}catch{temporary=true}
    show();
  }
  done.onclick=()=>{
    completed=completed.includes(page)?completed.filter(x=>x!==page):[...completed,page];
    keep();status.scrollIntoView({block:'center'});
  };
  if(guide)show();else keep();
})();
