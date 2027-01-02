(function(){const s=document.createElement("link").relList;if(s&&s.supports&&s.supports("modulepreload"))return;for(const o of document.querySelectorAll('link[rel="modulepreload"]'))n(o);new MutationObserver(o=>{for(const h of o)if(h.type==="childList")for(const y of h.addedNodes)y.tagName==="LINK"&&y.rel==="modulepreload"&&n(y)}).observe(document,{childList:!0,subtree:!0});function i(o){const h={};return o.integrity&&(h.integrity=o.integrity),o.referrerPolicy&&(h.referrerPolicy=o.referrerPolicy),o.crossOrigin==="use-credentials"?h.credentials="include":o.crossOrigin==="anonymous"?h.credentials="omit":h.credentials="same-origin",h}function n(o){if(o.ep)return;o.ep=!0;const h=i(o);fetch(o.href,h)}})();async function O(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const s=await e.json();if(s.schema!==1||!Array.isArray(s.claims))throw new Error("unexpected data shape");return s}function R(e,s){try{const i=localStorage.getItem(e);if(!i)return s;const n=JSON.parse(i);return typeof n=="object"&&n!==null?{...s,...n}:s}catch{return s}}function B(e,s){try{localStorage.setItem(e,JSON.stringify(s))}catch{}}function I(e,s,i,n){const o={schema:1,package_version:i.package_version,data_sha256:i.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...s},h=new Blob([JSON.stringify(o,null,1)],{type:"application/json"}),y=document.createElement("a");y.href=URL.createObjectURL(h),y.download=e,y.click(),URL.revokeObjectURL(y.href)}const A=window.matchMedia("(prefers-reduced-motion: reduce)");class N{constructor(s,i,n,o){this.steps=s,this.intervalMs=i,this.onStep=n,this.onState=o,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(A.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(s){this.step=Math.max(0,Math.min(s,this.steps-1)),this.onStep(this.step)}stop(s){window.clearInterval(this.timer),this.timer=void 0,this.onState(s)}}const q="dats-convection-prefs",g={uniform:"Fixed uniform",dats:"DATS",uniform_refresh:"Uniform with refresh"},M=["uniform","dats","uniform_refresh"],F=["1.0","3.0","5.0","7.0","9.0"],$=document.querySelector("#status"),j=document.querySelector("#error"),C=document.querySelector("#app"),P=document.querySelector("footer"),H=e=>e.replace(/[&<>"]/g,s=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[s]),T=e=>e.toFixed(3);function U(e){return`<svg class="glyph" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false"><line x1="2" y1="14" x2="${(2+e/9*12).toFixed(2)}" y2="2"/></svg>`}function w(e,s){const i=e.claims.find(n=>n.id===s);if(!i)throw new Error(`claim ${s} missing`);return`<p class="claim" data-claim="${s}">${H(i.text)} <span class="claim-id">${s}</span></p>`}function W(e){return`
  <section class="hero" aria-labelledby="question">
    <div class="hero-text">
      <h1 id="question">Can refreshing training points help a model learn convection tasks?</h1>
      <p><strong>Refreshing points cut mean error on all four completed seeds. Two other checks failed, so the study’s result is inconclusive.</strong></p>
      <p class="lede">DATS treats each value of a PDE parameter as a task. It sets each task's sampling probability in closed form from how that task's training gradient lines up with the validation gradients, and its DATS-rp variant uses those probabilities to split a fixed residual-point budget across tasks.</p>
      <div class="paper-card">
        <h2>What the paper reported: convection, 100 residual points per task</h2>
        ${w(e,"C5")}
        <p class="muted">ICLR 2024, Table D.4, HyperPINN on u<sub>t</sub> + &beta; u<sub>x</sub> = 0 with five training betas.</p>
      </div>
      <p class="actions"><a class="button primary" href="#explorer" id="to-explorer">Open the case explorer</a></p>
      <p class="saved-example muted">Saved case ready to open: seed 0, fixed uniform against uniform with refresh, per-beta error from the stored run files.</p>
    </div>
    <figure class="diagram">
      <svg id="spacetime" viewBox="0 0 320 240" role="img" aria-labelledby="diagram-title diagram-desc">
        <title id="diagram-title">Characteristic lines of the convection equation</title>
        <desc id="diagram-desc">Space runs left to right over one period, time runs bottom to top. Each training beta carries the initial wave along a straight line whose slope is beta; larger beta leans further and wraps around the period more often.</desc>
      </svg>
      <figcaption>
        <span>Characteristics for the five training betas. The wave leaves the bottom edge and travels along each line.</span>
        <span class="play-row"><button type="button" id="play">Play time sweep</button> <button type="button" id="pause">Pause</button> <span id="playstate" class="muted">paused</span></span>
      </figcaption>
    </figure>
  </section>`}function J(e){return`
  <section aria-labelledby="ours">
    <h2 id="ours">Our setting: separate reimplementation, CPU, seeds 0 to 3</h2>
    <p>The question we added: in the released code the uniform arm trains on one fixed set of residual points per task for the whole run, while DATS-rp draws fresh points whenever a task's share grows. A third arm, uniform with refresh, keeps uniform task sampling but redraws its points on the same schedule, with no difficulty signal. If it closes at least half of the gap, point refresh accounts for much of the gain at this budget.</p>
    ${w(e,"C10")}
    <h3>Error by arm in our setting</h3>
    ${w(e,"C2")}
    ${w(e,"C3")}
    <h3>Gap closed by the refresh arm in our setting</h3>
    ${w(e,"C1")}
    ${w(e,"C4")}
    <h3>Distinct points each arm saw in our setting</h3>
    ${w(e,"C7")}
    <h3>Missing seed in our setting</h3>
    ${w(e,"C6")}
  </section>`}function Y(){const e=[0,1,2,3].map(i=>`<label class="chip"><input type="radio" name="seed" value="${i}" data-seed="${i}"> Seed ${i}</label>`).join(""),s=i=>M.map(n=>`<option value="${n}"${n===i?" selected":""}>${g[n]}</option>`).join("");return`
  <section id="explorer" aria-labelledby="explorer-title">
    <h2 id="explorer-title">Case explorer: one seed of our runs, three arms</h2>
    <p>Pick a seed, then two arms to compare. Every value comes from the stored run file for that cell, after the projection check tied it back to the results.</p>
    <div class="controls">
      <fieldset><legend>Seed</legend><div class="chips">${e}</div></fieldset>
      <label class="field">Arm A <select id="arm-a">${s("uniform")}</select></label>
      <label class="field">Arm B <select id="arm-b">${s("uniform_refresh")}</select></label>
    </div>
    <h3 id="case-title" aria-live="polite"></h3>
    <figure class="chart-figure">
      <svg id="chart" viewBox="0 0 640 340" role="img" aria-labelledby="chart-title"><title id="chart-title">Relative L2 error by beta</title></svg>
      <figcaption>
        <ul class="legend">
          <li><svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><circle cx="6" cy="6" r="4" class="m-uniform"/></svg> Fixed uniform</li>
          <li><svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><rect x="2" y="2" width="8" height="8" class="m-dats"/></svg> DATS</li>
          <li><svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><circle cx="6" cy="6" r="4.5" class="m-uniform_refresh"/></svg> Uniform with refresh</li>
        </ul>
        <span class="muted">Relative L2 error against the closed-form solution, lower is better. Shaded columns are test betas held out from training.</span>
      </figcaption>
    </figure>
    <div class="scroll-region" role="region" aria-label="Per-beta comparison table" tabindex="0">
      <table id="case-table"></table>
    </div>
    <dl class="pair-list" id="case-facts"></dl>
    <p class="actions"><button type="button" class="button primary" id="export">Export this case as JSON</button></p>
    <p class="muted">The export carries the data hash, the claim ids it relates to and every value shown above. <code>tools/check_export.py</code> recomputes it from the data file and rejects any change.</p>
  </section>`}function K(e){return`
  <section aria-labelledby="checks">
    <h2 id="checks">Checks on our numbers</h2>
    <h3>Independent validator, our runs</h3>
    ${w(e,"C8")}
    <h3>Clean rerun, our runs</h3>
    ${w(e,"C9")}
  </section>`}function G(){return`
  <section aria-labelledby="more">
    <h2 id="more">Methods, limits and sources</h2>
    <details><summary>The paper's method in plain terms</summary>
      <p>A hypernetwork takes the PDE parameter beta and outputs the weights of a small PINN, so one model covers every task. DATS computes, in closed form, a sampling probability for each training task from how its training gradient lines up with the validation gradients. DATS-w uses the probabilities to weight task losses; DATS-rp uses them to split a fixed residual-point budget across tasks.</p>
    </details>
    <details><summary>What we replicated, what we extended, what the explorer does</summary>
      <p>Replicated: the fixed uniform and DATS-rp arms on the convection HyperPINN at 100 residual points per task, in our own code, because the authors' repository carries no license. Extended and measured: a uniform arm that redraws its points on the DATS schedule. The explorer: shows each stored cell of our evaluation by seed and arm, compares two arms per beta and exports the comparison with its provenance.</p>
    </details>
    <details><summary>Limits</summary>
      <p>Four seeds of a planned five, one PDE, one budget, one architecture. The task weight follows the released code rather than the equation in the paper. Fewer iterations than the authors used, on CPU. The sealed protocol's verdict is inconclusive, so no direction is called.</p>
    </details>
    <details><summary>Evidence</summary>
      <p>Each statement on this page carries a claim id. The ids map to the study's claims file, which points to the result files and the validator record behind each number.</p>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>Toloubidokhti M, Ye Y, Missel R, Jiang X, Kumar N, Shrestha R, Wang L. DATS: Difficulty-Aware Task Sampler for Meta-Learning Physics-Informed Neural Networks. ICLR 2024. <a href="https://openreview.net/forum?id=EvyYFSxdgB">OpenReview page</a>.</p>
      <p>The authors' code has no license, so none of it is copied here; the study code is a fresh implementation. The convection ground truth is a closed form, so no dataset was downloaded.</p>
    </details>
  </section>`}function X(e){const u=[];u.push('<rect class="plot-bg" x="36" y="12" width="272" height="196"/>');for(let c=1;c<8;c++)u.push(`<line class="grid" x1="${36+272*c/8}" y1="12" x2="${36+272*c/8}" y2="208"/>`);for(let c=1;c<4;c++)u.push(`<line class="grid" x1="36" y1="${12+196*c/4}" x2="308" y2="${12+196*c/4}"/>`);F.forEach(c=>{const f=parseFloat(c),l=f/(2*Math.PI);for(let m=0;m<=Math.ceil(l+.12);m++){const r=Math.max(0,(m-.12)/l),t=Math.min(1,(m+1-.12)/l);if(t<=r)continue;const v=36+(.12-m+l*r)*272,d=36+(.12-m+l*t)*272;u.push(`<line class="char b${f}" x1="${v.toFixed(1)}" y1="${(208-r*196).toFixed(1)}" x2="${d.toFixed(1)}" y2="${(208-t*196).toFixed(1)}"/>`)}}),u.push('<line id="cursor" class="cursor" x1="36" x2="308" y1="208" y2="208"/>'),u.push('<g id="dots"></g>'),u.push(`<text class="axis" x="${36+272/2}" y="232" text-anchor="middle">space x over one period</text>`),u.push(`<text class="axis" x="14" y="${12+196/2}" text-anchor="middle" transform="rotate(-90 14 ${12+196/2})">time t</text>`),e.insertAdjacentHTML("beforeend",u.join(""));const a=e.querySelector("#cursor"),x=e.querySelector("#dots");return(c,f)=>{const l=c/(f-1),m=208-l*196;a.setAttribute("y1",String(m)),a.setAttribute("y2",String(m)),x.innerHTML=F.map(r=>`<circle class="wave-dot" cx="${(36+((.12+parseFloat(r)*l/(2*Math.PI))%1+1)%1*272).toFixed(1)}" cy="${m.toFixed(1)}" r="3.5"/>`).join("")}}function z(e,s){const u=[1,2,3,4,5,6,7,8,9],a=s.flatMap(t=>[...Object.values(t.train_l2),...Object.values(t.test_l2)]),x=Math.max(1,Math.ceil(Math.max(...a)*4)/4),c=t=>92+(t-.5)/9*526,f=t=>266-t/x*234,l=[],m=e.querySelector("title").outerHTML;[2,4,6].forEach(t=>l.push(`<rect class="test-band" x="${c(t)-526/18}" y="32" width="${526/9}" height="234"/>`));for(let t=0;t<=x+1e-9;t+=.25)l.push(`<line class="grid" x1="92" x2="618" y1="${f(t)}" y2="${f(t)}"/>`),l.push(`<text class="axis num" x="84" y="${f(t)+4}" text-anchor="end">${t.toFixed(2)}</text>`);u.forEach(t=>{l.push(`<text class="axis num" x="${c(t)}" y="290" text-anchor="middle">${t}</text>`),l.push(`<line class="glyph-line" x1="${c(t)-5}" y1="311" x2="${c(t)-5+t/9*10}" y2="299"/>`)}),l.push('<text class="axis" x="618" y="330" text-anchor="end">beta</text>');const r={uniform:-9,dats:0,uniform_refresh:9};for(const t of s){const v={...t.train_l2,...t.test_l2};for(const[d,b]of Object.entries(v)){const p=c(parseFloat(d))+r[t.method],S=f(b),k=`${g[t.method]}, beta ${parseFloat(d)}: ${T(b)}`;l.push(t.method==="dats"?`<rect class="m-dats" x="${p-4}" y="${S-4}" width="8" height="8"><title>${k}</title></rect>`:`<circle class="m-${t.method}" cx="${p}" cy="${S}" r="${t.method==="uniform"?4:4.5}"><title>${k}</title></circle>`)}}e.innerHTML=m+l.join("")}function Q(e){const s=e.cells;C.innerHTML=W(e)+J(e)+Y()+K(e)+G();const i=X(document.querySelector("#spacetime")),n=25,o=document.querySelector("#play"),h=document.querySelector("#pause"),y=document.querySelector("#playstate"),L=new N(n,160,r=>i(r,n),r=>{y.textContent=r}),_=()=>{const r=A.matches;o.hidden=r,h.hidden=r,y.textContent=r?"static: final time shown":"paused",i(r?n-1:0,n)};_(),A.addEventListener("change",_),o.addEventListener("click",()=>L.play()),h.addEventListener("click",()=>L.pause());const E=[...new Set(s.map(r=>r.seed))],u=R(q,{seed:0,a:"uniform",b:"uniform_refresh"}),a={seed:E.includes(u.seed)?u.seed:0,a:M.includes(u.a)?u.a:"uniform",b:M.includes(u.b)?u.b:"uniform_refresh"},x=document.querySelector("#arm-a"),c=document.querySelector("#arm-b");x.value=a.a,c.value=a.b,document.querySelector(`input[name=seed][value="${a.seed}"]`).checked=!0;const f=r=>s.find(t=>t.seed===a.seed&&t.method===r),l=()=>{const r=f(a.a),t=f(a.b);return[...Object.keys(r.train_l2).map(d=>[d,"train"]),...Object.keys(r.test_l2).map(d=>[d,"test"])].sort((d,b)=>parseFloat(d[0])-parseFloat(b[0])).map(([d,b])=>{const p=b==="train"?r.train_l2[d]:r.test_l2[d],S=b==="train"?t.train_l2[d]:t.test_l2[d];return{beta:d,split:b,a:p,b:S,difference:S-p}})},m=()=>{B(q,a);const r=s.filter(p=>p.seed===a.seed);z(document.querySelector("#chart"),r),document.querySelector("#case-title").textContent=`Seed ${a.seed}: ${g[a.a]} against ${g[a.b]}`;const t=l();document.querySelector("#case-table").innerHTML=`<caption>Relative L2 error per beta, seed ${a.seed}</caption>
      <thead><tr><th scope="col">Beta</th><th scope="col">Split</th><th scope="col">${g[a.a]}</th><th scope="col">${g[a.b]}</th><th scope="col">B minus A</th></tr></thead>
      <tbody>${t.map(p=>`<tr><th scope="row">${U(parseFloat(p.beta))} ${parseFloat(p.beta)}</th><td>${p.split}</td><td class="num">${T(p.a)}</td><td class="num">${T(p.b)}</td><td class="num">${p.difference>0?"+":""}${T(p.difference)}</td></tr>`).join("")}</tbody>`;const v=f(a.a),d=f(a.b),b=p=>p.reduce((S,k)=>S+k,0)/p.length;document.querySelector("#case-facts").innerHTML=`
      <dt>Mean over training betas, ${g[a.a]}</dt><dd class="num">${T(v.mean_l2)}</dd>
      <dt>Mean over training betas, ${g[a.b]}</dt><dd class="num">${T(d.mean_l2)}</dd>
      <dt>Distinct points per task, ${g[a.a]}</dt><dd class="num">${b(v.distinct_points_drawn).toFixed(1)}</dd>
      <dt>Distinct points per task, ${g[a.b]}</dt><dd class="num">${b(d.distinct_points_drawn).toFixed(1)}</dd>
      <dt>Run files</dt><dd><code class="file">${v.source}</code><code class="file">${d.source}</code></dd>`};m(),document.querySelectorAll("input[name=seed]").forEach(r=>r.addEventListener("change",()=>{a.seed=Number(r.value),m()})),x.addEventListener("change",()=>{a.a=x.value,m()}),c.addEventListener("change",()=>{a.b=c.value,m()}),document.querySelector("#export").addEventListener("click",()=>{const r=f(a.a),t=f(a.b);I(`dats-convection-case-seed${a.seed}-${a.a}-vs-${a.b}.json`,{case:{seed:a.seed,arm_a:a.a,arm_b:a.b},rows:l(),mean_l2:{arm_a:r.mean_l2,arm_b:t.mean_l2},sources:[{file:r.source,sha256:r.source_sha256},{file:t.source,sha256:t.source_sha256}]},e,["C2","C3","C10"])})}async function D(){$.hidden=!1,$.setAttribute("aria-busy","true"),$.textContent="Loading saved results",j.hidden=!0;try{const e=await O();if(!Array.isArray(e.cells)||e.cells.length===0)throw new Error("no cells in data");Q(e),C.hidden=!1,C.setAttribute("data-ready",""),$.setAttribute("aria-busy","false"),$.textContent="Saved results loaded",$.hidden=!0,P.hidden=!1}catch{$.setAttribute("aria-busy","false"),$.textContent="",j.hidden=!1,P.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{D()});D();
