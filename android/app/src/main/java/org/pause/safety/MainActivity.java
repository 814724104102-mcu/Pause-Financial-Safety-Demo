package org.pause.safety;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.ResolveInfo;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.view.View;
import android.widget.*;
import java.util.ArrayList;
import java.util.TreeMap;
import java.util.HashMap;

public final class MainActivity extends Activity {
    private NotificationManager manager;
    private TextView status;
    private Button start, stop;
    private Spinner apps;
    private LinearLayout body;
    private final ArrayList<String> packages = new ArrayList<>();
    private final HashMap<String, Integer> ids = new HashMap<>();
    private final Runnable tick = new Runnable() {
        @Override public void run() {
            refresh();
            status.postDelayed(this, 1000);
        }
    };

    private TextView label(String text, int size) {
        TextView view = new TextView(this);
        view.setTextSize(size);
        view.setTextColor(Color.rgb(24, 43, 74));
        view.setPadding(0, 20, 0, 20);
        view.setText(text);
        body.addView(view);
        return view;
    }

    private Button button(String text, View.OnClickListener click) {
        Button view = new Button(this);
        view.setText(text);
        view.setAllCaps(false);
        view.setOnClickListener(click);
        body.addView(view);
        return view;
    }

    private void openSettings(Intent intent) {
        try {
            startActivity(intent);
        } catch (ActivityNotFoundException | SecurityException denied) {
            Toast.makeText(this, "Open notification settings manually on this device.", Toast.LENGTH_LONG).show();
        }
    }

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);
        manager = getSystemService(NotificationManager.class);
        manager.createNotificationChannel(new NotificationChannel(
            Listener.CHANNEL, "Risk warnings", NotificationManager.IMPORTANCE_HIGH));
        ScrollView scroll = new ScrollView(this);
        body = new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        int pad = Math.round(22 * getResources().getDisplayMetrics().density);
        body.setPadding(pad, pad, pad, pad);
        scroll.setFitsSystemWindows(true);
        scroll.addView(body);
        setContentView(scroll);

        label("Pause Device", 30);
        status = label("", 18);
        label("Android grants broad notification access. Pause only checks new notification text "
            + "from one app you choose, during an active session. Text stays in memory on this device. "
            + "No accounts are connected. Warnings may miss scams or flag legitimate requests.", 16);
        button("1   Allow risk warnings", v -> {
            if (Build.VERSION.SDK_INT >= 33 && !manager.areNotificationsEnabled()) {
                requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
            } else {
                openSettings(new Intent(Settings.ACTION_CHANNEL_NOTIFICATION_SETTINGS)
                    .putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName())
                    .putExtra(Settings.EXTRA_CHANNEL_ID, Listener.CHANNEL));
            }
        });
        button("Open app notification settings", v -> openSettings(
            new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                .putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName())));
        button("2   Grant or revoke notification access", v ->
            openSettings(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)));
        label("3   Choose your financial app", 18);
        TreeMap<String,String> choices = new TreeMap<>();
        packages.add("");
        Intent launcher = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        for (ResolveInfo info : getPackageManager().queryIntentActivities(launcher, 0)) {
            String pkg = info.activityInfo.packageName;
            if (!pkg.equals(getPackageName()) && !ids.containsKey(pkg)) {
                ids.put(pkg, info.activityInfo.applicationInfo.uid);
                String label = info.loadLabel(getPackageManager()).toString()
                    .replaceAll("[\\p{Cc}\\p{Cf}]", " ");
                choices.put(pkg + " · " + label, pkg);
            }
        }
        packages.addAll(choices.values());
        ArrayList<String> labels = new ArrayList<>();
        labels.add("— Select an app —");
        labels.addAll(choices.keySet());
        apps = new Spinner(this);
        ArrayAdapter<String> adapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item,
            labels);
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        apps.setAdapter(adapter);
        apps.setSelection(Math.max(0, packages.indexOf(Listener.session.selected() == null ? "" : Listener.session.selected())));
        body.addView(apps);
        start = button("Start monitoring selected app", v -> {
            int index = apps.getSelectedItemPosition();
            if (index <= 0 || !Listener.session.start(packages.get(index), ids.get(packages.get(index)), ready())) {
                Toast.makeText(this, "Select an app and enable both permissions.", Toast.LENGTH_SHORT).show();
            }
            refresh();
        });
        stop = button("Stop monitoring", v -> {
            Listener.stopSession(manager);
            refresh();
        });
        label("Monitoring continues in the background until stopped or disconnected. "
            + "Stopping does not revoke Android access. Use step 2 to revoke it. "
            + "Never share a code or rely on the absence of a warning.", 15);
    }

    private boolean ready() {
        return Listener.ready(this, manager);
    }

    private void refresh() {
        boolean available = ready();
        if (!available && Listener.session.selected() != null) Listener.stopSession(manager);
        boolean active = Listener.session.selected() != null;
        apps.setEnabled(!active);
        start.setEnabled(available && !active);
        stop.setEnabled(active);
        status.setText(active ? "Monitoring " + Listener.session.selected() + " · Warnings: " + Listener.session.warnings()
            : available ? "Off · Ready to start" : "Off · Check both permissions and listener connection");
    }

    @Override protected void onResume() {
        super.onResume();
        tick.run();
    }

    @Override protected void onPause() {
        status.removeCallbacks(tick);
        super.onPause();
    }
}
