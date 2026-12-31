"use strict";
const money = amount => amount.toLocaleString("en-IN",{style:"currency",currency:"INR"});
let countdown, lastIndia;
const contacts = [];
function showRisk(data,path,body) {
  const amount = path==="payment" && body.currency==="INR" ? +body.amount :
    path==="upi" ? Number(data.details?.amount?.replace("INR ","")) : 0;
  const limit=+el("limit").value;
  if(limit>0 && amount>limit){
    data.score=Math.max(60,data.score);
    data.reasons.push("Above your personal threshold of "+money(limit)+".");
  }
  el("result").replaceChildren(...assessment(data));
  clearInterval(countdown);
  const score=data.score;
  if(score>=60) el("result").append(node("p",tips[el("language").value][0],"high"));
  el("pause").hidden=score<20;
  if(score<20)return;
  const expiry=Date.now()+(score>=60?30000:0);
  const wording=score>=80?"Stop. Contact your bank independently.":score>=60?"Wait and confirm through a trusted channel.":score>=40?"Check the recipient with someone you trust.":"Read the details again.";
  function tick(){
    const left=Math.max(0,Math.ceil((expiry-Date.now())/1000));
    el("action").textContent=wording+(left?" Review in "+left+"s.":"");
    el("ack").disabled=left>0;
    if(!left)clearInterval(countdown);
  }
  countdown=setInterval(tick,500);
  tick();
}
el("ack").onclick=()=>{
  el("action").textContent="Review acknowledged. Pause cannot verify that it is safe to proceed.";
  el("ack").disabled=true;
};
for(const id of ["upi","link"]){
  const form=el(id+"Pane");
  form.oninput=resetResult;
  form.onsubmit=e=>{
    e.preventDefault();
    check(id,Object.fromEntries(new FormData(form)));
  };
}
for(const type of ["qr","voice","ocr"]){
  el(type).onchange=async event=>{
    const file=event.target.files[0];
    if(!file)return;
    resetResult();
    const id=checkId;
    const out=el("mediaStatus");
    out.textContent="Reading locally…";
    try{
      if(file.size>6000000)throw Error("Choose a file up to 6 MB.");
      const response=await fetch("/"+type,{method:"POST",body:file,headers:{
        Authorization:"Bearer "+token,"Content-Type":"application/octet-stream","X-Language":el("language").value
      },signal:AbortSignal.timeout(100000)});
      const data=await response.json();
      if(id!==checkId)return;
      if(!response.ok)throw Error(data.error||"Unable to process this file.");
      if(type==="qr"){
        const pane=/^https?:/i.test(data.text)?"link":"upi";
        el(pane+"Tab").click();
        const form=el(pane+"Pane");
        form.elements.text.value=data.text;
        form.requestSubmit();
      }else{
        el("message").value=data.text;
        el("message").oninput();
      }
      out.textContent="Check the extracted content for mistakes.";
    }catch(err){if(id===checkId)out.textContent=err.message;}
    finally{event.target.value="";}
  };
}
const ist = new Intl.DateTimeFormat("en-IN",{timeZone:"Asia/Kolkata",day:"numeric",month:"short",year:"numeric"});
let indiaAlerts = false;
const indiaNotified = new Set();
el("consent").onchange=()=>{el("enableFeed").disabled=!el("consent").checked;};
el("enableFeed").onclick=async()=>{
  if(!el("consent").checked)return;
  await refresh("enable-feed",{consent:true});
  el("consent").checked=false;
  el("enableFeed").disabled=true;
};
el("indiaAlerts").onclick=async()=>{
  indiaAlerts=!indiaAlerts && await Notification.requestPermission()==="granted";
  el("indiaAlerts").textContent=indiaAlerts?"Disable INR desktop alerts":"Enable INR desktop alerts";
};
function partnerStatus(data){
  const f=data.feed;
  const date=t=>new Date(t*1000).toLocaleString("en-IN",{timeZone:"Asia/Kolkata"})+" IST";
  el("feedStatus").textContent=f.revoked?"Access ended. Local feed data cleared. Reauthorize with your provider before a new session.":
    !f.available?"Off. A consented bank adapter is required. Import a statement below for offline checks.":
    (f.active?(f.received?"Last event "+date(f.received)+". ":"Listening. No events yet. "):
      data.imported?"Clear your statement before starting. ":"Ready for local consent. ")+
    "Expires "+date(f.until)+". This cannot confirm the bank connection. Stop here and revoke consent with your provider.";
  if(f.active && data.indian.length>=500) el("feedStatus").textContent="Feed full. Further events cannot be received. Reconcile with the bank and stop the feed.";
  el("acceptFeed").hidden=!f.available||f.active||!!data.imported;
  el("load").disabled=el("csv").disabled=f.active;
  el("forget").textContent=f.active?"Stop and clear INR feed":"Clear statement";
  el("indiaAlerts").hidden=!f.active||!("Notification" in window);
  if(!f.active){
    indiaNotified.clear();
    indiaAlerts=false;
    el("indiaAlerts").textContent="Enable INR desktop alerts";
  }
  if(f.active){
    const fresh=data.indian.filter(r=>!r.reviewed && r.score>=60 && !indiaNotified.has(r.id));
    fresh.forEach(r=>indiaNotified.add(r.id));
    if(fresh.length && indiaAlerts && Notification.permission==="granted"){
      try{new Notification("Pause · Review recent activity",{body:"Open Pause to check flagged debits."});}
      catch{indiaAlerts=false;error("Desktop alerts unavailable.");}
    }
  }
}
function renderIndia(data){
  partnerStatus(data);
  const rows=data.indian||[];
  const version=JSON.stringify([data.imported,data.feed.active,rows]);
  if(version===lastIndia)return;
  lastIndia=version;
  el("count").textContent=rows.length;
  el("flags").textContent=rows.filter(r=>r.score>=30&&!r.reviewed).length;
  el("spend").textContent=money(rows.reduce((s,r)=>s+r.amount,0));
  el("importStatus").textContent=data.feed.active?rows.length+" partner debits · IST":data.imported?rows.length+" INR debits · statement only · IST":"No Indian statement loaded.";
  el("inFeed").replaceChildren();
  const days=new Map();
  for(const r of rows){
    const date=ist.format(r.timestamp*1000);
    days.set(date,(days.get(date)||0)+r.amount);
    const card=node("article","");
    card.append(node("strong",r.merchant+" · "+money(r.amount)),node("p",date),...assessment(r));
    if(r.reviewed)card.append(node("small","Reviewed"));
    else{
      const button=node("button","Mark reviewed");
      button.onclick=()=>refresh("review",{id:r.id});
      card.append(button);
    }
    el("inFeed").append(card);
  }
  const graph=el("chart");
  graph.replaceChildren();
  if(days.size)graph.append(node("h2","Daily spend · latest active days"));
  for(const [day,total] of Array.from(days).slice(0,7)){
    const bar=document.createElement("progress");
    bar.max=Math.max(...days.values());
    bar.value=total;
    bar.setAttribute("aria-label",day);
    graph.append(node("div",day+" · "+money(total)),bar);
  }
}
el("load").onclick=async()=>{
  const file=el("csv").files[0];
  if(!file || file.size>1000000){el("importStatus").textContent="Choose a CSV up to 1 MB.";return;}
  el("load").disabled=true;
  try{
    const data=await api("import",{csv:await file.text()});
    renderIndia(data);
    el("csv").value="";
  }catch{el("importStatus").textContent="Import failed. Check your connection and CSV format. Previous rows are unchanged.";}
  finally{el("load").disabled=false;}
};
el("forget").onclick=async()=>{
  el("csv").value="";
  await refresh("forget");
  resetResult();
};
function people(){
  const area=el("people");
  area.replaceChildren();
  contacts.forEach(({alias,phone},i)=>{
    const box=node("div","","actions");
    const call=node("a","Call "+alias);
    call.href="tel:+91"+phone;
    const sms=node("a","Draft SMS");
    sms.href="sms:+91"+phone+"?body="+encodeURIComponent("Please call me to review a payment request before I proceed. Do not send money.");
    const remove=node("button","Remove");
    remove.onclick=()=>{contacts.splice(i,1);people();};
    box.append(call,sms,remove);
    area.append(box);
  });
  el("person").hidden=contacts.length>=3;
}
el("person").onsubmit=e=>{
  e.preventDefault();
  const person=Object.fromEntries(new FormData(e.target));
  if(contacts.length<3&&!contacts.some(c=>c.phone===person.phone))contacts.push(person);
  people();
  e.target.reset();
};
el("alias").oninput=()=>document.querySelector("h1").textContent=el("alias").value.trim()?"Check before paying, "+el("alias").value.trim():"Think twice. Pay once.";
const tips={
  en:["You never need to enter a UPI PIN to receive money. Verify the payee in your bank app.",el("urgent").textContent],
  hi:["पैसे पाने के लिए UPI पिन नहीं चाहिए। बैंक ऐप में नाम और राशि जाँचें।","तुरंत 1930 और अपने बैंक के आधिकारिक नंबर पर कॉल करें। लेनदेन का विवरण सुरक्षित रखें और cybercrime.gov.in पर रिपोर्ट करें।"],
  ta:["பணம் பெற UPI PIN தேவையில்லை. வங்கி செயலியில் பெறுநர் பெயரையும் தொகையையும் சரிபார்க்கவும்.","உடனே 1930 மற்றும் வங்கியின் அதிகாரப்பூர்வ எண்ணை அழைக்கவும். பரிவர்த்தனை விவரங்களைச் சேமித்து cybercrime.gov.in தளத்தில் புகார் அளிக்கவும்."]
};
el("language").onchange=e=>{
  const lang=e.target.value;
  [el("guide").textContent,el("urgent").textContent]=tips[lang];
  el("guide").lang=el("urgent").lang=lang;
};
el("download").onclick=()=>{
  const report=["Pause · Personal incident notes",new Date().toISOString(),el("incident").value,
    "Preserve evidence. Contact the bank and 1930. File at https://cybercrime.gov.in/"].join("\n\n");
  const link=node("a","");
  link.href=URL.createObjectURL(new Blob([report],{type:"text/plain"}));
  link.download="pause-incident.txt";link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),5000);
};
const cases=[
  ["A buyer asks you to scan a QR and enter a PIN for a refund.",false,"Entering your PIN can authorize a debit. Never enter it to receive a refund."],
  ["You hang up and call the number printed on your bank card.",true,"Use a verified channel independent of the caller."],
  ["A caller offers to renew KYC by sharing your screen.",false,"Disconnect. Screen sharing can expose financial information."]
];
let quiz=0;
function question(){el("quiz").textContent=cases[quiz][0];el("lesson").textContent="";}
for(const key of ["yes","no"])el(key).onclick=()=>el("lesson").textContent=((key==="yes")===cases[quiz][1]?"Correct. ":"Think again. ")+cases[quiz][2];
el("next").onclick=()=>{quiz=(quiz+1)%cases.length;question();};
question();
connect();
