# Hz Changer

A small Android app that lowers the refresh rate on a Meta Quest. It has buttons for common
screen rates, slower game frame rates, a slider, and reset.

It connects to the headset's own ADB service and sets `debug.oculus.refreshRate`. Normal apps aren't
allowed to change that setting directly, which is why the app needs developer mode and pairing.

## Set up

1. Get `release/HzChanger-1.3.apk` onto the headset and install it:
   - **On the headset:** download it in Browser. In Files, tap its three dots, then **Open with** and
     **Package Installer**.
   - **From a computer:** use SideQuest or `adb install -r HzChanger-1.3.apk`.
2. Open Hz Changer from the app library. It may be under Unknown Sources.
3. Tap **Open About**, then tap **Build number** 7 times.
4. Go back to Hz Changer and tap **Open Developer options**. Turn on **Wireless debugging** and allow the
   network.
5. If those buttons open the normal Quest settings, tap **Backup: App info**, then **Open**.
6. Tap the words **Wireless debugging**, then **Pair device with pairing code**. Leave that window open
   beside Hz Changer.
7. Type the code into Hz Changer and tap **Pair**.
8. Pick a rate, then close and reopen your game. On Quest 2 you may need to sleep and wake the headset.

If you can't find Wireless debugging, connect the headset to a computer and run `adb tcpip 5555`.
Then pick a rate in the app and accept the debugging prompt. No pairing code is needed.

## Limits

- Meta doesn't document this setting as applying to every app, so some games may ignore it.
- "Set to 72 Hz" means the setting was saved. Check the real rate with OVR Metrics Tool.
- **Controller prediction is experimental.** It sets three unofficial `debug.oculus.phaseSync` options that
  players have shared. Meta doesn't document them, newer headset software may ignore them, and the
  meaning of the 0 to 100 value isn't known. Multiplayer games may treat it as cheating.
- The setting clears when the headset restarts.
- The slider can ask for any rate, but the screen can't show them all. Quest 2 and Quest 3S stop at 120 Hz.
  Quest 3 normally stops at 207 Hz. Rates above 120 Hz undo themselves unless you tap **Keep**.
- The screen can't go below 60 Hz. Lower choices slow the game instead, with Meta's `swapInterval` setting:
  45, 40, 36, 30, 24 or 20 FPS. Other values use the closest one, so 50 becomes 45. OVR Metrics Tool shows
  this as FPS, not Hz. Low rates can cause motion sickness.
- **Controller prediction is experimental.** It sets three unofficial `debug.oculus.phaseSync` options that
  players have shared. Meta doesn't document them, newer headset software may ignore them, and the
  meaning of the 0 to 100 value isn't known. Multiplayer games may treat it as cheating.
- The setting clears when the headset restarts.
- The slider can ask for any rate, but the screen can't show them all. Quest 3S stops at 120 Hz. Quest 3
  normally stops at 207 Hz. Rates below 60 Hz aren't official on any Quest.
- Very low rates may flicker. Don't use them if flashing light can affect you or cause seizures.
- Rates below 60 or above 120 Hz undo themselves after 15 seconds unless you tap **Keep**. Restarting the
  headset also clears the setting.
- 60 Hz is Quest 2 only here, and is meant for video apps on Quest 2.
- Turn Wireless debugging off when you aren't using it.

## Build

Needs JDK 17 or newer, Gradle 8.13 or newer, and the Android SDK (platform 34).

    gradle assembleRelease

The APK is written to `app/build/outputs/apk/release/`. It is signed with your local debug key, so a
build from another computer won't install over it until you uninstall the old one.
