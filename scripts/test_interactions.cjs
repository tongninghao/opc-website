/* Behavioral tests of the shipped JS with a small event/DOM harness.
   This does not run a browser and cannot validate rendering or autoplay policy. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const passed = [];
class Element {
  constructor() { this.listeners={}; this.attrs={}; this.children={}; this.members=[]; this.hidden=false; this.textContent=''; this.open=false; this.dataset={}; this.classList={toggle:()=>{}}; }
  addEventListener(name, fn) { (this.listeners[name] ??= []).push(fn); }
  async fire(name, event={}) { for (const fn of this.listeners[name] ?? []) await fn(event); }
  querySelector(key) { return this.children[key] ?? null; }
  querySelectorAll(key) { return this.children[key] ?? []; }
  setAttribute(key,value) { this.attrs[key]=value; }
  getAttribute(key) { return this.attrs[key]; }
  contains(target) { return this===target || this.members.some(member=>member.contains(target)); }
  focus() { this.focused=true; }
}
const flush = () => new Promise(resolve=>setImmediate(resolve));
function check(name, fn) { fn(); passed.push(name); }

async function navigation() {
  const document = new Element(), window = new Element();
  const header=new Element(), menu=new Element(), toggle=new Element(), narrow=new Element();
  const groups=[new Element(),new Element()];
  const summaries=groups.map(group=>group.children.summary=new Element());
  groups.forEach((group,i)=>group.members=[summaries[i]]);
  toggle.children['[data-menu-label]']=new Element();
  header.members=[menu,toggle]; menu.members=groups; narrow.matches=false;
  document.children={'.site-header':header,'#site-nav':menu,'.nav-toggle':toggle,'.nav-group':groups};
  document.body={dataset:{page:'about'}};
  window.matchMedia=()=>narrow;
  window.location={hash:'',search:''};
  vm.runInNewContext(fs.readFileSync(path.join(root,'js/site.js'),'utf8'),{document,window,URL,URLSearchParams,navigator:{}});
  check('desktop navigation is visible; mobile button hidden',()=>{assert.equal(menu.hidden,false);assert.equal(toggle.hidden,true);});
  groups[0].open=true; await groups[0].fire('toggle');
  groups[1].open=true; await groups[1].fire('toggle');
  check('brand dropdown closes flavor dropdown',()=>{assert.equal(groups[0].open,false);assert.equal(groups[1].open,true);});
  await document.fire('keydown',{key:'Escape'});
  check('Escape closes brand dropdown and restores focus',()=>{assert.equal(groups[1].open,false);assert.equal(summaries[1].focused,true);});
  narrow.matches=true; await narrow.fire('change');
  await toggle.fire('click');
  check('mobile menu opens accessibly',()=>{assert.equal(menu.hidden,false);assert.equal(toggle.getAttribute('aria-expanded'),'true');});
  groups[1].open=true;
  await document.fire('keydown',{key:'Escape'});
  check('first mobile Escape closes only dropdown',()=>{assert.equal(groups[1].open,false);assert.equal(menu.hidden,false);});
  await document.fire('keydown',{key:'Escape'});
  check('second mobile Escape closes drawer and returns focus',()=>{assert.equal(menu.hidden,true);assert.equal(toggle.focused,true);});
  await toggle.fire('click'); groups[0].open=true;
  await document.fire('click',{target:new Element()});
  check('outside click closes drawer and dropdown',()=>{assert.equal(menu.hidden,true);assert.equal(groups[0].open,false);});
  await toggle.fire('click');
  await menu.fire('click',{target:{closest:()=>({})}});
  check('navigation link closes mobile drawer',()=>assert.equal(menu.hidden,true));
  await toggle.fire('click'); groups[1].open=true;
  await window.fire('pageshow');
  check('history restore starts with closed mobile navigation',()=>{assert.equal(menu.hidden,true);assert.equal(groups[1].open,false);});
  narrow.matches=false; await narrow.fire('change');
  check('returning to desktop reveals navigation',()=>assert.equal(menu.hidden,false));
}

function filmEnvironment(reducedValue=false, withObserver=true) {
  const document=new Element(), window=new Element(), video=new Element(), button=new Element(), status=new Element();
  const reduced=new Element(), source=new Element();
  const label=new Element(), icon=new Element();
  reduced.matches=reducedValue; video.paused=true; video.reject=false; video.calls=0;
  video.children.source=[source]; video.load=()=>{video.reloaded=true;};
  video.play=async()=>{video.calls++;if(video.reject){const e=new Error('policy');e.name='NotAllowedError';throw e;} video.paused=false;await video.fire('play');};
  video.pause=()=>{video.paused=true;video.fire('pause');};
  button.children={'[data-film-label]':label,'[data-film-icon]':icon};
  document.children={'#brand-film-video':video,'.film-toggle':button,'.film-status':status};
  document.hidden=false; window.matchMedia=()=>reduced;
  let observer;
  class IntersectionObserver { constructor(fn){observer=fn;} observe(){} }
  if(withObserver) window.IntersectionObserver=IntersectionObserver;
  vm.runInNewContext(fs.readFileSync(path.join(root,'js/film.js'),'utf8'),{document,window,IntersectionObserver});
  return {document,window,video,button,status,reduced,label,source,intersect:async(ratio)=>{observer([{isIntersecting:ratio>0,intersectionRatio:ratio}]);await flush();}};
}

async function film() {
  const f=filmEnvironment();
  check('offscreen film begins paused and muted',()=>{assert.equal(f.video.paused,true);assert.equal(f.video.muted,true);});
  await f.intersect(.05);
  check('a sliver of the film does not start playback',()=>assert.equal(f.video.paused,true));
  await f.intersect(1);
  check('visible film autoplays and exposes pause control',()=>{assert.equal(f.video.paused,false);assert.equal(f.video.controls,true);assert.equal(f.label.textContent,'开启声音');});
  await f.button.fire('click'); await flush();
  check('one click enables sound',()=>assert.equal(f.video.muted,false));
  await f.button.fire('click');
  check('mute keeps playback running',()=>{assert.equal(f.video.muted,true);assert.equal(f.video.paused,false);});
  f.video.pause();
  await f.intersect(0); await f.intersect(1);
  check('manual pause survives leaving and re-entering viewport',()=>assert.equal(f.video.paused,true));
  await f.button.fire('click'); await flush();
  f.document.hidden=true; await f.document.fire('visibilitychange');
  check('hidden document pauses playback',()=>assert.equal(f.video.paused,true));
  f.document.hidden=false; await f.document.fire('visibilitychange');
  check('returning document resumes user-requested playback',()=>assert.equal(f.video.paused,false));
  f.reduced.matches=true; await f.reduced.fire('change');
  check('changing to reduced motion pauses film',()=>assert.equal(f.video.paused,true));
  await f.button.fire('click'); await flush();
  check('reduced motion still permits explicit play',()=>assert.equal(f.video.paused,false));
  await f.intersect(0);
  check('scrolling away pauses even manually started film',()=>assert.equal(f.video.paused,true));

  const r=filmEnvironment(true); await r.intersect(1);
  check('initial reduced motion preference prevents autoplay',()=>assert.equal(r.video.calls,0));
  const blocked=filmEnvironment(); blocked.video.reject=true; await blocked.intersect(1);
  check('rejected autoplay offers manual play',()=>{assert.equal(blocked.video.paused,true);assert.match(blocked.status.textContent,/轻点/);assert.equal(blocked.button.hidden,false);});
  blocked.video.reject=false; await blocked.button.fire('click'); await flush();
  check('manual play recovers after policy rejection',()=>{assert.equal(blocked.video.paused,false);assert.equal(blocked.status.textContent,'');});
  await blocked.source.fire('error'); await blocked.video.fire('pause');
  check('source failure retains clear fallback state',()=>{assert.equal(blocked.label.textContent,'重新加载');assert.match(blocked.status.textContent,/重试/);});
  await blocked.button.fire('click');
  check('retry reloads video',()=>{assert.equal(blocked.video.reloaded,true);assert.equal(blocked.video.paused,false);});
  blocked.video.ended=true; await blocked.video.fire('ended'); blocked.video.pause();
  await blocked.intersect(0); await blocked.intersect(1);
  check('finished film does not loop',()=>assert.equal(blocked.video.paused,true));
  const fallback=filmEnvironment(false,false); await flush();
  check('older browsers without IntersectionObserver still attempt playback',()=>assert.equal(fallback.video.paused,false));
}

(async()=>{
  await navigation(); await film();
  const result={date:new Date().toISOString(),passed:passed.length,checks:passed,errors:[],scope:'Node event/DOM harness only; real browser layout, media policy and device behavior remain pending'};
  fs.mkdirSync(path.join(root,'dist'),{recursive:true});
  fs.writeFileSync(path.join(root,'dist/interaction-tests.json'),JSON.stringify(result,null,2)+'\n');
  console.log(`PASS: ${passed.length} navigation and video behavior checks (DOM harness, not browser verification).`);
})().catch(error=>{console.error(error);process.exitCode=1;});
