// node render3d.js params.json outdir  — rend le personnage 3D (three.js, WebGL logiciel) en PNG transparents 600x600
const {chromium}=require('playwright');const fs=require('fs');const http=require('http');const path=require('path');
const [pf,out]=process.argv.slice(2);const params=JSON.parse(fs.readFileSync(pf));fs.mkdirSync(out,{recursive:true});
const threeDir=path.join(process.env.PIPE_HOME||process.env.HOME+'/pipe','node_modules/three/build');
const HTML=`<body style="margin:0;background:transparent"><canvas id=c width=600 height=600></canvas><script type=module>
import * as T from '/three/three.module.js';
const r=new T.WebGLRenderer({canvas:c,alpha:true,antialias:true,preserveDrawingBuffer:true});r.setSize(600,600,false);r.setClearColor(0,0);
const s=new T.Scene();const cam=new T.PerspectiveCamera(28,1,.1,50);cam.position.set(0,.35,9.2);cam.lookAt(0,.0,0);
s.add(new T.HemisphereLight(0xdfe9ff,0x3a4a66,1.05));
const k=new T.DirectionalLight(0xfff1e0,2.2);k.position.set(3,4,6);s.add(k);
const rim=new T.DirectionalLight(0x6fb6ff,1.4);rim.position.set(-4,2,-3);s.add(rim);
const M=(c,ro=.55)=>new T.MeshStandardMaterial({color:c,roughness:ro,metalness:0});
const sph=(rad,mat,sx=1,sy=1,sz=1)=>{const m=new T.Mesh(new T.SphereGeometry(rad,48,32),mat);m.scale.set(sx,sy,sz);return m};
const skin=M(0xeebd96,.6),hairM=M(0x2a1d1f,.45),blazer=M(0x1f3a66,.7),shirt=M(0xf4f6fa,.8),dark=M(0x2a2a35,.4);
const root=new T.Group();s.add(root);
// corps
const body=sph(2.5,blazer,1.0,.85,.62);body.position.set(0,-3.3,0);root.add(body);
const sh=sph(1.1,blazer,1.9,.6,.8);sh.position.set(0,-1.75,0);root.add(sh);
const tri=new T.Shape();tri.moveTo(-.55,0);tri.lineTo(.55,0);tri.lineTo(0,-1.0);const v=new T.Mesh(new T.ShapeGeometry(tri),shirt);v.position.set(0,-1.12,1.0);v.rotation.x=-.25;root.add(v);
const neck=new T.Mesh(new T.CylinderGeometry(.34,.4,1.2,32),M(0xd8a07a,.6));neck.position.set(0,-1.0,0);root.add(neck);
// tête
const head=new T.Group();head.position.set(0,.3,0);root.add(head);
const face=sph(1.12,skin,1,1.08,.98);head.add(face);
const hback=sph(1.2,hairM,1.02,1.06,.9);hback.position.set(0,.05,-.28);head.add(hback);
const cap=new T.Mesh(new T.SphereGeometry(1.17,48,32,0,Math.PI*2,0,Math.PI*.44),hairM);cap.scale.set(1,1.1,1.0);cap.position.set(0,.12,.02);cap.rotation.x=-.28;head.add(cap);
const bun=sph(.46,hairM);bun.position.set(0,1.45,-.25);head.add(bun);
const eyes=[],lids=[],brows=[];
for(const sx of[-1,1]){const g=new T.Group();g.position.set(sx*.43,.1,.97);head.add(g);
 const w=sph(.24,M(0xffffff,.3),1,1.05,.55);g.add(w);
 const ir=sph(.115,M(0x3a2618,.25));ir.position.set(0,0,.11);g.add(ir);
 const hl=sph(.035,M(0xffffff,.1));hl.position.set(.04,.05,.2);g.add(hl);eyes.push(g);
 const rg=new T.Mesh(new T.TorusGeometry(.33,.032,16,48),dark);rg.position.set(sx*.43,.1,1.1);head.add(rg);
 const br=new T.Mesh(new T.CapsuleGeometry(.035,.34,6,12),hairM);br.rotation.z=Math.PI/2+sx*.12;br.position.set(sx*.43,.58,1.0);head.add(br);brows.push(br);
 const ch=sph(.2,M(0xe8968c,.9),1,.65,.25);ch.position.set(sx*.68,-.3,.86);ch.rotation.y=sx*.5;head.add(ch);}
const br2=new T.Mesh(new T.CylinderGeometry(.03,.03,.22,12),dark);br2.rotation.z=Math.PI/2;br2.position.set(0,.12,1.12);head.add(br2);
const nose=sph(.1,M(0xdca884,.6),1,1,1.1);nose.position.set(0,-.12,1.08);head.add(nose);
const mouth=sph(.28,M(0x6e1e2d,.5),1,.3,.5);mouth.position.set(0,-.5,.98);head.add(mouth);
const tongue=sph(.17,M(0xd9646e,.6),1,.4,.4);tongue.position.set(0,-.58,.99);head.add(tongue);
const lip=new T.Mesh(new T.TorusGeometry(.23,.03,12,32,Math.PI),M(0xb55a6a,.5));lip.rotation.z=Math.PI;lip.position.set(0,-.4,1.03);head.add(lip);
window.draw=(a,blink,t)=>{
 root.position.y=Math.sin(t*2.2)*.04+a*.03;root.rotation.y=Math.sin(t*.9)*.12;head.rotation.y=Math.sin(t*1.3)*.08;head.rotation.x=-.04+a*.05;head.rotation.z=Math.sin(t*.7)*.025;
 for(const e of eyes)e.scale.y=blink?.08:1;
 for(const b of brows)b.position.y=.58+a*.07;
 const o=.04+a*.6;mouth.scale.set(1.05-.25*a,o,.5);mouth.position.y=-.5-o*.12;tongue.visible=a>.35;tongue.position.y=-.5-o*.28;lip.visible=a<.08;mouth.visible=a>=.08;
 r.render(s,cam);};
window.ready=true;</script>`;
(async()=>{const srv=http.createServer((q,res)=>{if(q.url.startsWith('/three/')){res.setHeader('content-type','text/javascript');return res.end(fs.readFileSync(path.join(threeDir,q.url.slice(7))))}res.setHeader('content-type','text/html');res.end(HTML)}).listen(0);
const port=srv.address().port;const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:600,height:600}});await p.goto('http://localhost:'+port);await p.waitForFunction('window.ready');
for(let i=0;i<params.length;i++){const [a,bl,t]=params[i];await p.evaluate(([a,bl,t])=>window.draw(a,bl,t),[a,bl,t]);await p.locator('#c').screenshot({path:`${out}/${String(i).padStart(5,'0')}.png`,omitBackground:true});}
await b.close();srv.close();})();
