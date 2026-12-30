package org.pause.safety;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Intent;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;

public final class Listener extends NotificationListenerService {
    static final String CHANNEL = "risk";
    private static final int ALERT = 42;
    // Activity and listener callbacks run on the main thread (API 27+).
    static boolean connected;
    static String selected;
    static int warnings;

    static boolean canWarn(NotificationManager manager) {
        NotificationChannel channel = manager.getNotificationChannel(CHANNEL);
        return manager.areNotificationsEnabled() && channel != null
            && channel.getImportance() != NotificationManager.IMPORTANCE_NONE;
    }

    static void stopSession(NotificationManager manager) {
        selected = null;
        warnings = 0;
        manager.cancel(ALERT);
    }

    @Override public void onListenerConnected() {
        connected = true;
    }

    @Override public void onListenerDisconnected() {
        connected = false;
        stopSession(getSystemService(NotificationManager.class));
    }

    @Override public void onDestroy() {
        onListenerDisconnected();
        super.onDestroy();
    }

    private static String field(Bundle extras, String key) {
        CharSequence value = extras.getCharSequence(key);
        return value == null ? "" : value.subSequence(0, Math.min(2048, value.length())).toString();
    }

    @Override public void onNotificationPosted(StatusBarNotification entry) {
        if (!connected || selected == null || !selected.equals(entry.getPackageName())
                || !android.os.Process.myUserHandle().equals(entry.getUser())) return;
        NotificationManager manager = getSystemService(NotificationManager.class);
        if (!canWarn(manager)) {
            stopSession(manager);
            return;
        }
        Bundle extras = entry.getNotification().extras;
        if (extras == null) return;
        String warning;
        try {
            warning = Rules.warning(field(extras, Notification.EXTRA_TITLE) + " "
                + field(extras, Notification.EXTRA_TEXT) + " " + field(extras, Notification.EXTRA_BIG_TEXT));
        } catch (RuntimeException malformed) {
            // Third-party notification extras may be malformed. Never log them.
            return;
        }
        if (warning == null) return;
        PendingIntent open = PendingIntent.getActivity(this, 0,
            new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP),
            PendingIntent.FLAG_IMMUTABLE);
        Notification alert = new Notification.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_pause)
            .setContentTitle("Pause and verify")
            .setContentText(warning)
            .setStyle(new Notification.BigTextStyle().bigText(warning))
            .setVisibility(Notification.VISIBILITY_SECRET)
            .setContentIntent(open)
            .setAutoCancel(true).build();
        try {
            manager.notify(ALERT, alert);
            warnings++;
        } catch (SecurityException revoked) {
            stopSession(manager);
        }
    }
}
