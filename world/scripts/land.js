// turns the Natural Earth topology (public domain, as packed in plotly.js) into the small file the map draws: land outlines and country lines, in thousandths of a degree
const fs=require('fs'); const t=JSON.parse(fs.readFileSync('geo/world_50m.json','utf8'));
const {scale:[sx,sy],translate:[tx,ty]}=t.transform;
const arcs=t.arcs.map(a=>{let x=0,y=0; return a.map(([dx,dy])=>{x+=dx;y+=dy; return [x*sx+tx,y*sy+ty];});});
const get=i=>i<0?arcs[~i].slice().reverse():arcs[i];
function ring(list){const o=[]; for(const i of list){const a=get(i); for(let k=o.length?1:0;k<a.length;k++)o.push(a[k]);} return o;}
// Douglas-Peucker, in degrees
function dp(p,eps){ if(p.length<3)return p; const keep=new Uint8Array(p.length); keep[0]=keep[p.length-1]=1; const st=[[0,p.length-1]];
  while(st.length){const [a,b]=st.pop(); let m=-1,mi=-1; const [x1,y1]=p[a],[x2,y2]=p[b]; const dx=x2-x1,dy=y2-y1,L=Math.hypot(dx,dy)||1;
    for(let i=a+1;i<b;i++){const d=Math.abs((p[i][0]-x1)*dy-(p[i][1]-y1)*dx)/L; if(d>m){m=d;mi=i;}}
    if(m>eps&&mi>0){keep[mi]=1; st.push([a,mi],[mi,b]);}}
  return p.filter((_,i)=>keep[i]); }
// a ring starts and ends at the same point, which Douglas-Peucker cannot handle: cut it at the point farthest from the start
function simp(p,eps){ const closed=p.length>3&&p[0][0]===p[p.length-1][0]&&p[0][1]===p[p.length-1][1]; if(!closed) return dp(p,eps);
  let f=1,fd=-1; for(let i=1;i<p.length-1;i++){const d=Math.hypot(p[i][0]-p[0][0],p[i][1]-p[0][1]); if(d>fd){fd=d;f=i;}}
  const a=dp(p.slice(0,f+1),eps), b=dp(p.slice(f),eps); return a.concat(b.slice(1)); }
const out={land:[],lines:[]};
for(const g of t.objects.land.geometries){ const polys=g.type==='Polygon'?[g.arcs]:g.arcs;
  for(const poly of polys) for(const r of poly){ let p=simp(ring(r),.06); if(p.length>5) out.land.push(p); } }
for(const g of t.objects.countries.geometries){ const polys=g.type==='Polygon'?[g.arcs]:g.arcs;
  for(const poly of polys) for(const r of poly){ let p=simp(ring(r),.09); if(p.length>6) out.lines.push(p); } }
const q=p=>p.map(([x,y])=>[Math.round(x*1e3),Math.round(y*1e3)]);
const o={land:out.land.map(q),lines:out.lines.map(q)}; const s=JSON.stringify(o);
fs.writeFileSync('geo/land.json',s); console.log('land',o.land.length,'country lines',o.lines.length,'size',(s.length/1024).toFixed(0)+' kB');
