"use strict";
(() => {
  const root = el("sandbox");
  root.innerHTML = `
    <div class="row"><span class="eyebrow">SIMULATED BANKING</span><span id="sbState">Connecting…</span></div>
    <h1>Banking sandbox</h1>
    <p>Fictional accounts and transactions only. No money moves. Never enter real banking details.</p>
    <p id="sbError" class="high" role="alert"></p>
    <div id="sbOpen" hidden>
      <div>
        <h2>Connect a demo account</h2>
        <p>See how Pause responds to everyday spending and suspicious payments. Revoke access at any time.</p>
        <label>Choose an account<select id="sbAccount"></select></label>
        <label class="sb-check"><input type="checkbox" id="sbConsent"> I allow Pause to read this simulated balance and transaction feed for risk checks and spending analysis for up to 15 minutes or until I revoke access.</label>
        <button id="sbGrant" class="primary" disabled>Grant demo access</button>
      </div>
      <aside class="sb-bank"><span>DEMO &nbsp; / &nbsp; UPI</span><strong id="sbName"></strong><span id="sbVpa"></span><small>Fictional account</small></aside>
    </div>
    <div id="sbLive" hidden>
      <div class="sb-layout">
        <div class="sb-bank">
          <span id="sbLinked"></span>
          <small>Available balance</small><strong id="sbBalance"></strong>
          <div class="row"><small id="sbExpiry"></small><button id="sbRevoke">Revoke access</button></div>
        </div>
        <div class="sb-panel">
          <h2>Simulate activity</h2>
          <div class="sb-control"><label>Feed speed<select id="sbInterval">
            <option value="2">Every 2 seconds</option><option value="5">Every 5 seconds</option><option value="10">Every 10 seconds</option>
          </select></label><button class="primary" id="sbStart">Start feed</button><button id="sbPause">Pause feed</button></div>
          <div class="sb-control"><label>One-off scenario<select id="sbScenario"></select></label>
          <button id="sbInject">Simulate</button></div>
        </div>
      </div>
      <div class="stats">
        <div>Feed spending<strong id="sbTotal"></strong></div>
        <div>Transactions<strong id="sbCount"></strong></div>
        <div>Open alerts<strong id="sbPending"></strong></div>
      </div>
      <div class="sb-layout">
        <div class="sb-panel"><h2>Spending by category</h2><div id="sbChart"></div></div>
        <div class="sb-panel"><h2>Risk alerts</h2>
          <small id="sbAnnounce" role="status"></small><div id="sbAlerts"></div>
        </div>
      </div>
      <div class="row sb-title"><h2>Transaction feed</h2>
        <button id="sbReset">Reset simulation</button></div>
      <p>Newest 100 transactions · Times in IST · Scores indicate warning signs, not proof of fraud.</p>
      <div id="sbFeed"></div>
    </div>`;
  const currency = new Intl.NumberFormat("en-IN", {style:"currency",currency:"INR",minimumFractionDigits:2});
  const date = new Intl.DateTimeFormat("en-IN", {day:"numeric",month:"short",hour:"numeric",minute:"2-digit",second:"2-digit",timeZone:"Asia/Kolkata"});
  const money = n => currency.format(n);
  const write = (id, value) => {
    if (el(id).textContent !== String(value)) el(id).textContent = value;
  };
  let state, stop, clock, busy = false, generation = 0;
  function choices(id, list) {
    const select = el(id);
    if (select.dataset.list === JSON.stringify(list)) return;
    select.dataset.list = JSON.stringify(list);
    select.replaceChildren(...list.map(x => new Option(x.name,x.id)));
  }
  function preview() {
    const chosen = state.accounts.find(a => a.id === el("sbAccount").value);
    write("sbName", chosen?.name || "");
    write("sbVpa", chosen?.vpa || "");
    el("sbGrant").disabled = busy || !chosen || !el("sbConsent").checked;
  }
  function countdown() {
    if (!state?.account) return;
    const left = Math.max(0,Math.ceil(state.expires-Date.now()/1000));
    write("sbExpiry", left ? "Consent expires in " + Math.floor(left/60) + ":" + String(left%60).padStart(2,"0") : "Consent expired");
    if (!left) {
      el("sbLive").hidden = true;
      write("sbState","Consent expired");
    }
  }
  function transaction(item, alert) {
    const row = node("article","","sb-tx");
    const head = node("div","","row");
    head.append(node("strong",item.merchant),node("strong",money(item.amount)));
    const risk = item.score >= 60 ? "high" : item.score >= 30 ? "review" : "low";
    const meta = node("div","","row");
    meta.append(node("small",item.category+" · "+date.format(item.timestamp*1000)),
      node("span",(item.reviewed?"Reviewed · ":"")+item.score+"/100","score "+risk));
    row.append(head,meta);
    const details = node("details","");
    details.open = alert;
    const reasons = node("ul","");
    item.reasons.forEach(reason => reasons.append(node("li",reason)));
    details.append(node("summary","Risk assessment"),reasons,node("p",item.advice));
    row.append(details);
    if (alert) {
      const review = node("button","Mark reviewed");
      review.dataset.review = item.id;
      review.onclick = () => command("review",{id:item.id});
      row.append(review);
    }
    return row;
  }
  // Keep expanded details, keyboard focus and scroll position across updates.
  function reconcile(id, items, alert) {
    const list = el(id);
    const existing = new Map(Array.from(list.children,child => [child.dataset.key,child]));
    let cursor = list.firstElementChild;
    for (const item of items) {
      const key = item.id + ":" + item.reviewed;
      const card = existing.get(key) || transaction(item,alert);
      card.dataset.key = key;
      if (card !== cursor) list.insertBefore(card,cursor);
      cursor = card.nextElementSibling;
      existing.delete(key);
    }
    existing.forEach(card => card.remove());
  }
  function analytics(items) {
    const amounts = new Map();
    let total = 0;
    for (const x of items) {
      total += x.amount;
      amounts.set(x.category,(amounts.get(x.category)||0)+x.amount);
    }
    write("sbTotal",money(total));
    write("sbCount",items.length);
    const chart = el("sbChart");
    chart.replaceChildren();
    if (!items.length) chart.append(node("p","Start the feed or simulate a transaction to see spending."));
    for (const [name,value] of [...amounts].sort((a,b)=>b[1]-a[1])) {
      const line = node("div","","row");
      line.append(node("span",name),node("span",money(value)));
      const bar = node("progress","");
      bar.max = total || 1;
      bar.value = value;
      bar.setAttribute("aria-label",name);
      chart.append(line,bar);
    }
    const alerts = items.filter(x => x.score >= 30 && !x.reviewed);
    write("sbPending",alerts.length);
    write("sbAnnounce",alerts.length ? alerts.length+" pending · Latest from "+alerts[0].merchant+" · "+money(alerts[0].amount) : "No pending alerts. Scores of 30 or above appear here.");
    reconcile("sbAlerts",alerts,true);
    reconcile("sbFeed",items,false);
  }
  function render(next) {
    if (state && next.sequence <= state.sequence) return;
    const fresh = state?.account !== next.account;
    state = next;
    write("sbState",next.account ? (next.running?"● Live feed":"Feed paused") : "Disconnected");
    el("sbOpen").hidden = !!next.account;
    el("sbLive").hidden = !next.account;
    choices("sbAccount",next.accounts);
    if (fresh) {
      el("sbConsent").checked = false;
      el("sbFeed").replaceChildren();
      el("sbAlerts").replaceChildren();
    }
    preview();
    if (!next.account) {
      write("sbBalance","");
      write("sbLinked","");
      analytics([]);
      return;
    }
    choices("sbScenario",next.scenarios);
    const linked = next.accounts.find(a => a.id === next.account);
    write("sbLinked",linked ? linked.name+" · "+linked.vpa : "Demo account");
    write("sbBalance",money(next.balance));
    if (fresh || next.running) el("sbInterval").value = next.interval;
    el("sbInterval").disabled = next.running;
    el("sbStart").hidden = next.running;
    el("sbPause").hidden = !next.running;
    analytics(next.items);
    countdown();
  }
  async function command(name, payload = {}) {
    if (busy || root.hidden) return;
    const current = generation;
    busy = true;
    root.inert = true;
    write("sbError","");
    try {
      const result = await api("sandbox/"+name,payload);
      if (generation === current) render(result);
    } catch (err) {
      if (generation === current) write("sbError",err.message);
    } finally {
      busy = root.inert = false;
      if (state) preview();
    }
  }
  el("sbAccount").onchange = el("sbConsent").onchange = preview;
  el("sbGrant").onclick = () => {
    if (el("sbConsent").checked) command("grant",{account:el("sbAccount").value,consent:true});
  };
  el("sbStart").onclick = () => command("start",{interval:Number(el("sbInterval").value)});
  el("sbInject").onclick = () => command("inject",{scenario:el("sbScenario").value});
  for (const name of ["Pause","Reset","Revoke"]) el("sb"+name).onclick = () => command(name.toLowerCase());
  window.sandboxVisible = visible => {
    const current = ++generation;
    stop?.();
    stop = null;
    clearInterval(clock);
    root.hidden = !visible;
    state = null;
    el("sbOpen").hidden = el("sbLive").hidden = true;
    write("sbError","");
    write("sbState","Connecting…");
    if (!visible) return;
    clock = setInterval(countdown,1000);
    stop = window.watchSandbox(data => {
      if (generation === current) render(data);
    }, () => {
      if (generation === current) write("sbState","Reconnecting…");
    });
  };
})();
