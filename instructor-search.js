(function(){
 const normalize=value=>String(value||'').normalize('NFKD').toLowerCase().trim();
 function matches(card,query,city,type){
  const text=normalize(card.text+' '+card.cities+' '+card.types);
  return normalize(query).split(/\s+/).filter(Boolean).every(word=>text.includes(word))&&(!city||card.cities.split('|').includes(city))&&(!type||card.types.split('|').includes(type));
 }
 if(typeof module==='object'&&module.exports){module.exports={matches};return;}
 const form=document.getElementById('directory-filters');if(!form)return;
 const search=document.getElementById('instructor-search'),city=document.getElementById('instructor-city'),type=document.getElementById('instructor-type');
 const count=document.getElementById('directory-count'),empty=document.getElementById('directory-empty');
 const cards=Array.from(document.querySelectorAll('article.spotlight-card'));
 const params=new URLSearchParams(location.search);
 search.value=params.get('q')||'';
 function selectKnown(select,value){if(Array.from(select.options).some(o=>o.value===value))select.value=value;}
 selectKnown(city,params.get('city')||'');selectKnown(type,params.get('type')||'');
 function filter(updateURL){
  let visible=0;
  cards.forEach(card=>{const show=matches({text:card.textContent,cities:card.dataset.cities,types:card.dataset.types},search.value,city.value,type.value);card.hidden=!show;if(show)visible++;});
  count.textContent=visible+' featured instructor'+(visible===1?'':'s')+' found';empty.hidden=visible!==0;
  if(updateURL){const url=new URL(location.href);['q','city','type'].forEach((key,i)=>{const value=[search.value.trim(),city.value,type.value][i];if(value)url.searchParams.set(key,value);else url.searchParams.delete(key);});history.replaceState(null,'',url.pathname+url.search+url.hash);}
 }
 form.hidden=false;
 form.addEventListener('submit',event=>{event.preventDefault();filter(true);});
 form.addEventListener('input',()=>filter(true));form.addEventListener('change',()=>filter(true));
 form.addEventListener('reset',event=>{event.preventDefault();search.value='';city.value='';type.value='';filter(true);});
 filter(false);
})();
