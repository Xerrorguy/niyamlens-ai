import {SAMPLES,SUBJECTS,analyze,detectConflicts,evaluate} from "./engine.mjs";
const root=document.querySelector("#content");
let page="overview",data=null,decision=null,facts={},selected=0,filter="All";
const titles={overview:"Overview",documents:"Documents",rules:"Rule explorer",evidence:"Evidence inspector",decision:"Decision simulator",conflicts:"Conflict detector",graph:"Evidence graph",reports:"Reports"};
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const quote=(p,text)=>'<div class="quote"><small>Source page '+p+'</small><br>'+esc(text)+'</div>';
const status=(text,kind="")=>'<div class="status '+kind+'">'+esc(text)+'</div>';
const card=(html)=>'<div class="panel">'+html+'</div>';
const metric=(label,n)=>card('<div class="metric"><small>'+esc(label)+'</small><strong>'+esc(n)+'</strong></div>');
const kind=s=>s==="Violated"||s==="Rule Conflict Detected"?"bad":s==="Unknown"||s==="More Information Required"?"warn":s==="Satisfied"||s==="Assessed Conditions Satisfied"?"good":"";
function setPage(p){page=p;document.querySelectorAll("[data-page]").forEach(b=>b.classList.toggle("active",b.dataset.page===p));document.querySelector("#crumb").textContent="Workspace / "+titles[p];render();}
function load(pages,title){data=analyze(pages,title);decision=null;facts={};selected=0;filter="All";setPage("overview");}
function on(id,event,cb){document.getElementById(id)?.addEventListener(event,cb);}
function download(label,data){const a=document.createElement("a"),url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));a.href=url;a.download=label;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function gated(){root.innerHTML=card('<h2>Load a document first</h2><p>Try a built-in example or paste your own policy text.</p><button class="primary" id="go-doc">Open documents</button>');on("go-doc","click",()=>setPage("documents"));}
function render(){
const conflicts=data?detectConflicts(data.rules):[];
if(page==="overview"){
root.innerHTML='<div class="hero"><h1>Complex rules.<br>Clear decisions.</h1><p>Inspect policy evidence, evaluate explicit conditions, and uncover incompatible requirements. This browser demonstration performs supported checks locally without sending document text to a model.</p><button class="primary" id="go-doc">Open document workspace</button></div>'+
(data?'<h2>'+esc(data.title)+'</h2><div class="grid">'+metric("Rule candidates",data.rules.length)+metric("Source pages",data.pages.length)+metric("Potential conflicts",conflicts.length)+'</div>'+card('<h3>Explore the analysis</h3><div class="row"><button id="go-rules">Rule explorer</button><button id="go-conflicts">Conflict detector</button><button id="go-decision">Decision simulator</button></div>'):'<div class="grid">'+card('<h3>Extract</h3><p>Turn explicit text into structured rule candidates.</p>')+card('<h3>Verify</h3><p>Trace each candidate to the original source page.</p>')+card('<h3>Evaluate</h3><p>Test supported facts and conflicting constraints.</p>')+'</div>')+ '<p class="muted">PDF extraction is available in the local Python app. Here, use sample or pasted text.</p>';
on("go-doc","click",()=>setPage("documents"));on("go-rules","click",()=>setPage("rules"));on("go-conflicts","click",()=>setPage("conflicts"));on("go-decision","click",()=>setPage("decision"));return;
}
if(page==="documents"){
root.innerHTML='<h1>Document workspace</h1>'+card('<h3>Built-in samples</h3><label for="sample">Choose a sample</label><select id="sample">'+Object.keys(SAMPLES).map(n=>'<option>'+esc(n)+'</option>').join("")+'</select><p>Unofficial and fictional samples for demonstration.</p><button class="primary" id="load-sample">Load and analyse sample</button>')+card('<h3>Analyse your own policy text</h3><label for="title">Document title</label><input id="title" value="Custom policy"><label for="policy">Policy text (separate pages with a line containing ---PAGE---)</label><textarea id="policy" maxlength="200000" placeholder="Teams must have at most 3 members."></textarea><button class="primary" id="load-text">Analyse text</button><div id="error" role="alert"></div>');
on("load-sample","click",()=>{const n=document.querySelector("#sample").value;load(SAMPLES[n],n)});
on("load-text","click",()=>{try{load(document.querySelector("#policy").value.split(/^\s*---PAGE---\s*$/m),document.querySelector("#title").value.trim()||"Custom policy")}catch(e){document.querySelector("#error").innerHTML=status(e.message,"warn")}});
return;
}
if(!data){gated();return;}
if(page==="rules"){
root.innerHTML='<h1>Rule explorer</h1><label for="category">Category</label><select id="category">'+["All",...new Set(data.rules.map(r=>r.category))].map(n=>'<option'+(filter===n?' selected':'')+'>'+esc(n)+'</option>').join("")+'</select>'+
(data.rules.filter(r=>filter==="All"||r.category===filter).map(r=>card('<span class="tag">'+esc(r.rule_id+" · "+r.category)+'</span><h3 class="rule-title">'+esc(r.title)+'</h3><p>'+esc(r.constraint?"Explicit supported constraint":"Manual interpretation required")+'</p>'+quote(r.source_page,r.evidence))).join("")||'<p>No rule candidates.</p>');
on("category","change",e=>{filter=e.target.value;render()});return;
}
if(page==="evidence"){
root.innerHTML='<h1>Evidence inspector</h1>'+(!data.rules.length?'<p>No rule candidates.</p>':'<label for="rule">Select rule</label><select id="rule">'+data.rules.map((r,i)=>'<option value="'+i+'"'+(i===selected?' selected':'')+'>'+esc(r.rule_id+" — "+r.title)+'</option>').join("")+'</select>'+card('<h3>Supporting quotation</h3>'+quote(data.rules[selected].source_page,data.rules[selected].evidence)) +card('<h3>Full source page</h3><div class="preview">'+esc(data.pages[data.rules[selected].source_page-1])+'</div>'));
on("rule","change",e=>{selected=Number(e.target.value);render()});return;
}
if(page==="conflicts"){
root.innerHTML='<h1>Conflict detector</h1><p>Compare extracted unconditional constraints on the same subject.</p>'+metric("Potential conflicts",conflicts.length)+(conflicts.length?conflicts.map(c=>card(status("Potential conflict: "+c.subject,"bad")+'<p>'+esc(c.reason)+'</p>'+c.sources.map(s=>quote(s.page,s.quote)).join("")+'<small>Check exceptions, scope and document version before resolving.</small>')).join(""):status("No supported contradictions detected. This does not prove the policy is conflict-free."))+'<button id="download">Download conflict JSON</button>';
on("download","click",()=>download("niyamlens_conflicts.json",conflicts));return;
}
if(page==="decision"){
const fields=SUBJECTS.map((s,i)=>'<div><label for="fact'+i+'">'+esc(s)+'</label>'+ (i<4?'<input id="fact'+i+'" type="number" min="0" step="1" placeholder="Unknown" value="'+esc(facts[s]??"")+'">':'<select id="fact'+i+'">'+["","new","old"].map(v=>'<option value="'+v+'"'+((facts[s]??"")===v?' selected':'')+'>'+esc(v||"Unknown")+'</option>').join("")+'</select>')+'</div>').join("");
root.innerHTML='<h1>Decision simulator</h1><p>Supply only known facts. Leave missing values blank.</p>'+card('<form id="scenario"><div class="formgrid">'+fields+'</div><br><button class="primary" type="submit">Evaluate scenario</button></form>')+(decision?status(decision.overall_status,kind(decision.overall_status))+'<div class="grid">'+["Satisfied","Violated","Unknown"].map(s=>metric(s,decision.assessments.filter(a=>a.status===s).length)).join("")+'</div>'+decision.assessments.map(a=>card('<span class="tag">'+esc(a.rule_id)+'</span><h3>'+esc(a.title)+'</h3>'+status(a.status,kind(a.status))+'<p>'+esc(a.reasoning)+'</p>'+quote(a.source_page,a.evidence))).join(""):"");
on("scenario","input",()=>{facts={};SUBJECTS.forEach((s,i)=>{const v=document.querySelector("#fact"+i).value;if(v!=="")facts[s]=i<4?Number(v):v});if(decision){decision=null;const form=document.querySelector("#scenario");const wrap=form.parentElement;while(wrap.nextSibling)wrap.nextSibling.remove();}});
on("scenario","submit",e=>{e.preventDefault();facts={};SUBJECTS.forEach((s,i)=>{const v=document.querySelector("#fact"+i).value;if(v!=="")facts[s]=i<4?Number(v):v});decision=evaluate(data.rules,facts);render()});return;
}
if(page==="graph"){
root.innerHTML='<h1>Evidence graph</h1><p>Follow rule-to-source and decision connections. This browser view uses linked cards; the local Python edition provides the PyVis network.</p>'+card('<div class="graph">'+data.rules.map(r=>{const verdict=decision?.assessments.find(a=>a.rule_id===r.rule_id)?.status??"Not evaluated";return '<div class="graphrow"><div class="node">'+esc(r.rule_id)+"<br>"+esc(r.title)+'</div><div class="edge">→</div><div class="node evidence">Page '+r.source_page+'<br>'+esc(r.evidence)+'</div><div class="edge">→</div><div class="node decision">'+esc(verdict)+'</div></div>'}).join("")+'</div>');return;
}
if(page==="reports"){
root.innerHTML='<h1>Intelligence reports</h1>'+card('<h3>Export complete analysis</h3><p>Rule candidates, source references, conflicts, and available decision results.</p><button class="primary" id="report">Download JSON report</button>');on("report","click",()=>download("niyamlens_web_report.json",{mode:"browser",analysis:data,conflicts,decision,disclaimer:"Heuristic extraction; manual review required."}));return;
}
}
document.querySelectorAll("[data-page]").forEach(b=>b.addEventListener("click",()=>setPage(b.dataset.page)));
document.querySelector("#reset").addEventListener("click",()=>{data=decision=null;facts={};filter="All";selected=0;setPage("overview")});
setPage("overview");
