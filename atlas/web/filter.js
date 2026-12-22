(()=>{
 const form=document.getElementById('evidence-filter');
 const groups=Array.from(document.querySelectorAll('details.reading-group,details[id^="study-"]'));
 const entries=groups.map(group=>[group,group.textContent.toLowerCase()]);
 function update(){
   const q=form.elements.topic.value.trim().toLowerCase(),kind=form.elements.namedItem('type').value;
   let count=0;
   for(const [group,text] of entries){
     const type=group.classList.contains('reading-group')?'reading-group':'studies';
     group.hidden=!!((kind&&kind!==type)||!text.includes(q));
     if(!group.hidden)count++;
   }
   form.querySelector('[role=status]').textContent=count+' matching studies or reading units';
 }
 form.hidden=false;form.oninput=update;form.onsubmit=e=>e.preventDefault();
 form.onreset=()=>setTimeout(update,0);update();
})();
