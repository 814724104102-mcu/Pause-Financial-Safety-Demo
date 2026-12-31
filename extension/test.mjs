import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {inspect} from "./rules.mjs";
const manifest = JSON.parse(readFileSync(new URL("manifest.json", import.meta.url)));
assert.equal(manifest.manifest_version, 3);
assert.deepEqual(manifest.permissions, ["activeTab", "scripting"]);
for (const key of ["background", "host_permissions", "content_scripts"]) assert.ok(!(key in manifest));
for (const url of ["", "chrome://extensions/", "file:///etc", "javascript:void(0)"])
  assert.equal(inspect(url), null);
for (const url of ["http://example.org", "https://bit.ly/test", "https://bank.example@elsewhere.example/",
    "https://éxample.org", "https://example.org/update-kyc-urgent", "upi://pay?pa=user@bank"]) {
  assert.ok(inspect(url).length, url);
}
for (const text of ["", "Never share your OTP", "अपना ओटीपी शेयर न करें", "ஓடிபி எண்ணை பகிர வேண்டாம்", "Payment received"]) {
  assert.deepEqual(inspect("https://example.org/?token=secret", text), []);
}
for (const text of ["Enter UPI PIN to receive a refund", "Scan QR to receive cashback", "DIGITAL ARREST",
    "Sha\u200bre OTP 123456", "रिफंड पाने के लिए स्कैन करें", "ओटीपी भेजें", "तुरंत KYC अपडेट करें",
    "பணம் பெற QR ஸ்கேன் செய்யவும்", "ஓடிபி எண்ணை பகிரவும்", "உடனே பணம் அனுப்பவும்", "Install AnyDesk"]) {
  const result = inspect("https://example.org/", text);
  assert.ok(result.length, text);
  assert.ok(!result.join(" ").includes("123456"));
}
console.log("26 browser classifier cases and manifest privilege checks passed.");
