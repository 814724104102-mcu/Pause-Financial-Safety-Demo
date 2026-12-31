package org.pause.safety;

import java.text.Normalizer;
import java.util.regex.Pattern;

/** Only constant descriptions leave this classifier. No message or matched substring is retained. */
public final class Rules {
    private Rules() {}
    private static Pattern words(String terms) {
        return Pattern.compile("\\b(?:" + terms + ")\\b", Pattern.CASE_INSENSITIVE);
    }

    private static final Pattern PRESSURE = words(
        "urgent|immediately|right now|last chance|suspend(?:ed)?|block(?:ed)?|expires? today");
    private static final Pattern PAYMENT = words(
        "pay|payment|transfer|send money|approve|collect request|verify|kyc|refund|upi");
    private static final Pattern LINK = Pattern.compile("https?://|www\\.|upi://", Pattern.CASE_INSENSITIVE);
    private static final Pattern SECRECY = words("keep (?:this|it) secret|do not tell|don't tell|safe account");
    private static final Pattern ACCESS = words("screen shar(?:e|ing)|share your screen|remote access|anydesk");
    private static final Pattern CODE = words("share|send|tell|forward");
    private static final Pattern SECRET = words("otp|pin|passcode|verification code|one.time (?:code|password)");
    private static final Pattern CAUTION = words("never|don't|do not|not to|avoid");

    // Avoid ASCII word boundaries for Hindi and Tamil combining marks and suffixes.
    private static final Pattern CREDIT = Pattern.compile(
        "refund|cashback|receive|prize|reward|रिफंड|कैशबैक|इनाम|प्राप्त|पैसे पाने|"
        + "பரிசு|திரும்பப்|பெற|ரீஃபண்ட்|கேஷ்பேக்");
    private static final Pattern AUTHORIZE = Pattern.compile(
        "upi[ -]?pin|enter (?:your )?pin|collect request|scan.{0,24}qr|qr.{0,24}scan|"
        + "पिन|स्कैन|कलेक्ट अनुरोध|பின் எண்|ஸ்கேன்|யுபிஐ பின்");
    private static final Pattern LOCAL_PRESSURE = Pattern.compile(
        "अभी|तुरंत|तुरन्त|बंद हो|ब्लॉक|जल्दी|உடனே|உடனடி|முடக்க|அவசர|விரைவாக");
    private static final Pattern LOCAL_MONEY = Pattern.compile(
        "पैसे|भुगतान|केवाईसी|यूपीआई|खाता|बैंक|பணம்|வங்கி|கணக்கு|கேஒய்சி|யுபிஐ");
    private static final Pattern LOCAL_SHARE = Pattern.compile(
        "भेज|बता|साझा|शेयर|பகிர|அனுப்ப|சொல்ல");
    private static final Pattern LOCAL_CODE = Pattern.compile(
        "ओटीपी|पिन|ஓடிபி|ஒருமுறை கடவுச்சொல்|பின் எண்");
    private static final Pattern LOCAL_CAUTION = Pattern.compile(
        "नहीं|मत | न करें| न दें| न बताएं| न भेजें|வேண்டாம்|தீர்கள்|கூடாது");

    static String warning(String message) {
        if (message == null) return null;
        String text = Normalizer.normalize(message.substring(0, Math.min(4096, message.length())),
            Normalizer.Form.NFKC).toLowerCase(java.util.Locale.ROOT)
            .replaceAll("[\\u200B-\\u200D\\uFEFF]", "").replaceAll("\\s+", " ");
        boolean caution = CAUTION.matcher(text).find() || LOCAL_CAUTION.matcher(text).find();
        if (!caution && CREDIT.matcher(text).find() && AUTHORIZE.matcher(text).find())
            return "Receiving money never requires a UPI PIN. Do not approve a collect request for a refund.";
        if (!caution && (CODE.matcher(text).find() || LOCAL_SHARE.matcher(text).find())
                && (SECRET.matcher(text).find() || LOCAL_CODE.matcher(text).find()))
            return "Possible code request. Never disclose a PIN or one-time code.";
        if (ACCESS.matcher(text).find() && !CAUTION.matcher(text).find())
            return "Possible remote access request. Keep your screen private.";
        if (PAYMENT.matcher(text).find() && SECRECY.matcher(text).find())
            return "Possible pressure to move funds secretly. Call your bank independently.";
        if ((PRESSURE.matcher(text).find() || LOCAL_PRESSURE.matcher(text).find())
                && (PAYMENT.matcher(text).find() || LINK.matcher(text).find() || LOCAL_MONEY.matcher(text).find()))
            return "Urgent request. Check your banking app independently before acting.";
        return null;
    }
}
