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

document.body=new Element();
vm.runInContext(fs.readFileSync(base+'/dashboard/standby.js','utf8'),context);
function fire(ms){let entry=[...timers].find(([id,t])=>t.ms===ms);assert(entry);timers.delete(entry[0]);entry[1].f();}
// An idle pointer move must not postpone standby.
let timerBefore=[...timers.keys()];
for(let f of document.listeners.mousemove)f({type:'mousemove'});
assert.deepEqual([...timers.keys()],timerBefore);
// Simulate a missed release; standby must recover after inactivity.
for(let f of document.listeners.mousedown)f({type:'mousedown'});
fire(60000);
assert.equal(document.body.children[0].style.display,'block');
assert.equal(xhrs.at(-1).body.level,0);
xhrs.at(-1).done({frontlight:0,token:'test-only'});
assert(![...timers.values()].some(t=>t.ms===15000||t.ms===30000));
let stopped=false;
for(let f of document.listeners.click)f({type:'click',preventDefault(){},stopImmediatePropagation(){stopped=true;}});
assert(stopped);assert.equal(document.body.children[0].style.display,'none');
assert.equal(xhrs.at(-1).body.level,12);
assert.equal(xhrs.at(-2).url,'/api/lights');
assert.equal(context.lightController.canCommand(),false);
xhrs.at(-2).done(state());xhrs.at(-1).done({frontlight:12,token:'test-only'});
assert.equal(context.lightController.canCommand(),true);
console.log('PASS standby: polling stopped, frontlight off/restored, wake tap consumed, fresh state requested');
