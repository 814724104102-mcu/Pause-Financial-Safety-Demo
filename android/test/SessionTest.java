package org.pause.safety;

public final class SessionTest {
    public static void main(String[] args) {
        MonitorSession s = new MonitorSession();
        assert !s.start("bank", 10, false);
        assert !s.start("", 10, true);
        assert !s.record(1, 11, "code", 0);
        assert s.start("bank", 10, true);
        assert !s.start("other", 11, true);
        assert !s.matches("other", 10);
        assert !s.matches("bank", 11);
        assert s.matches("bank", 10);
        assert s.record(1, 11, "code", 0);
        assert !s.record(1, 11, "code", 29_999);
        assert s.record(1, 11, "code", 30_000);
        assert s.record(1, 11, "pressure", 30_000);
        assert s.record(1, 12, "code", 30_000);
        assert s.warnings() == 4;
        s.stop();
        assert s.selected() == null && s.warnings() == 0;
        assert !s.matches("bank", 10);
        assert s.start("bank", 10, true);
        assert s.record(1, 11, "code", 30_001);
        for (int i = 2; i <= 65; i++) assert s.record(i, 11, "code", 30_002);
        assert s.record(1, 11, "code", 30_003);
        System.out.println("Session consent, isolation, deduplication, expiry, capacity and reset passed.");
    }
}
