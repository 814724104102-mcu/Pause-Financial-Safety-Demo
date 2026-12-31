// Warning text is constant. No URL, message, token or query value appears in the output.
export function inspect(address, selection = "") {
  const warnings = new Set();
  let url;
  try { url = new URL(address); } catch { return null; }
  if (!["https:", "http:", "upi:"].includes(url.protocol)) return null;
  if (url.username || url.password) warnings.add("This link embeds account information, which can hide the real destination.");
  if (url.protocol === "http:") warnings.add("This connection is not encrypted. Do not enter bank details.");
  if (url.hostname.split(".").some(label => label.startsWith("xn--")))
    warnings.add("Internationalized domain. Compare the spelling with the official bank address.");
  if (["bit.ly", "t.co", "tinyurl.com", "is.gd", "cutt.ly", "rb.gy"].includes(url.hostname))
    warnings.add("Short link. Its final destination is hidden.");
  if (url.protocol === "upi:" && url.hostname === "pay")
    warnings.add("This UPI link can initiate a payment. Confirm the payee and amount in your own banking app.");

  let path = url.pathname.slice(0, 2048);
  try { path = decodeURIComponent(path); } catch { /* Preserve malformed paths. */ }
  const location = (url.hostname + " " + path).replace(/[-_./]/g, " ");
  const text = (selection.slice(0, 4096) + " " + location)
    .normalize("NFKC").toLowerCase().replace(/[\u200B-\u200D\uFEFF]/gu, "").replace(/\s+/gu, " ");
  const caution = /\b(never|don't|do not|avoid)\b|नहीं| न करें| न दें| न बताएं|வேண்டாம்|தீர்கள்|கூடாது/u.test(text);
  if (!caution && /receive|cashback|refund|reward|prize|पैसे पाने|प्राप्त|रिफंड|कैशबैक|इनाम|பெற|பரிசு|கேஷ்பேக்/u.test(text)
      && /upi ?pin|enter (your )?pin|collect request|scan.{0,24}qr|qr.{0,24}scan|स्कैन|पिन|ஸ்கேன்|பின் எண்/u.test(text))
    warnings.add("A UPI PIN authorizes money going out. Never enter it to receive funds.");
  if (!caution && /\b(share|tell|send|forward)\b|शेयर|साझा|भेज|बता|அனுப்ப|பகிர|சொல்ல/u.test(text)
      && /\b(otp|pin|verification code|passcode)\b|ओटीपी|पिन|ஓடிபி|பின் எண்/u.test(text))
    warnings.add("Possible request for a secret. Never disclose a PIN or OTP.");
  if (/urgent|immediately|suspend|blocked|expire|right now|अभी|तुरंत|ब्लॉक|बंद हो|உடனே|அவசர|முடக்க/u.test(text)
      && /kyc|upi|pay|verify|transfer|केवाईसी|खाता|बैंक|भुगतान|पैसे|பணம்|வங்கி|கணக்கு/u.test(text))
    warnings.add("Time pressure around a financial request. Verify it directly in your bank app.");
  if (!caution && /anydesk|share your screen|remote access|screen shar|स्क्रीन शेयर|திரையைப் பகிர/u.test(text))
    warnings.add("Possible screen-sharing request. Keep financial activity private.");
  if (/digital arrest|डिजिटल अरेस्ट|டிஜிட்டல் கைது/u.test(text))
    warnings.add("Digital arrest threats are a scam tactic. Do not transfer money to avoid arrest.");
  return Array.from(warnings);
}
