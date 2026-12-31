# Pause Device

A standalone Android companion for Android 8.1 and newer. It detects potential pressure, requests to disclose a code or permit remote access, and secrecy around payments in newly posted notifications. It cannot stop payments or determine whether a sender is authentic. No network permission is requested. No messages are synchronized with the desktop dashboard.

## Run

Open this directory in Android Studio with JDK 17, Gradle 8.9 and Android SDK Platform 35. With those installed, run the following from this directory.

```sh
sh test.sh
gradle :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

The first command runs classifier checks with just a JDK. The other commands require the Android tools and a connected test device. Do not disable security restrictions on a device that blocks notification access.

1. Open Pause Device and allow risk warnings. Android 13+ requests runtime notification permission.
2. Open notification access settings and review the OS disclosure. Android access applies broadly to notifications. Only grant it if you accept that scope.
3. Choose one financial app by label and package, then tap **Start monitoring selected app**. Monitoring starts disabled and only operates once both permissions and the listener are active.
4. To stop, tap **Stop monitoring**. To revoke OS access, use step 2 again. The selection and count are process memory only. Process death or listener disconnection ends a session.

## Limits and device checks

The listener filters the package and user profile before reading title, text and expanded text. It considers at most 4,096 characters. English, Hindi and Tamil heuristics (including UPI refund and QR prompts) can miss obfuscated, redacted, grouped, image-only or non-English content. Only fixed warning descriptions are shown, with the latest replacing the previous warning. Repeated notifications with the same ID, tag hash and warning category are suppressed for 30 seconds. The in-memory deduplication window keeps up to 64 entries and no notification text. Reused IDs may suppress distinct alerts of the same type. Group summaries are skipped. Permission and channel state are checked on receipt before reading text and while the screen is open. Disabled permissions, a changed source UID or listener disconnection clear the session when detected. The OS can retain generic warnings in notification history depending on device settings. Android notification settings, work-profile policy, Do Not Disturb and OEM background restrictions may limit delivery.

On a test device use a controlled notification publisher with fictional data. Check that a normal receipt causes no warning and “Urgent payment request” triggers a generic warning only after selection and consent. Update the test notification with identical content and ID within 30 seconds. Confirm the count stays unchanged. Retry after 30 seconds, then from a different app and after stopping, blocking the warning channel, revoking access and restarting the process. Verify no original message details appear in the warning. Do not use actual financial details in testing.

## Release gate

CI compiles and lints both variants. The debug APK is for evaluation. The release AAB is unsigned. Keep signing keys under the publisher's control. Set a unique increasing version code, review current target API and store disclosure requirements and use Android Studio's signed bundle workflow or an approved signing service. Verify the upload certificate, then test through an internal track. Never send a keystore or signing password in chat or Git.

On a physical device, verify opt-in from a clean install, denied permissions, lock screen redaction, repeated updates, two separate payments, force stop, reboot, settings revocation, switching users and uninstalling/reinstalling the selected app. Confirm expected behavior on supported Android versions and at least one OEM device with background restrictions. Obtain privacy and store-policy review for notification access before publishing.
