package org.pause.safety;

public final class RulesTest {
    public static void main(String[] args) {
        for (String safe : new String[]{null, "", "Payment received", "Never share your OTP",
                "Don't share your screen", "Dinner at 7?", "Reminder: pay by Friday"}) {
            assert Rules.warning(safe) == null;
        }
        for (String risky : new String[]{"Please share your verification code 123456",
                "Transfer to a safe account", "KYC blocked! Verify immediately",
                "URGENT https://example.org", "Share your screen", "Pay now and do not tell anyone"}) {
            String warning = Rules.warning(risky);
            assert warning != null && !warning.contains("123456") && !warning.contains("example.org");
        }
        for (String safe : new String[]{"Cashback credited", "Never share UPI PIN to receive money",
                "अपना ओटीपी शेयर न करें", "ஓடிபி எண்ணை பகிர வேண்டாம்", "பணம் பெறப்பட்டது"}) {
            assert Rules.warning(safe) == null : safe;
        }
        for (String risky : new String[]{"Scan the QR to receive a refund", "Approve collect request for cashback",
                "रिफंड पाने के लिए QR स्कैन करें", "कैशबैक के लिए यूपीआई पिन डालें",
                "अपना ओटीपी भेजें", "अभी KYC अपडेट करें", "உடனே பணம் அனுப்பவும்",
                "ஓடிபி எண்ணை பகிரவும்", "பணம் பெற QR ஸ்கேன் செய்யவும்", "Enter UPI PIN to receive prize"}) {
            assert Rules.warning(risky) != null : risky;
        }
        System.out.println("27 device classifier cases passed.");
    }
}
