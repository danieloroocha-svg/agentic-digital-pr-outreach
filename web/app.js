"use strict";
const $=id=>document.getElementById(id);
const esc=value=>String(value??"—").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const metric=(label,value,sub)=>`<article class="metric"><small>${esc(label)}</small><strong>${esc(value)}</strong><span>${esc(sub)}</span></article>`;
let report=null,view="pipeline",selected=0,threshold=60;
function render(){
 if(!report)return;
 const {queue,rejected,errors}=report;
 $("title").textContent=view==="pipeline"?"Opportunity pipeline":"Outreach drafts";
 $("metrics").innerHTML=metric("Prospects assessed",queue.length+rejected.length,"Fictional publisher domains")+metric("Qualified drafts",queue.length,`Threshold: ${threshold}/100`)+metric("Messages sent",0,"This tool has no sending capability");
 if(view==="pipeline"){
  const rows=[...queue.map(x=>({...x,qualified:true})),...rejected.map(x=>({...x,qualified:false}))];
  $("view").innerHTML=`<section class="panel"><div class="heading"><h2>Prospect qualification</h2><p>Deterministic topical relevance, scored against the synthetic brief</p></div><table><thead><tr><th>Editorial domain</th><th>Topic fit</th><th>Score</th><th>Review status</th><th>Draft</th></tr></thead><tbody>${rows.map((r,i)=>`<tr><td><div class="domain">${esc(r.domain)}</div><div class="rationale">${esc(r.assessment.rationale)}</div></td><td style="width:28%"><div class="track"><div class="bar ${r.qualified?"":"gray"}" style="width:${r.assessment.score}%"></div></div></td><td><strong>${r.assessment.score}/100</strong></td><td><span class="status ${r.qualified?"":"rejected"}">${r.qualified?"Needs review":"Rejected"}</span></td><td>${r.qualified?`<button data-draft="${i}">Open draft</button>`:"—"}</td></tr>`).join("")}</tbody></table><div class="note">Drafts are not outreach activity. No messages have been sent, and no backlinks or referrals are claimed. Errors: ${errors.length}.</div></section>`;
  document.querySelectorAll("[data-draft]").forEach(b=>b.addEventListener("click",()=>{selected=Number(b.dataset.draft);switchView("drafts")}));
 }else{
  const d=queue[selected];
  $("view").innerHTML=d?`<section class="layout"><article class="panel"><div class="heading"><h2>Draft queue</h2><p>Select a qualified prospect</p></div><div class="draft-list">${queue.map((q,i)=>`<button data-select="${i}" aria-current="${i===selected}">${esc(q.domain)} · ${q.assessment.score}/100</button>`).join("")}</div><div class="section-space"><h3>Source evidence</h3><div class="quote">${esc(d.evidence.quote)}</div><p>${esc(d.evidence.angle)}</p></div></article><article class="panel"><div class="heading"><h2>Outreach draft</h2><p>Needs human review · Not sent</p></div><label>Prospect</label><p class="detail domain">${esc(d.domain)}</p><div class="section-space"><label>Subject</label><p class="detail"><strong>${esc(d.pitch.subject)}</strong></p></div><div class="section-space"><label>Draft message</label><p class="detail">${esc(d.pitch.body)}</p></div><div class="note">Review the evidence and publisher guidelines before using any draft.</div></article></section>`:"<section class='panel'><h2>No qualified prospects</h2><p>Run the fixture with a lower threshold to inspect drafts.</p></section>";
  document.querySelectorAll("[data-select]").forEach(b=>b.addEventListener("click",()=>{selected=Number(b.dataset.select);render()}));
 }
}
function switchView(next){view=next;document.querySelectorAll("[data-view]").forEach(b=>b.setAttribute("aria-selected",String(b.dataset.view===view)));render()}
async function request(run=false){
 if(run&&!$("threshold").reportValidity())return;
 $("run").disabled=true;$("status").textContent=run?"Executing Python fixture…":"Loading fixture…";
 try{const n=run?Number($("threshold").value):60,res=await fetch(run?"/api/run":"/api/sample",run?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({threshold:n})}:{});
 if(!res.ok)throw Error("Fixture request failed");report=await res.json();threshold=n;selected=0;render();$("status").textContent=run?"Offline qualification complete":"Bundled fixture loaded";
 }catch(e){$("status").textContent=e.message;$("status").classList.add("error")}finally{$("run").disabled=false}
}
document.querySelectorAll("[data-view]").forEach(b=>b.addEventListener("click",()=>switchView(b.dataset.view)));$("run").addEventListener("click",()=>request(true));request();
