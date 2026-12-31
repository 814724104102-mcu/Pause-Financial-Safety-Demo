package org.pause.safety;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Intent;
import android.content.ComponentName;
import android.content.Context;
import android.os.Build;
import android.os.SystemClock;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;

public final class Listener extends NotificationListenerService {
    static final String CHANNEL = "risk";
    private static final int ALERT = 42;
    // Activity and listener callbacks run on the main thread (API 27+).
    static boolean connected;
    static final MonitorSession session = new MonitorSession();

    static boolean ready(Context context, NotificationManager manager) {
        try {
            if (!connected || !manager.areNotificationsEnabled()) return false;
            if (Build.VERSION.SDK_INT >= 33 && context.checkSelfPermission(
                    android.Manifest.permission.POST_NOTIFICATIONS)
                    != android.content.pm.PackageManager.PERMISSION_GRANTED) return false;
            NotificationChannel channel = manager.getNotificationChannel(CHANNEL);
            return channel != null && channel.getImportance() != NotificationManager.IMPORTANCE_NONE
                && manager.isNotificationListenerAccessGranted(new ComponentName(context, Listener.class));
        } catch (SecurityException revoked) {
            return false;
        }
    }

    static void stopSession(NotificationManager manager) {
        session.stop();
        try {
            manager.cancel(ALERT);
        } catch (SecurityException revoked) {
            // The session is already cleared even if the OS denies notification operations.
        }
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
        if (session.selected() == null) return;
        NotificationManager manager = getSystemService(NotificationManager.class);
        if (!ready(this, manager)) {
            stopSession(manager);
            return;
        }
        if (entry == null || !session.selected().equals(entry.getPackageName())
                || !android.os.Process.myUserHandle().equals(entry.getUser())) return;
        try {
            // getPackageUid is available at our API floor, unlike StatusBarNotification.getUid.
            int uid = getPackageManager().getPackageUid(entry.getPackageName(), 0);
            if (!session.matches(entry.getPackageName(), uid)) {
                stopSession(manager);
                return;
            }
        } catch (android.content.pm.PackageManager.NameNotFoundException | SecurityException lost) {
            stopSession(manager);
            return;
        }
        Notification notification = entry.getNotification();
        if (notification == null || (notification.flags & Notification.FLAG_GROUP_SUMMARY) != 0) return;
        Bundle extras = notification.extras;
        if (extras == null) return;
        String warning;
        try {
            warning = Rules.warning(field(extras, Notification.EXTRA_TITLE) + " "
                + field(extras, Notification.EXTRA_TEXT) + " " + field(extras, Notification.EXTRA_BIG_TEXT));
        } catch (RuntimeException malformed) {
            // Third-party notification extras may be malformed. Never log them.
            return;
        }
        if (!session.record(entry.getId(), java.util.Objects.hashCode(entry.getTag()),
                warning, SystemClock.elapsedRealtime())) return;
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
        } catch (SecurityException revoked) {
            stopSession(manager);
        }
    }
}
