import { inspect } from "./rules.mjs";

async function check() {
  const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
  if (!tab?.url || !/^https?:/i.test(tab.url)) throw new Error();
  let selection = "";
  let scope = "URL only. Select ordinary page text before opening Pause to check it too.";
  try {
    const [frame] = await chrome.scripting.executeScript({
      target: {tabId: tab.id},
      func: () => {
        const focused = document.activeElement;
        if (focused?.matches("input, textarea") || focused?.isContentEditable) return "";
        return window.getSelection()?.toString().slice(0, 4096) || "";
      }
    });
    selection = frame.result || "";
    if (selection) scope = "URL and up to 4,096 selected characters checked locally.";
  } catch {
    scope = "URL only. Browser restrictions prevented checking selected text.";
  }
  const results = inspect(tab.url, selection);
  if (!results) throw new Error();
  document.querySelector("h1").textContent = results.length ? "Pause before acting" : "No matching rule";
  document.querySelector("#scope").textContent = scope + " This cannot establish safety.";
  for (const result of results) {
    const row = document.createElement("li");
    row.textContent = result;
    document.querySelector("ul").append(row);
  }
}

check().catch(() => {
  document.querySelector("h1").textContent = "Check unavailable";
  document.querySelector("#scope").textContent = "Open a regular HTTP or HTTPS tab and try again.";
});
