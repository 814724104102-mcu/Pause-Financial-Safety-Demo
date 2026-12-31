"use strict";
const el = id => document.getElementById(id);
const token = location.hash.slice(1);
history.replaceState(null, "", "/");
function node(tag, text, className = "") {
  const item = document.createElement(tag);
  item.textContent = text;
  item.className = className;
  return item;
}
function error(text) {
  el("error").hidden = !text;
  el("error").textContent = text;
}
async function api(path, body = {}) {
  const response = await fetch("/"+path, {
    method:"POST", headers:{"Content-Type":"application/json", Authorization:"Bearer "+token},
    body:JSON.stringify(body), signal:AbortSignal.timeout(6000)
  });
  if(response.status===403) lockScreen();
  if (!response.ok) throw Error(response.status===400 ? "Check your inputs or bank configuration." : "Reopen the private URL printed by Pause.");
  return response.json();
}
function assessment(data) {
  const high = data.score >= 60, review = data.score >= 30;
  const heading = high ? "High concern" : review ? "Review" : "Few signals";
  const score = node("span",heading+" · "+data.score+"/100","score "+(high?"high":review?"review":"low"));
  const list = node("ul","");
  data.reasons.forEach(reason => list.append(node("li",reason)));
  const details = node("div","");
  for(const [key,value] of Object.entries(data.details||{})) details.append(node("p",key+" · "+value));
  return [score,details,list,node("p",data.advice)];
}

let checkId = 0, timer;
function resetResult() {
  clearTimeout(timer);
  checkId++;
  clearInterval(countdown);
  el("pause").hidden=true;
  el("result").textContent = "Waiting for a request.";
}
async function check(path, body) {
  const current = ++checkId;
  try {
    const data = await api(path,body);
    if (current === checkId) showRisk(data,path,body);
  } catch (err) {
    if (current === checkId) el("result").textContent = err.message;
  }
}
el("message").oninput = () => {
  resetResult();
  const message = el("message").value.trim();
  if (message) timer = setTimeout(() => check("check",{message}),250);
};
el("payPane").oninput = resetResult;
el("payPane").onsubmit = e => {
  e.preventDefault();
  check("payment", Object.fromEntries(new FormData(e.target)));
};
el("clear").onclick = () => {
  el("message").value = "";
  for (const id of ["payPane","upiPane","linkPane"]) el(id).reset();
  el("mediaStatus").textContent="";
  el("ocr").value=el("voice").value="";
  resetResult();
};
for (const tab of ["text","pay","upi","link"]) {
  el(tab+"Tab").onclick = () => {
    for (const id of ["text","pay","upi","link"]) {
      el(id+"Pane").hidden = id !== tab;
      el(id+"Tab").setAttribute("aria-pressed",id === tab);
    }
    resetResult();
    el("mediaStatus").textContent="";
    if (tab === "text") el("message").oninput();
  };
}

let failures=0;
let enabled = false, alerts = false, previous = "", requestId = 0;
const notified = new Set();
function render(data) {
  renderIndia(data);
  enabled = data.enabled;
  el("badge").textContent = !enabled ? "Off" : data.error ? "Stale" : data.last ? "Monitoring" : "Starting";
  el("toggle").textContent = enabled ? "Stop and clear" : "Start monitoring";
  el("toggle").disabled = !data.configured;
  el("alerts").disabled = !enabled || !("Notification" in window);
  if (!enabled) {
    alerts = false;
    notified.clear();
    el("alerts").textContent = "Enable desktop alerts";
  }
  const last = data.last ? "Last successful sync "+new Date(data.last*1000).toLocaleTimeString()+". " : "";
  el("status").textContent = !data.configured ? "No bank configured. Follow the Monzo setup guide in docs/bank.md." :
    !enabled ? "Monzo configured. Start to read recent debits." :
    data.error ? data.error+" "+last+"Retry in "+data.wait+"s." :
    last+"Next check in "+data.wait+"s · "+data.items.length+" debits · "+
      data.items.filter(r=>!r.reviewed && r.score>=30).length+" for review";
  const key = JSON.stringify(data.items);
  if (key===previous) return;
  previous = key;
  el("feed").replaceChildren();
  let warn = false;
  for (const item of data.items) {
    const card = node("article","");
    const title = node("div","","row");
    title.append(node("strong",item.merchant),node("strong","£"+item.amount.toFixed(2)));
    card.append(title,node("p",new Date(item.timestamp*1000).toLocaleString()),...assessment(item));
    if (item.reviewed) card.append(node("small","Reviewed in Pause"));
    else {
      const review = node("button","Mark reviewed");
      review.onclick = () => refresh("review",{id:item.id});
      card.append(review);
    }
    el("feed").append(card);
    if (!item.reviewed && item.score>=60 && !notified.has(item.id)) {
      notified.add(item.id);
      warn = true;
    }
  }
  if (warn && alerts && Notification.permission === "granted") {
    try { new Notification("Pause · Review unusual activity",{body:"Open your local dashboard to review."}); }
    catch { error("Desktop alerts unavailable. Keep this tab open."); }
  }
}
async function refresh(action="status",body={}) {
  const current = ++requestId;
  try {
    const data = await api(action,body);
    if (action === "stop") el("clear").click();
    if (current!==requestId) return;
    failures=0;
    error("");
    render(data);
  } catch(err) {
    if (current!==requestId) return;
    if(!el("badge"))return;
    if(action==="status" && ++failures>=3){
      lockScreen("Connection lost. This tab was cleared. Verify server status at the terminal.");
      return;
    }
    el("feedStatus").textContent = "Session unavailable. Check the local server.";
    el("badge").textContent = "Offline";
    el("status").textContent = "Monitoring status unavailable. Check your local server.";
    error(err.message);
  }
}
el("toggle").onclick = () => refresh(enabled?"stop":"start");
el("alerts").onclick = async () => {
  alerts = !alerts && (await Notification.requestPermission()) === "granted";
  el("alerts").textContent = alerts ? "Disable desktop alerts" : "Enable desktop alerts";
  if (!alerts && Notification.permission !== "granted") error("Desktop notifications were not allowed.");
};
function lockScreen(reason="Session closed. Restart Pause from the terminal to reconnect."){
  window.sandboxVisible?.(false);
  clearTimeout(timer);
  clearInterval(countdown);
  contacts.length=0;
  previous=lastIndia="";
  document.body.replaceChildren(node("main",reason));
}
el("quit").onclick=async()=>{
  try {await api("quit"); lockScreen();}
  catch {error("Close the server with Ctrl+C in your terminal.");}
};
function connect(){
if (token) {
  refresh();
  setInterval(()=>{if(el("badge"))refresh();},3000);
} else error("Open the full private URL from the terminal to connect.");
}
