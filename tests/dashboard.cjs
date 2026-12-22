const fs=require('fs'),vm=require('vm'),assert=require('assert');
const base='.';
let ids={},sections=[],timers=new Map(),seq=0,xhrs=[];
class Element {
 constructor(id){this.id=id;this.style={};this.listeners={};this.value='50';this.min='10';this.max='100';this.clientWidth=600;this.offsetHeight=48;this.rect={left:100,right:700,top:400,bottom:460};this.textContent='';this.className='';this.children=[];this.queries={};}
 set innerHTML(s){this.html=s;if(s.indexOf('light-heading')>=0){this.spans=Array.from({length:6},()=>new Element());this.buttons=[new Element()];this.inputs=[new Element()];this.inputs[0].rect={left:100,right:700,top:400+sections.length*200,bottom:460+sections.length*200};sections.push(this);}}
 get innerHTML(){return this.html;}
 appendChild(e){this.children.push(e);}
 setAttribute(){}
 addEventListener(n,f){(this.listeners[n]||(this.listeners[n]=[])).push(f);}
 querySelector(n){return this.queries[n]||(this.queries[n]=new Element());}
 getElementsByTagName(n){return n==='span'?this.spans:n==='button'?this.buttons:n==='input'?this.inputs:[];}
 getBoundingClientRect(){return this.rect;}
 contains(t){return this===t;}
 focus(){}
}
let document=new Element();document.getElementById=id=>ids[id]||(ids[id]=new Element(id));document.createElement=()=>new Element();document.documentElement=new Element();
let screen=document.getElementById('screen-brightness-slider');screen.min='0';screen.max='24';screen.rect={left:100,right:700,top:100,bottom:160};
function XHR(){xhrs.push(this);}XHR.prototype.open=function(method,url){this.method=method;this.url=url;};XHR.prototype.setRequestHeader=function(){};XHR.prototype.send=function(body){this.body=body?JSON.parse(body):null;};
XHR.prototype.done=function(data,status=200){this.status=status;this.responseText=JSON.stringify(data);this.readyState=4;this.onreadystatechange();};
let context={document,XMLHttpRequest:XHR,console,Date,Math,JSON,isFinite,setTimeout:(f,ms)=>{timers.set(++seq,{f,ms});return seq;},clearTimeout:id=>timers.delete(id)};context.window=context;context.location={search:''};context.addEventListener=document.addEventListener.bind(document);vm.createContext(context);
for(let f of ['live-controller.js','app.js'])vm.runInContext(fs.readFileSync(base+'/dashboard/'+f,'utf8'),context,{filename:f});
let lights=[{id:'bedroom',name:'Bedroom',icon:'lamp',available:true,on:true,brightness:50},{id:'living-room',name:'Living Room Lamp',icon:'lamp',available:true,on:true,brightness:50}];
function state(level=50){return {token:'test-only',lights:lights.map((x,i)=>({...x,brightness:i?50:level})),battery:80};}
xhrs.find(x=>x.url==='/api/lights').done(state());xhrs.find(x=>x.url==='/api/device').done({token:'test-only',frontlight:12});
const pan=context.nativePanUpdate;
function posts(){return xhrs.filter(x=>x.method==='POST');}
function flushPaint(){for(let [id,t] of [...timers])if(t.ms===100){timers.delete(id);t.f();}}
pan(100,420,300,420,1);pan(300,420,500,420,2);flushPaint();assert.equal(sections[0].inputs[0].value,70);assert.equal(posts().length,0);assert.equal(sections[0].spans[5].textContent,'70%');
pan(500,420,500,420,0);assert.equal(posts().length,0);
pan(500,420,600,420,3);assert.equal(posts().length,1);assert.equal(posts()[0].body.level,85);pan(500,420,600,420,3);assert.equal(posts().length,1);
// Release again while the first request is pending: queue, preserve newest preview.
pan(600,420,400,420,1);pan(400,420,200,420,3);assert.equal(posts().length,1);assert.equal(sections[0].inputs[0].value,25);posts()[0].done(state(85));assert.equal(posts().length,2);assert.equal(posts()[1].body.level,25);assert.equal(sections[0].inputs[0].value,25);posts()[1].done(state(25));
// Capture stays on original slider even when finger leaves its bounds.
pan(200,620,400,620,1);pan(400,620,900,420,3);assert.equal(posts()[2].body.id,'living-room');assert.equal(posts()[2].body.level,100);posts()[2].done(state(25));
// No command for a gesture that started outside, nonfinite data, or interruption.
let count=posts().length;pan(1,1,2,2,1);pan(2,2,400,420,2);pan(400,420,500,420,3);pan(NaN,420,500,420,1);assert.equal(posts().length,count);
pan(100,420,300,420,1);context.nativePanCancel();pan(300,420,500,420,3);assert.equal(posts().length,count);
// Screen popup uses 0..24 and commits the exact final coordinate, including zero.
ids['screen-brightness-toggle'].onclick();pan(100,120,400,120,1);pan(400,120,700,120,3);assert.equal(posts().at(-1).body.level,24);let firstScreen=posts().at(-1);pan(700,120,400,120,1);pan(400,120,0,120,3);assert.equal(posts().at(-1),firstScreen);firstScreen.done({token:'test-only',frontlight:24});assert.equal(posts().at(-1).body.level,0);assert.equal(screen.value,0);posts().at(-1).done({token:'test-only',frontlight:0});
// Popover blocks drags into the lamp controls below.
count=posts().length;pan(100,420,500,420,1);pan(500,420,700,420,3);assert.equal(posts().length,count);
// Existing click/mouse release path still works.
ids['screen-brightness-close'].onclick();let slider=sections[0].inputs[0];slider.onmousedown();slider.value='60';slider.onchange();assert.equal(posts().length,count);for(let f of document.listeners.mouseup)f();assert.equal(posts().length,count+1);assert.equal(posts().at(-1).body.level,60);
console.log('PASS: full dashboard + HTTP adapter: preview, release, duplicate end, queued lamp/screen releases, capture, bounds, state 0, invalid data, cancellation, popup precedence and mouse taps.');

lights.push({...lights[0],id:'porch',name:'Porch'});
posts().at(-1).done(state());
assert.equal(ids.pages.style.display,'block');
ids.next.onclick();
assert.equal(ids.next.disabled,true);
assert.equal(sections.at(-1).spans[0].textContent,'Porch');
sections.at(-1).buttons[0].onclick();
assert.equal(posts().at(-1).body.id,'porch');
posts().at(-1).done(state());
ids.prev.onclick();
assert.equal(ids.prev.disabled,true);
assert.equal(sections.at(-2).spans[0].textContent,'Bedroom');
console.log('PASS: switching pages and controlling the third light');
