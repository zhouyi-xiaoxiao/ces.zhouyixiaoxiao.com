(function(){
  var $=function(s){return document.querySelector(s)},$$=function(s){return [].slice.call(document.querySelectorAll(s))};
  var chips=$$('.chip'),n=new Date(),p=function(x){return (x<10?'0':'')+x};
  var today=n.getFullYear()+'-'+p(n.getMonth()+1)+'-'+p(n.getDate());
  var first=chips[0].dataset.date,last=chips[chips.length-1].dataset.date,cur=null;
  chips.forEach(function(c){if(c.dataset.date===today){c.classList.add('today');c.querySelector('.wd').textContent='今天'}});
  var start=today<first?chips[0]:today>last?chips[chips.length-1]:chips.filter(function(c){return c.dataset.date<=today}).pop();
  var gap=Math.round((Date.parse(first)-Date.parse(today))/864e5);
  if(gap===1)$('#count').textContent='明天出发';
  else if(gap>1)$('#count').textContent='还有 '+gap+' 天出发';
  else if(today<=last)$('#count').textContent='第 '+(1-gap)+' 天，共 '+chips.length+' 天';

  function show(scroll){
    var h=location.hash.slice(1),day=/^d-\d{4}$/.test(h)&&document.getElementById(h);
    var tab=day||!/^(ces|book|cost)$/.test(h)?'days':h;
    $$('.tab').forEach(function(t){t.classList.toggle('on',t.id===tab)});
    $$('.tabs a').forEach(function(t){t.dataset.tab===tab?t.setAttribute('aria-current','page'):t.removeAttribute('aria-current')});
    if(tab==='days'){
      cur=day?h:cur||start.dataset.day;
      $$('.day').forEach(function(d){d.classList.toggle('on',d.id===cur)});
      chips.forEach(function(c){
        if(c.dataset.day!==cur)return c.removeAttribute('aria-current');
        c.setAttribute('aria-current','date');
        var s=$('#strip');s.scrollLeft=c.offsetLeft-s.offsetLeft-(s.clientWidth-c.offsetWidth)/2;
      });
    }
    if(scroll)window.scrollTo(0,0);
  }
  addEventListener('hashchange',function(){show(true)});

  var KEY='ces2027',saved={};
  try{saved=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
  var boxes=$$('input[data-k]');
  function paint(){
    boxes.forEach(function(b){b.closest('.ck').classList.toggle('done',b.checked)});
    var open=$$('#book input[data-k]').filter(function(b){return !b.checked});
    $('#left').textContent=open.length?'还有 '+open.length+' 件。订好就打勾。':'都办好了。';
    var nx=$('#next');nx.hidden=!open.length;
    if(open.length)nx.querySelector('b').textContent=open[0].closest('.ck').querySelector('label').textContent;
  }
  boxes.forEach(function(b){
    b.checked=!!saved[b.dataset.k];
    b.addEventListener('change',function(){saved[b.dataset.k]=b.checked;try{localStorage.setItem(KEY,JSON.stringify(saved))}catch(e){}paint()});
  });
  paint();
  if('scrollRestoration' in history)history.scrollRestoration='manual';
  show(true);
})();
