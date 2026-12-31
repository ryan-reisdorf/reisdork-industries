// The Reisdork mark as a chrome ring. Ray-marched in one fragment shader; follows the pointer, a drag and the scroll position.
const VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const FS = `precision highp float;
uniform vec2 r;uniform vec2 a;
mat2 R(float x){float c=cos(x),s=sin(x);return mat2(c,-s,s,c);}
vec3 turn(vec3 p){p.yz=R(a.y)*p.yz;p.xz=R(a.x)*p.xz;return p;}
float map(vec3 p){p=turn(p);return length(vec2(length(p.xy)-1.,p.z))-.27;}
vec3 nrm(vec3 p){vec2 e=vec2(.001,0.);return normalize(vec3(map(p+e.xyy)-map(p-e.xyy),map(p+e.yxy)-map(p-e.yxy),map(p+e.yyx)-map(p-e.yyx)));}
float box(vec2 q,vec2 c,vec2 s,float f){vec2 d=abs(q-c)-s;return 1.-smoothstep(0.,f,max(d.x,d.y));}
float env(vec3 d){
 float v=.03+.2*smoothstep(-.3,1.,d.y);
 vec2 q=vec2(atan(d.x,-d.z),d.y);
 v+=1.5*box(q,vec2(-1.1,.45),vec2(.34,.3),.12);
 v+=1.1*box(q,vec2(1.4,.25),vec2(.12,.6),.08);
 v+=.8*box(q,vec2(2.7,-.1),vec2(.5,.18),.2);
 v+=.9*smoothstep(.86,.95,d.y);
 v+=.35*smoothstep(.06,.0,abs(d.y+.35));
 return v;
}
void main(){
 vec2 u=(2.*gl_FragCoord.xy-r)/min(r.x,r.y);
 vec3 o=vec3(0.,0.,-5.),d=normalize(vec3(u*.29,1.));
 float s=3.4,m=1.,b=3.4,h;bool hit=false;
 for(int i=0;i<56;i++){h=map(o+d*s);if(h/s<m){m=h/s;b=s;}if(h<.0015){hit=true;break;}s+=h*.95;if(s>6.8)break;}
 float px=.29*2./min(r.x,r.y);
 float al=hit?1.:1.-smoothstep(0.,1.4*px,m);
 if(al<=0.){gl_FragColor=vec4(0.);return;}
 vec3 p=o+d*b,n=nrm(p),f=reflect(d,n);
 float v=env(f);
 float o2=.35+.65*smoothstep(0.,.5,map(p+f*.45)/.45+.12);
 float fr=pow(1.-max(0.,dot(-d,n)),4.);
 v=mix(v,.3,fr);v=v*o2*(.82+.6*fr)+.1*fr;
 v=v/(1.+v*.28);v=pow(clamp(v,0.,1.),1./1.9);
 gl_FragColor=vec4(vec3(v)*al,al);
}`;

export default function ring(c, calm) {
  const gl = c.getContext('webgl', { alpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) return;
  const sh = (k, s) => { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const g = gl.createProgram();
  gl.attachShader(g, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(g, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(g);
  if (!gl.getProgramParameter(g, gl.LINK_STATUS)) return;
  gl.useProgram(g);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(g, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const ur = gl.getUniformLocation(g, 'r'), ua = gl.getUniformLocation(g, 'a');
  let px = 0, py = 0, x = -.5, y = .35, spin = 0, drag = null, vel = 0, on = false, raf = 0, last = 0, scale = 1, slow = 0;
  const size = () => { const d = Math.min(devicePixelRatio || 1, 1.5) * scale, w = Math.round(c.clientWidth * d), h = Math.round(c.clientHeight * d); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; gl.viewport(0, 0, w, h); } };
  const draw = () => { size(); gl.uniform2f(ur, c.width, c.height); gl.uniform2f(ua, x + spin, y); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  const frame = now => {
    raf = 0;
    const dt = Math.min(50, now - last || 16); last = now;
    // Drop resolution on slow devices rather than frames.
    if (dt > 30) { if (++slow > 20 && scale > .5) { scale *= .75; slow = 0; } } else slow = Math.max(0, slow - 1);
    if (drag === null) { spin += (.00025 + vel) * dt; vel *= .95; }
    const r = c.getBoundingClientRect(), sc = (r.top + r.height / 2) / innerHeight - .5;
    x += (-.5 + px * .9 - x) * .07; y += (.35 + py * .7 + sc * 1.1 - y) * .07;
    draw(); go();
  };
  const go = () => { if (on && !calm.matches && !raf) raf = requestAnimationFrame(frame); };
  addEventListener('pointermove', e => {
    if (drag !== null) { const dx = (e.clientX - drag) / c.clientWidth * 3; spin += dx; vel = dx / 60; drag = e.clientX; return; }
    if (e.pointerType === 'mouse') { px = e.clientX / innerWidth * 2 - 1; py = e.clientY / innerHeight * 2 - 1; }
  }, { passive: true });
  c.addEventListener('pointerdown', e => { if (!calm.matches) { drag = e.clientX; } });
  for (const k of ['pointerup', 'pointercancel']) addEventListener(k, () => { drag = null; });
  new IntersectionObserver(([e]) => { on = e.isIntersecting; last = 0; go(); }).observe(c);
  new ResizeObserver(() => { if (!raf) draw(); }).observe(c);
  calm.addEventListener('change', go);
  draw();
  c.classList.add('live');
}
