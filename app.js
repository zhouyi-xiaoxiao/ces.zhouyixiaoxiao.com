(function(){
  var $=function(s){return document.querySelector(s)},$$=function(s){return [].slice.call(document.querySelectorAll(s))};
  var p=function(x){return (x<10?'0':'')+x},W='日一二三四五六';
  var chips=$$('.chip'),rows=$$('.tl li[data-end]'),first=chips[0].dataset.date,last=chips[chips.length-1].dataset.date;
  var today='',cur=null;
  chips.forEach(function(c){c.dataset.wd=c.querySelector('.wd').textContent});

  // Calendar date and clock at a UTC offset (hours)
  function at(ms,off){
    var d=new Date(ms+off*36e5);
    return {date:d.getUTCFullYear()+'-'+p(d.getUTCMonth()+1)+'-'+p(d.getUTCDate()),hm:p(d.getUTCHours())+':'+p(d.getUTCMinutes())};
  }
  function phone(ms){return -new Date(ms).getTimezoneOffset()/60}
  function days(a,b){return Math.round((Date.parse(b)-Date.parse(a))/864e5)}

  // Runs at load, every half minute and when the page comes back to the front
  function tick(){
    var now=Date.now(),d=at(now,phone(now)).date;
    if(d!==today){
      var woke=today!=='';
      today=d;
      chips.forEach(function(c){var t=c.dataset.date===d;c.classList.toggle('today',t);c.querySelector('.wd').textContent=t?'今天':c.dataset.wd});
      var gap=days(d,first);
      $('#count').textContent=gap===1?'明天出发':gap>1?'还有 '+gap+' 天出发':d<=last?'第 '+(1-gap)+' 天，共 '+chips.length+' 天':'已经结束';
      // Left open overnight: move on to the new day
      if(woke)paint();
      if(woke&&!/^#(ces|book|cost)$/.test(location.hash)){if(location.hash)history.replaceState(null,'',location.pathname);show(true)}
    }
    var nx=null,on=null;
    rows.forEach(function(r){
      var past=r.dataset.end*1000<=now;
      r.classList.toggle('past',past);r.classList.remove('now');
      if(past&&(!on||+r.dataset.end>=+on.dataset.end))on=r;
      if(!past&&(!nx||+r.dataset.end<+nx.dataset.end))nx=r;
    });
    // The row that started last is still going on until the next one that day
    if(on&&nx&&on.closest('.day')===nx.closest('.day'))on.classList.remove('past');
    $('#up').hidden=!nx;
    if(!nx)return;
    nx.classList.add('now');
    var art=nx.closest('.day'),off=+nx.dataset.off,end=nx.dataset.end*1000,tm=nx.querySelector('.tm').textContent;
    var date=$('.chip[data-day="'+art.id+'"]').dataset.date,g=days(at(now,off).date,date),mine=phone(end);
    $('#up').className='up '+art.className.replace(/\bday\b|\bon\b/g,'').trim();
    $('#up-tm').textContent=tm;
    $('#up-h').innerHTML=nx.querySelector('h3').innerHTML;
    $('#up-go').href='#'+art.id;
    var exact=/\d\d:\d\d/.test(tm);
    // Today and tomorrow only when the phone and the place agree on the date; the phone's clock carries its date when that differs
    var same=at(now,off).date===today,pe=at(end,mine),md=function(s){return (+s.slice(5,7))+' 月 '+(+s.slice(8))+' 日'};
    $('#up-z').textContent=(same&&g===0?'今天':same&&g===1?'明天':md(date))+'，'+nx.dataset.zone+'时间'+(exact&&mine!==off?'（手机上是 '+(pe.date!==date?md(pe.date)+' ':'')+pe.hm+'）':'');
    var m=Math.ceil((end-now)/6e4),h=Math.floor(m/60);
    $('#left-time').textContent=!exact||/^到/.test(tm)?'':h>=48?'还有 '+Math.floor(h/24)+' 天':'还有 '+(h?h+' 小时 ':'')+(m%60)+' 分';
    var l=nx.querySelector('.links'),html=l?l.innerHTML:'';
    if($('#up-l').dataset.h!==html){$('#up-l').innerHTML=html;$('#up-l').dataset.h=html}
    $('#up-l').hidden=!html;
  }

  function start(){
    var c=today<first?chips[0]:today>last?chips[chips.length-1]:chips.filter(function(c){return c.dataset.date<=today}).pop();
    return c.dataset.day;
  }
  function show(scroll){
    var h=location.hash.slice(1),day=/^d-\d{4}$/.test(h)&&document.getElementById(h);
    var tab=day||!/^(ces|book|cost)$/.test(h)?'days':h;
    $$('.tab').forEach(function(t){t.classList.toggle('on',t.id===tab)});
    $$('.tabs a').forEach(function(t){t.dataset.tab===tab?t.setAttribute('aria-current','page'):t.removeAttribute('aria-current')});
    if(tab==='days'){
      // The first tab always means today; a day link means that day
      cur=day?h:start();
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

  // Swipe the day left or right; the screen edges belong to the browser
  var x0=null,y0=0;
  $('.daylist').addEventListener('touchstart',function(e){var t=e.touches[0];x0=e.touches.length===1&&t.clientX>30&&t.clientX<innerWidth-30?t.clientX:null;y0=t.clientY},{passive:true});
  $('.daylist').addEventListener('touchend',function(e){
    if(x0===null)return;
    var t=e.changedTouches[0],dx=t.clientX-x0,dy=t.clientY-y0;x0=null;
    if(Math.abs(dx)<70||Math.abs(dy)>50)return;
    var i=chips.findIndex(function(c){return c.dataset.day===cur})+(dx<0?1:-1);
    if(chips[i])location.hash=chips[i].dataset.day;
  },{passive:true});

  var KEY='ces2027',saved={};
  try{saved=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
  var boxes=$$('input[data-k]');
  function paint(){
    boxes.forEach(function(b){b.closest('.ck').classList.toggle('done',b.checked)});
    $$('.st').forEach(function(s){var b=document.getElementById('k-'+s.dataset.for),y=!!(b&&b.checked);s.classList.toggle('y',y);s.textContent=y?'已报名':'要报名'});
    var open=$$('#book input[data-k]').filter(function(b){return !b.checked&&!(b.dataset.due<today)});
    $('#left').textContent=open.length?'还有 '+open.length+' 件。订好就打勾。':'都办好了。';
    var nx=$('#next');nx.hidden=!open.length;
    if(open.length)nx.querySelector('b').textContent=open[0].closest('.ck').querySelector('label').textContent;
  }
  boxes.forEach(function(b){
    b.checked=!!saved[b.dataset.k];
    b.addEventListener('change',function(){saved[b.dataset.k]=b.checked;try{localStorage.setItem(KEY,JSON.stringify(saved))}catch(e){}paint();tick()});
  });

  // Offline copy
  var stored=!!(navigator.serviceWorker&&navigator.serviceWorker.controller);
  function net(){
    var n=$('#net'),off=navigator.onLine===false;
    n.classList.toggle('off',off);
    n.textContent=off?'现在没网，这是手机里存的版本。':stored?'已存在这台手机上，没网也能打开。':'';
  }
  addEventListener('online',net);addEventListener('offline',net);
  try{
    if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').then(function(){return navigator.serviceWorker.ready}).then(function(){stored=true;net()}).catch(function(){});
  }catch(e){}

  if('scrollRestoration' in history)history.scrollRestoration='manual';
  tick();paint();net();show(true);
  setInterval(tick,3e4);
  document.addEventListener('visibilitychange',function(){if(!document.hidden)tick()});
  addEventListener('pageshow',tick);
})();
