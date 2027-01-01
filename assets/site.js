(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
/* sign-up */
$$('.signup-form').forEach(function(f){f.addEventListener('submit',function(e){if(!window.fetch)return;e.preventDefault();var st=$('.form-status',f),b=$('button',f);b.disabled=true;
var d={email:f.email.value,consent:f.consent.checked?'yes':'',company:f.company.value};
fetch(f.action,{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify(d)}).then(function(r){return r.json()}).then(function(j){st.hidden=false;st.className='form-status '+(j.ok?'ok':'err');st.textContent=j.message||(j.ok?'Thanks!':'Sorry, something went wrong.');if(j.ok)f.reset();b.disabled=false})
.catch(function(){st.hidden=false;st.className='form-status err';st.textContent='Sorry, the sign-up could not be sent. Please try again later.';b.disabled=false})})});
if(/[?&]error=1/.test(location.search)&&$('#nl-msg'))$('#nl-msg').textContent='Sorry, that sign-up did not go through. Please go back and try again.';
/* contact */
var cf=$('#contact-form'),cs=$('#contact-status');if(cf&&cs){function show(t,ok){cs.textContent=t;cs.hidden=false;cs.className='form-status '+(ok?'ok':'err')}
if(/[?&]sent=1/.test(location.search)){cf.hidden=true;show('Thank you. Your message has been sent and we will reply to the email address you gave.',true)}
cf.addEventListener('submit',function(e){if(!window.fetch||!window.FormData)return;e.preventDefault();var b=$('button',cf);b.disabled=true;var d=new FormData(cf);d.delete('_next');
fetch(cf.action.replace('formsubmit.co/','formsubmit.co/ajax/'),{method:'POST',body:d,headers:{'Accept':'application/json'}}).then(function(r){return r.json()}).then(function(j){if(j&&(j.success===true||j.success==='true')){cf.reset();cf.hidden=true;show('Thank you. Your message has been sent and we will reply to the email address you gave.',true)}else{throw 0}})
.catch(function(){b.disabled=false;show('Sorry, the message could not be sent. Please try again in a moment.',false)})})}
/* sortable tables */
$$('table.sortable').forEach(function(t){$$('thead th',t).forEach(function(th,i){th.tabIndex=0;th.setAttribute('aria-sort','none');function go(){var rows=$$('tbody tr',t),asc=th.getAttribute('aria-sort')!=='ascending';
rows.sort(function(a,b){var x=a.children[i],y=b.children[i],vx=x.getAttribute('data-v'),vy=y.getAttribute('data-v');if(vx!==null&&vy!==null){return (parseFloat(vx)-parseFloat(vy))*(asc?1:-1)}return x.textContent.localeCompare(y.textContent)*(asc?1:-1)});
$$('thead th',t).forEach(function(h){h.setAttribute('aria-sort','none')});th.setAttribute('aria-sort',asc?'ascending':'descending');rows.forEach(function(r){t.tBodies[0].appendChild(r)})}
th.addEventListener('click',go);th.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}})})});
/* maps */
function initMaps(){if(!window.L)return;$$('.map').forEach(function(el){var dEl=document.getElementById(el.id+'-data');if(!dEl)return;var pts=JSON.parse(dEl.textContent);if(!pts.length){el.hidden=true;return}
var m=L.map(el,{scrollWheelZoom:false});L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(m);
var col={Kiddie:'#1b7a3a',Family:'#1b7a3a',Thrill:'#c06a00',Extreme:'#b3001b'},layer=L.featureGroup().addTo(m),all=[];
pts.forEach(function(p){var mk=L.circleMarker([p.lat,p.lon],{radius:8,color:'#14213d',weight:2,fillColor:col[p.s]||'#14213d',fillOpacity:.9});mk.bindPopup('<strong><a href="'+p.u+'">'+esc(p.n)+'</a></strong><br>'+esc(p.p)+'<br>'+(p.h?('Min height '+p.h):'Height rule: check park')+(p.s?'<br>'+esc(p.s):''));mk.bindTooltip(p.n);mk._park=p.p;mk.addTo(layer);all.push(mk)});
if(pts.length===1)m.setView([pts[0].lat,pts[0].lon],17);else m.fitBounds(layer.getBounds(),{padding:[30,30]});
var f=document.querySelector('select[data-map="'+el.id+'"]');if(f)f.addEventListener('change',function(){layer.clearLayers();all.forEach(function(mk){if(!f.value||mk._park===f.value)mk.addTo(layer)});if(layer.getLayers().length)m.fitBounds(layer.getBounds(),{padding:[30,30],maxZoom:17})})})}
if(document.readyState==='complete')initMaps();else window.addEventListener('load',initMaps);
var dataEl=$('#coaster-data'),D=dataEl?JSON.parse(dataEl.textContent):[];
function U(c){return c.mu==='cm'?' cm':' in'}
function li(c,extra){return '<li><a href="'+c.u+'">'+esc(c.n)+'</a> <span class="muted">('+esc(c.p)+(extra?', '+extra:'')+')</span></li>'}
/* height checker — rule match only; fail closed on unknown; never permission/safety */
var hc=$('#hc');if(hc){hc.addEventListener('submit',function(){var v=parseFloat($('#hc-h').value),u=$('#hc-u').value,pk=$('#hc-p').value,out=$('#hc-out');if(!(v>0)){out.innerHTML='<p>Please enter a height.</p>';return}
var inch=u==='cm'?v/2.54:v,cmv=u==='cm'?v:v*2.54,cs=D.filter(function(c){return !pk||c.ps===pk}),ok=[],comp=[],no=[],over=[],unk=[];
cs.forEach(function(c){if(c.min==null&&c.am==null&&c.mx==null){unk.push(c);return}
if(c.min==null){unk.push(c);return}
var x=c.mu==='cm'?cmv:inch;
if(c.mx!=null&&x>c.mx+1e-9){over.push(c);return}
if(x>=c.min-1e-9)ok.push(c);
else if(c.am!=null&&x>=c.am-1e-9&&(c.ax==null||x<=c.ax+1e-9))comp.push(c);
else no.push(c)});
var r='<div class="res"><p><strong>Compared at '+(Math.round(inch*10)/10)+' in ('+(Math.round(cmv*10)/10)+' cm):</strong> results are published-rule matches only, not permission or safety to ride.</p>';
r+='<h3>Matches published ride-alone height rule ('+ok.length+')</h3><ul>'+ok.map(function(c){return li(c,'published min '+c.min+U(c))}).join('')+'</ul>';
if(comp.length)r+='<h3>Matches published companion-range rule ('+comp.length+')</h3><ul>'+comp.map(function(c){return li(c,'published '+c.am+' to '+c.ax+U(c)+' with a companion')}).join('')+'</ul>';
r+='<h3>Below published ride-alone minimum ('+no.length+')</h3><ul>'+no.sort(function(a,b){return (a.mu==='cm'?a.min/2.54:a.min)-(b.mu==='cm'?b.min/2.54:b.min)}).map(function(c){return li(c,'published min '+c.min+U(c)+'; '+(Math.ceil((c.min-(c.mu==='cm'?cmv:inch))*10)/10)+U(c)+' below')}).join('')+'</ul>';
if(over.length)r+='<h3>Above published maximum height rule ('+over.length+')</h3><ul>'+over.map(function(c){return li(c,'published max '+c.mx+U(c))}).join('')+'</ul>';
if(unk.length)r+='<h3>Not classified — no verified published rule (fail closed) ('+unk.length+')</h3><ul>'+unk.map(function(c){return li(c,'unpublished / unverified')}).join('')+'</ul><p class="note">We do not infer a match when the park rule is missing or unverified.</p>';
out.innerHTML=r+'<p class="note">This tool only compares your input to published park height rules Coaster Map has verified. It does not say whether anyone may ride, is safe to ride, or will be admitted. Parks measure at the entrance and can change or refuse for any reason.</p></div>'})}
/* quiz — disabled while LEGAL_HOLD_RCDB (intensity/stats held) */
var qz=$('#qz');if(qz){qz.addEventListener('submit',function(){var out=$('#qz-out');out.innerHTML='<div class="res"><p>Quiz matching that used RCDB intensity/stats is on legal hold. Use the <a href="/height-checker/">height checker</a> for published rule matches only.</p></div>'})}
/* trivia — disabled while LEGAL_HOLD_RCDB */
var tg=$('#tg');if(tg){var q=$('#tg-q'),w=$('#tg-btns'),msg=$('#tg-msg');if(q)q.textContent='Trivia on hold';if(w)w.innerHTML='';if(msg)msg.innerHTML='RCDB structure-height trivia is withheld under the legal hold.';}
})();
