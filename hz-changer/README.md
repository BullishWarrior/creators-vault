# Hz Changer

A small Android app that lowers the refresh rate on a Meta Quest: 60, 72, 80 or 90 Hz, plus reset.

It connects to the headset's own ADB service and sets `debug.oculus.refreshRate`. Normal apps aren't
allowed to change that setting directly, which is why the app needs developer mode and pairing.

## Set up

1. Turn on developer mode for the headset in the Meta Horizon phone app.
2. Install the APK with SideQuest, or run `adb install -r app-release.apk`.
3. Open Hz Changer from the Unknown Sources section of the app library.
4. Tap **Open developer settings** and turn on **Wireless debugging**.
5. Choose **Pair device with pairing code** and leave that window open.
6. Type the code into Hz Changer and tap **Pair**.
7. Pick a rate, then close and reopen your game.

If you can't find Wireless debugging, connect the headset to a computer and run `adb tcpip 5555`.
Then pick a rate in the app and accept the debugging prompt. No pairing code is needed.

## Limits

- Meta doesn't document this setting as applying to every app, so some games may ignore it.
- "Set to 72 Hz" means the setting was saved. Check the real rate with OVR Metrics Tool.
- The setting clears when the headset restarts.
- 60 Hz is meant for video apps on Quest 2.
- Turn Wireless debugging off when you aren't using it.

## Build

Needs JDK 17 or newer, Gradle 8.13 or newer, and the Android SDK (platform 34).

    gradle assembleRelease

The APK is written to `app/build/outputs/apk/release/`. It is signed with your local debug key, so a
build from another computer won't install over it until you uninstall the old one.
