(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var dataEl=$('#coaster-data'),D=dataEl?JSON.parse(dataEl.textContent):[];
var PARKS={};D.forEach(function(c){if(!PARKS[c.ps])PARKS[c.ps]=c.p});
var THRILL={gentle:['Kiddie','Family'],moderate:['Kiddie','Family','Thrill'],max:['Kiddie','Family','Thrill','Extreme']};
var THRILL_LABEL={gentle:'Gentle',moderate:'Moderate',max:'Any thrill'};
function U(c){return c.mu==='cm'?' cm':' in'}
function riderX(c,r){return c.mu==='cm'?r.cm:r.inch}
function heightStatus(c,r){
  if(c.min==null)return 'unk';
  var x=riderX(c,r);
  if(c.mx&&x>c.mx+1e-9)return 'over';
  if(x>=c.min-1e-9)return 'alone';
  if(c.am&&x>=c.am-1e-9)return 'comp';
  return 'no';
}
function thrillOk(c,r){
  if(!c.s||c.s==='None')return true;
  var want=THRILL[r.thrill]||THRILL.max;
  return want.indexOf(c.s)>=0;
}
function li(c,extra){return '<li><a href="'+esc(c.u)+'">'+esc(c.n)+'</a>'+(extra?' <span class="muted">('+extra+')</span>':'')+'</li>'}
function riderLabel(i){return 'Rider '+(i+1)}
function readForm(){
  var unit=$('#fpp-u').value,riders=[],parks=[];
  $$('.fpp-rider').forEach(function(row){
    var h=parseFloat($('.fpp-h',row).value),t=$('.fpp-t',row).value;
    if(!(h>0))return;
    var inch=unit==='cm'?h/2.54:h,cmv=unit==='cm'?h:h*2.54;
    riders.push({h:h,inch:inch,cm:cmv,thrill:t||'moderate'});
  });
  $$('.fpp-p').forEach(function(sel){if(sel.value&&parks.indexOf(sel.value)<0)parks.push(sel.value)});
  return {unit:unit,riders:riders,parks:parks};
}
function encodeState(st){
  var q=new URLSearchParams();
  q.set('p',st.parks.join(','));
  q.set('u',st.unit);
  q.set('h',st.riders.map(function(r){return String(r.h)}).join(','));
  q.set('t',st.riders.map(function(r){return r.thrill}).join(','));
  return q.toString();
}
function applyQuery(){
  var q=new URLSearchParams(location.search);
  if(!q.get('h')&&!q.get('p'))return false;
  var unit=q.get('u')==='cm'?'cm':'in';
  $('#fpp-u').value=unit;
  var hs=(q.get('h')||'').split(',').map(function(x){return parseFloat(x)}).filter(function(x){return x>0});
  var ts=(q.get('t')||'').split(',');
  var ps=(q.get('p')||'').split(',').filter(function(x){return PARKS[x]});
  if(hs.length<2)return false;
  setRiderCount(Math.min(6,Math.max(2,hs.length)));
  $$('.fpp-rider').forEach(function(row,i){
    if(hs[i])$('.fpp-h',row).value=hs[i];
    var t=ts[i];if(t==='gentle'||t==='moderate'||t==='max')$('.fpp-t',row).value=t;
  });
  setParkCount(Math.min(4,Math.max(2,ps.length||2)));
  $$('.fpp-p').forEach(function(sel,i){if(ps[i])sel.value=ps[i]});
  return ps.length>=2;
}
function setRiderCount(n){
  var box=$('#fpp-riders'),unit=$('#fpp-u').value;
  n=Math.max(2,Math.min(6,n));
  while($$('.fpp-rider',box).length<n)box.appendChild(riderRow($$('.fpp-rider',box).length,unit));
  while($$('.fpp-rider',box).length>n)box.removeChild(box.lastChild);
  $$('.fpp-rider',box).forEach(function(row,i){$('strong',row).textContent=riderLabel(i)});
}
function setParkCount(n){
  n=Math.max(2,Math.min(4,n));
  $$('.fpp-park-row').forEach(function(row,i){row.hidden=i>=n;if(i>=n)$('select',row).value=''});
}
function riderRow(i,unit){
  var d=document.createElement('div');d.className='fpp-rider';
  d.innerHTML='<strong>'+riderLabel(i)+'</strong>'
    +'<label>Height <input class="fpp-h" type="number" inputmode="decimal" min="20" max="250" step="0.5" required></label>'
    +'<label>Thrill <select class="fpp-t"><option value="gentle">Gentle</option><option value="moderate" selected>Moderate</option><option value="max">Any thrill</option></select></label>';
  return d;
}
function analysePark(slug,riders){
  var cs=D.filter(function(c){return c.ps===slug});
  var everyone=[],companion=[],split=[],unknown=[],thrillSkip=[];
  var notYet=riders.map(function(){return []});
  cs.forEach(function(c){
    var st=riders.map(function(r){return heightStatus(c,r)});
    if(st.every(function(s){return s==='unk'})){unknown.push(c);return}
    var aloneIdx=[];st.forEach(function(s,i){if(s==='alone')aloneIdx.push(i)});
    var can=st.map(function(s,i){
      if(s==='alone')return true;
      if(s==='comp'&&aloneIdx.some(function(j){return j!==i}))return true;
      return false;
    });
    var heightAll=can.every(Boolean);
    var thrillAll=riders.every(function(r){return thrillOk(c,r)});
    riders.forEach(function(r,i){
      if(st[i]==='no'||st[i]==='over'||(st[i]==='comp'&&!aloneIdx.some(function(j){return j!==i})))notYet[i].push({c:c,st:st[i]});
    });
    if(heightAll&&thrillAll){
      var needsComp=st.some(function(s){return s==='comp'});
      (needsComp?companion:everyone).push({c:c,st:st});
    }else if(heightAll&&!thrillAll){
      thrillSkip.push({c:c,st:st});
    }else if(can.some(Boolean)&&can.some(function(x){return !x})){
      split.push({c:c,st:st,can:can});
    }
  });
  function byMin(a,b){var ca=a.c||a,cb=b.c||b;return ((ca.mu==='cm'?ca.min/2.54:ca.min)||99)-((cb.mu==='cm'?cb.min/2.54:cb.min)||99)}
  everyone.sort(byMin);companion.sort(byMin);split.sort(byMin);thrillSkip.sort(byMin);
  notYet.forEach(function(list){list.sort(byMin)});
  return {slug:slug,name:PARKS[slug]||slug,everyone:everyone,companion:companion,split:split,unknown:unknown,thrillSkip:thrillSkip,notYet:notYet,total:cs.length};
}
function rideBits(c){
  var bits=[];
  if(c.min!=null)bits.push('min '+c.min+U(c));
  if(c.am)bits.push(c.am+' to '+(c.ax||c.min)+U(c)+' with a companion');
  if(c.s&&c.s!=='None')bits.push(c.s.toLowerCase());
  return bits.join(', ');
}
function renderPark(rep,riders){
  var h='<section class="fpp-park" aria-labelledby="pk-'+esc(rep.slug)+'"><h2 id="pk-'+esc(rep.slug)+'"><a href="/parks/'+esc(rep.slug)+'/">'+esc(rep.name)+'</a></h2>';
  h+='<p>'+rep.everyone.length+' coaster'+(rep.everyone.length===1?'':'s')+' the whole group may ride on height and thrill, plus '+rep.companion.length+' that open only with a companion. '+rep.split.length+' ride'+(rep.split.length===1?'':'s')+' split the group.</p>';
  h+='<h3>Rides everyone may be eligible for ('+rep.everyone.length+')</h3>';
  h+=rep.everyone.length?'<ul>'+rep.everyone.map(function(x){return li(x.c,rideBits(x.c))}).join('')+'</ul>':'<p>No verified coaster here fits every rider\'s height and thrill level.</p>';
  h+='<h3>Adult companion rules ('+rep.companion.length+')</h3>';
  if(rep.companion.length){
    h+='<p>These coasters need at least one rider in the companion band, with another rider who meets the ride-alone height. Parks also set who counts as a companion, often an adult or a rider of a minimum age. Check the coaster page.</p><ul>'
      +rep.companion.map(function(x){
        var who=x.st.map(function(s,i){return s==='comp'?riderLabel(i):null}).filter(Boolean).join(', ');
        return li(x.c,rideBits(x.c)+(who?'; companion needed for '+who:''));
      }).join('')+'</ul>';
  }else h+='<p>No verified companion ride here is needed for this group, or none of the shorter riders fall in a companion band.</p>';
  h+='<h3>Per-rider not yet lists</h3>';
  riders.forEach(function(r,i){
    var list=rep.notYet[i];
    h+='<h4>'+riderLabel(i)+' · '+(Math.round(r.inch*10)/10)+' in ('+(Math.round(r.cm*10)/10)+' cm) · '+THRILL_LABEL[r.thrill]+'</h4>';
    h+=list.length?'<ul>'+list.map(function(x){
      var why=x.st==='over'?'over the maximum height':(x.st==='comp'?'needs a companion who can ride':'needs '+(x.c.min!=null?x.c.min+U(x.c):'the park rule'));
      return li(x.c,why);
    }).join('')+'</ul>':'<p>No verified coaster is closed to this rider on height alone.</p>';
  });
  h+='<h3>Split-group checklist ('+rep.split.length+')</h3>';
  if(rep.split.length){
    h+='<p>Use this when some riders can go and others wait. Ride names link to the full profile.</p><ul class="fpp-check">'
      +rep.split.map(function(x){
        var go=x.can.map(function(ok,i){return ok?riderLabel(i):null}).filter(Boolean);
        var wait=x.can.map(function(ok,i){return ok?null:riderLabel(i)}).filter(Boolean);
        return '<li><a href="'+esc(x.c.u)+'">'+esc(x.c.n)+'</a> <span class="muted">('+rideBits(x.c)+')</span><br><span class="fpp-ok">Can ride: '+esc(go.join(', ')||'none')+'</span> · <span class="fpp-wait">Wait: '+esc(wait.join(', ')||'none')+'</span></li>';
      }).join('')+'</ul>';
  }else h+='<p>Every verified coaster here is either open to the whole group or closed to the whole group.</p>';
  if(rep.thrillSkip.length){
    h+='<h3>Tall enough, above a thrill limit ('+rep.thrillSkip.length+')</h3><p>The group meets the height rule, but at least one rider asked for a milder ride.</p><ul>'
      +rep.thrillSkip.map(function(x){return li(x.c,rideBits(x.c))}).join('')+'</ul>';
  }
  if(rep.unknown.length){
    h+='<h3>Height rule not verified ('+rep.unknown.length+')</h3><ul>'+rep.unknown.map(function(c){return li(c)}).join('')+'</ul>';
  }
  return h+'</section>';
}
function render(st){
  var out=$('#fpp-out');
  if(st.riders.length<2){out.innerHTML='<p>Enter at least two rider heights. Do not enter names.</p>';return}
  if(st.parks.length<2||st.parks.length>4){out.innerHTML='<p>Pick two to four different parks.</p>';return}
  var reps=st.parks.map(function(slug){return analysePark(slug,st.riders)});
  reps.sort(function(a,b){return (b.everyone.length+b.companion.length)-(a.everyone.length+a.companion.length)||a.name.localeCompare(b.name)});
  var rows=reps.map(function(rep){
    return '<tr><th scope="row"><a href="/parks/'+esc(rep.slug)+'/">'+esc(rep.name)+'</a></th><td>'+rep.everyone.length+'</td><td>'+rep.companion.length+'</td><td>'+rep.split.length+'</td>'+rep.notYet.map(function(list){return '<td>'+list.length+'</td>'}).join('')+'</tr>';
  }).join('');
  var html='<div class="res" id="fpp-plan"><p class="fpp-warn"><strong>Dated park rules, not a safety guarantee.</strong> Height and companion figures were last verified 10 Nov 2026 from official park pages. Parks measure at the ride, rules change, and staff can refuse a rider. Confirm before you travel.</p>';
  html+='<h2>Group plan</h2><p>'+st.riders.map(function(r,i){return riderLabel(i)+': '+(Math.round((st.unit==='cm'?r.cm:r.inch)*10)/10)+' '+(st.unit==='cm'?'cm':'in')+', '+THRILL_LABEL[r.thrill].toLowerCase()}).join(' · ')+'</p>';
  html+='<div class="tablewrap fpp-sum"><table class="list"><thead><tr><th scope="col">Park</th><th scope="col">Everyone eligible</th><th scope="col">Companion rides</th><th scope="col">Split rides</th>'+st.riders.map(function(_,i){return '<th scope="col">'+riderLabel(i)+' not yet</th>'}).join('')+'</tr></thead><tbody>'+rows+'</tbody></table></div>';
  html+='<p class="note">Parks are ordered by how many verified coasters the whole group may ride, counting companion rides. This is a planning count, not a ranking of the parks.</p>';
  html+=reps.map(function(rep){return renderPark(rep,st.riders)}).join('');
  html+='<p class="note">For one child at one park, use the <a href="/height-checker/">ride height checker</a>. Official figures are also in the <a href="/assets/official-coaster-height-requirements.csv">height CSV</a>.</p></div>';
  out.innerHTML=html;
  var qs=encodeState(st);
  if(history.replaceState)history.replaceState(null,'','/tools/family-park-planner/?'+qs);
  var share=$('#fpp-share');if(share)share.value=location.origin+'/tools/family-park-planner/?'+qs;
}
function fillExample(){
  $('#fpp-u').value='in';
  setRiderCount(2);setParkCount(2);
  var rows=$$('.fpp-rider');
  $('.fpp-h',rows[0]).value=42;$('.fpp-t',rows[0]).value='moderate';
  $('.fpp-h',rows[1]).value=70;$('.fpp-t',rows[1]).value='max';
  var sels=$$('.fpp-p');sels[0].value='magic-kingdom';sels[1].value='islands-of-adventure';
  if(sels[2])sels[2].value='';if(sels[3])sels[3].value='';
}
var form=$('#fpp');if(!form)return;
$('#fpp-add-r').addEventListener('click',function(){setRiderCount($$('.fpp-rider').length+1)});
$('#fpp-add-p').addEventListener('click',function(){setParkCount($$('.fpp-park-row:not([hidden])').length+1)});
$('#fpp-example').addEventListener('click',function(){fillExample();render(readForm())});
$('#fpp-print').addEventListener('click',function(){window.print()});
$('#fpp-copy').addEventListener('click',function(){
  var share=$('#fpp-share'),btn=$('#fpp-copy');
  if(!share||!share.value)return;
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(share.value).then(function(){btn.textContent='Link copied'});
  else{share.select();document.execCommand('copy');btn.textContent='Link copied'}
});
form.addEventListener('submit',function(){render(readForm())});
setRiderCount(2);setParkCount(2);
if(applyQuery())render(readForm());
})();
