"use strict";
(() => {
  window.watchSandbox = (render, onError) => {
    const controller = new AbortController();
    const {signal} = controller;
    let timer;
    async function listen() {
      let delay = 200;
      let reader;
      try {
        const response = await fetch("/sandbox/stream", {
          method:"POST", headers:{"Content-Type":"application/json", Authorization:"Bearer "+token},
          body:"{}", signal
        });
        if (!response.ok) throw Error();
        reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        while (!signal.aborted) {
          const {done,value} = await reader.read();
          if (done) break;
          buffer += decoder.decode(value,{stream:true});
          const lines = buffer.split("\n");
          buffer = lines.pop();
          for (const line of lines) if (line && !signal.aborted) render(JSON.parse(line));
        }
      } catch {
        if (signal.aborted) return;
        delay = 1500;
        try {
          const snapshot = await api("sandbox/status");
          if (!signal.aborted) render(snapshot);
        } catch {
          if (!signal.aborted) onError();
        }
      } finally {
        reader?.cancel().catch(()=>{});
        if (!signal.aborted) timer = setTimeout(listen,delay);
      }
    }
    listen();
    return () => { clearTimeout(timer); controller.abort(); };
  };
  window.addEventListener("hashchange", () => {
    if (!el("sandbox")) return;
    const active = location.hash === "#sandbox";
    el("check").hidden = active;
    window.sandboxVisible(active);
    if (active) window.scrollTo(0,0);
    else el(location.hash.slice(1))?.scrollIntoView();
  });
})();
