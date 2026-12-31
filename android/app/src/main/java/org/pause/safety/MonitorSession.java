package org.pause.safety;

import java.util.LinkedHashMap;
import java.util.Map;

/** Session state lives only in process memory and is confined to the main thread. */
final class MonitorSession {
    private static final long WINDOW_MS = 30_000L;
    private static final int CAPACITY = 64;
    private final Map<String, Long> recent = new LinkedHashMap<>();
    private String selected;
    private int uid = -1;
    private int warnings;

    String selected() { return selected; }
    int warnings() { return warnings; }

    boolean start(String packageName, int appUid, boolean permitted) {
        if (selected != null || !permitted || packageName == null || packageName.isEmpty()
                || appUid < 0) return false;
        selected = packageName;
        uid = appUid;
        return true;
    }

    void stop() {
        selected = null;
        uid = -1;
        warnings = 0;
        recent.clear();
    }

    boolean matches(String source, int sourceUid) {
        return selected != null && selected.equals(source) && uid == sourceUid;
    }

    // Never keep tags, full notification keys, matched terms, or message fingerprints.
    boolean record(int id, int tagHash, String category, long elapsedMs) {
        if (selected == null || category == null) return false;
        String key = id + ":" + tagHash + ":" + category;
        recent.values().removeIf(first -> elapsedMs - first >= WINDOW_MS);
        if (recent.containsKey(key)) return false;
        if (recent.size() >= CAPACITY) recent.remove(recent.keySet().iterator().next());
        recent.put(key, elapsedMs);
        warnings++;
        return true;
    }
}
