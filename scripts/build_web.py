"""Build the serverless Pause demo from the local UI and Python rules."""

import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def source(name):
    return (root / "live" / name).read_text()


modules = {
    k: source(k + ".py") for k in ["india", "risk", "partner", "sandbox", "statements"]
}
modules["__init__"] = ""
modules["bank"] = "def configured(): return False"
modules["model"] = (
    source("__main__.py")
    .split("class LocalServer")[0]
    .replace("from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer", "")
    .replace("india, media, statements", "india, statements")
)

html = source("index.html").split('<script src="/ui.js">')[0]
html = html.replace(
    '<link rel="stylesheet" href="/ui.css">', "<style>" + source("ui.css") + "</style>"
)
html = html.replace(
    '<link rel="stylesheet" href="/sandbox.css">',
    "<style>"
    + source("sandbox.css")
    + """
[hidden],#partner,section:has(#badge),label:has(input[type=file]:not(#csv)),#textPane>small {display:none!important}
#loading{margin:5vh auto;width:min(92%,650px)}
</style><body><div id="loading" role="status"><h1>Pause</h1>Loading the banking sandbox… Keep this tab open while the browser downloads the Python runtime.</div><div id="app" hidden>""",
)
html = (
    html.replace("UPI / QR", "UPI")
    .replace("Indian bank activity", "Sample statement activity")
    .replace("End session", "Reset tab")
)
html = html.replace(
    '<main id="check">',
    '<main id="check"><p>Browser demo · Use fictional data only. Reload to erase this session.</p>',
)
ui = source("ui.js")
ui = (
    ui[: ui.index("const token")]
    + "const token = true;\n"
    + ui[ui.index("function node") :]
)
ui = ui[: ui.index("async function api")] + ui[ui.index("function assessment") :]
tools = source("tools.js")
tools = (
    tools[: tools.index('for(const type of ["qr"')]
    + tools[tools.index("const ist =") :]
)
html += (
    """</div>
<script src="https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js"></script>
<script>
async function boot() {
  const py = await loadPyodide();
  py.FS.mkdir("live");
  const modules = """
    + json.dumps(modules).replace("<", "\\u003c")
    + """;
  for(const [name,code] of Object.entries(modules)) py.FS.writeFile("live/"+name+".py",code);
  py.runPython(`
import json
from live.model import Monitor
monitor = Monitor()
def dispatch(request):
    path, body = json.loads(request)
    monitor.sandbox.tick()
    return json.dumps(monitor.action('/'+path,body))
`);
  const dispatch = py.globals.get("dispatch");
  async function api(path, body={}) {
    if (path === "quit") return location.reload();
    try { return JSON.parse(dispatch(JSON.stringify([path,body]))); }
    catch { throw Error("Check your inputs or reset the simulation."); }
  }
"""
    + ui
    + tools
    + source("sandbox.js")
    + """
  window.watchSandbox = (render, onError) => {
    let active = true, last;
    async function update(){
      try {
        const state = await api("sandbox/status");
        const key = JSON.stringify({...state,sequence:0});
        if(active && key !== last) render(state);
        last = key;
      } catch { if(active) onError(); }
    }
    update();
    const timer = setInterval(update,500);
    return () => {active=false; clearInterval(timer);};
  };
  function route(){
    const active = location.hash === "#sandbox";
    el("check").hidden = active;
    window.sandboxVisible(active);
    if(active) window.scrollTo(0,0);
    else el(location.hash.slice(1))?.scrollIntoView();
  }
  window.addEventListener("hashchange",route);
  if (!location.hash) history.replaceState(null,"","#sandbox");
  el("app").hidden=false;
  route();
  el("loading").remove();
}
boot().catch(err=>{
  console.error(err);
  document.getElementById("loading").textContent="Could not load Pause. Check your connection and reload.";
});
</script>"""
)
(root / "docs/index.html").write_text(html)
