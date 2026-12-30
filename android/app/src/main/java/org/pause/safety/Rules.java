package org.pause.safety;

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

    static String warning(String message) {
        if (message == null) return null;
        String text = message.substring(0, Math.min(4096, message.length())).replaceAll("\\s+", " ");
        if (CODE.matcher(text).find() && SECRET.matcher(text).find() && !CAUTION.matcher(text).find())
            return "Possible code request. Never disclose a PIN or one-time code.";
        if (ACCESS.matcher(text).find() && !CAUTION.matcher(text).find())
            return "Possible remote access request. Keep your screen private.";
        if (PAYMENT.matcher(text).find() && SECRECY.matcher(text).find())
            return "Possible pressure to move funds secretly. Call your bank independently.";
        if (PRESSURE.matcher(text).find() && (PAYMENT.matcher(text).find() || LINK.matcher(text).find()))
            return "Urgent request. Check your banking app independently before acting.";
        return null;
    }
}
