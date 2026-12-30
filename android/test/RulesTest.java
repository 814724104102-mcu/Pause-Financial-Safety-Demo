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
        System.out.println("12 device classifier cases passed.");
    }
}
