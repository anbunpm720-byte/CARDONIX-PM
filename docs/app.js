(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const field = $("field"), ctx = field.getContext("2d");
  const chart = $("chart"), cc = chart.getContext("2d");
  const dt = 0.002, rc = 2.5, rc2 = rc * rc;
  const raw = r => {
    const s6 = Math.pow(1 / r, 6);
    return [4 * (s6*s6-s6), 24 * (2*s6*s6-s6) / r];
  };
  const [uc, fc] = raw(rc);
  let pos, vel, force, box, step, potential, paused, strainLeft, strained, seed;
  let yaw = -0.22, pitch = 0.52, zoom = 1, drag = null;
  function random() {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return (seed + 0.5) / 4294967296;
  }
  function normal() {
    return Math.sqrt(-2 * Math.log(random())) * Math.cos(2*Math.PI*random());
  }
  function image(d, l) { return d - l * Math.round(d / l); }
  function evaluate() {
    const n = pos.length;
    force = Array.from({length:n}, () => [0,0]);
    potential = 0;
    for (let i=0;i<n;i++) for (let j=i+1;j<n;j++) {
      const x=image(pos[i][0]-pos[j][0],box[0]), y=image(pos[i][1]-pos[j][1],box[1]);
      const r2=x*x+y*y;
      if (r2 >= rc2) continue;
      const r=Math.sqrt(r2), [u,f]=raw(r), scale=(f-fc)/r;
      potential += u-uc+(r-rc)*fc;
      force[i][0]+=scale*x; force[i][1]+=scale*y;
      force[j][0]-=scale*x; force[j][1]-=scale*y;
    }
  }
  function reset() {
    seed=42; box=[...CARDONIX_DATA.box]; pos=CARDONIX_DATA.position.map(p=>[...p]);
    vel=pos.map(()=>[0.20*normal(),0.20*normal()]);
    step=0; paused=false; strainLeft=0; strained=false;
    $("pause").textContent="Ⅱ  Pause"; $("strain").disabled=false;
    evaluate();
  }
  function thermostat() {
    const a=Math.exp(-dt/2), b=Math.sqrt((1-a*a)*0.15);
    for (const v of vel) { v[0]=a*v[0]+b*normal(); v[1]=a*v[1]+b*normal(); }
  }
  function advance() {
    thermostat();
    for (let i=0;i<pos.length;i++) for (let k=0;k<2;k++) {
      vel[i][k]+=0.5*dt*force[i][k];
      pos[i][k]=((pos[i][k]+dt*vel[i][k])%box[k]+box[k])%box[k];
    }
    evaluate();
    for (let i=0;i<pos.length;i++) for (let k=0;k<2;k++) vel[i][k]+=0.5*dt*force[i][k];
    thermostat();
    if (strainLeft>0) {
      const f=[Math.exp(Math.log(1.2)/100),Math.exp(-Math.log(1.2)/100)];
      for (let k=0;k<2;k++) {
        box[k]*=f[k];
        for (const p of pos) p[k]*=f[k];
      }
      strainLeft--; evaluate();
    }
    step++;
  }
  function localOrder() {
    const n=pos.length, re=new Float64Array(n), im=new Float64Array(n), count=new Uint16Array(n);
    for (let i=0;i<n;i++) for (let j=i+1;j<n;j++) {
      const x=image(pos[j][0]-pos[i][0],box[0]), y=image(pos[j][1]-pos[i][1],box[1]);
      if (x*x+y*y > 1.45**2) continue;
      const angle=6*Math.atan2(y,x), c=Math.cos(angle), s=Math.sin(angle);
      re[i]+=c; re[j]+=c; im[i]+=s; im[j]+=s; count[i]++; count[j]++;
    }
    return Array.from(re,(v,i)=>Math.hypot(v,im[i])/Math.max(count[i],1));
  }
  function size(canvas, context) {
    const w=canvas.clientWidth, h=canvas.clientHeight, d=Math.min(devicePixelRatio||1,2);
    if (canvas.width!==Math.round(w*d)||canvas.height!==Math.round(h*d)) {
      canvas.width=Math.round(w*d); canvas.height=Math.round(h*d);
    }
    context.setTransform(d,0,0,d,0,0);
    return [w,h];
  }
  function draw(order) {
    const [w,h]=size(field,ctx); ctx.clearRect(0,0,w,h);
    const scale=Math.min(w,h)*0.79/Math.max(...box)*zoom;
    function project(x,y) {
      const a=x-box[0]/2, b=y-box[1]/2;
      const rx=a*Math.cos(yaw)-b*Math.sin(yaw), ry=a*Math.sin(yaw)+b*Math.cos(yaw);
      return [w/2+rx*scale,h/2+ry*Math.cos(pitch)*scale,ry*Math.sin(pitch)];
    }
    ctx.strokeStyle="#284158"; ctx.lineWidth=1;
    for(let i=0;i<=12;i++) {
      for(const [a,b] of [[[box[0]*i/12,0],[box[0]*i/12,box[1]]],
                           [[0,box[1]*i/12],[box[0],box[1]*i/12]]]) {
        const p=project(...a), q=project(...b);
        ctx.beginPath(); ctx.moveTo(p[0],p[1]); ctx.lineTo(q[0],q[1]); ctx.stroke();
      }
    }
    const dots=pos.map((p,i)=>[...project(...p),order[i]]).sort((a,b)=>a[2]-b[2]);
    for(const [x,y,z,q] of dots) {
      const r=Math.max(3,scale*0.31)*(1+z*0.008);
      const hue=$("color").checked ? 12+155*q : 190;
      const g=ctx.createRadialGradient(x-r*.35,y-r*.4,r*.05,x,y,r);
      g.addColorStop(0,`hsl(${hue} 90% 86%)`);
      g.addColorStop(.42,`hsl(${hue} 75% 60%)`);
      g.addColorStop(1,`hsl(${hue} 65% 24%)`);
      ctx.fillStyle=g; ctx.beginPath(); ctx.arc(x,y,r,0,Math.PI*2); ctx.fill();
    }
  }
  function frame() {
    if (!paused) for(let i=0;i<Number($("speed").value);i++) advance();
    const order=localOrder(); draw(order);
    const kinetic=vel.reduce((s,v)=>s+(v[0]*v[0]+v[1]*v[1])/2,0);
    $("step").textContent=step.toLocaleString();
    $("potential").textContent=potential.toFixed(2);
    $("kinetic").textContent=kinetic.toFixed(2);
    $("total").textContent=(potential+kinetic).toFixed(2);
    $("order").textContent=(order.reduce((a,b)=>a+b,0)/order.length).toFixed(3);
    requestAnimationFrame(frame);
  }
  function drawChart() {
    const [w,h]=size(chart,cc); cc.clearRect(0,0,w,h);
    const l=38,r=w-12,t=14,b=h-28, x=s=>l+(r-l)*s/2200, y=q=>b-(b-t)*q;
    for(const [a,z,c] of [[0,1500,"#153336"],[1500,1700,"#343146"],[1700,2200,"#172c42"]]) {
      cc.fillStyle=c; cc.fillRect(x(a),t,x(z)-x(a),b-t);
    }
    cc.font="11px Segoe UI, sans-serif"; cc.textAlign="right";
    for(const q of [0,.25,.5,.75,1]) {
      cc.strokeStyle="#344559"; cc.beginPath(); cc.moveTo(l,y(q)); cc.lineTo(r,y(q)); cc.stroke();
      cc.fillStyle="#a3b5ca"; cc.fillText(q.toFixed(2),l-5,y(q)+4);
    }
    cc.strokeStyle="#52dfd1"; cc.lineWidth=2.4; cc.beginPath();
    CARDONIX_DATA.order.forEach(([s,q],i)=>i?cc.lineTo(x(s),y(q)):cc.moveTo(x(s),y(q)));
    cc.stroke(); cc.lineWidth=1; cc.textAlign="center";
    for(const s of [0,500,1000,1500,2200]) {cc.fillStyle="#a3b5ca";cc.fillText(String(s),x(s),h-8);}
  }
  $("pause").onclick=()=>{paused=!paused;$("pause").textContent=paused?"▶  Resume":"Ⅱ  Pause";};
  $("reset").onclick=reset;
  $("strain").onclick=()=>{if(!strained){strained=true;strainLeft=100;$("strain").disabled=true;}};
  field.addEventListener("pointerdown",e=>{drag=[e.clientX,e.clientY];field.setPointerCapture(e.pointerId);});
  field.addEventListener("pointermove",e=>{
    if(!drag)return;
    yaw+=(e.clientX-drag[0])*0.008; pitch=Math.max(0.1,Math.min(1.35,pitch+(e.clientY-drag[1])*0.008));
    drag=[e.clientX,e.clientY];
  });
  field.addEventListener("pointerup",()=>drag=null);
  field.addEventListener("pointercancel",()=>drag=null);
  field.addEventListener("wheel",e=>{e.preventDefault();zoom=Math.max(.65,Math.min(2.5,zoom*Math.exp(-e.deltaY*.001)));},{passive:false});
  window.addEventListener("resize",drawChart);
  reset(); drawChart(); requestAnimationFrame(frame);
})();
