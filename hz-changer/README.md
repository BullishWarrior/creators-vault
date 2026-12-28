# Hz Changer

An Android app for tuning a Meta Quest from inside the headset:

- **Speed:** a one-tap Smooth play preset (90 Hz with lighter graphics), screen rates from 60 to 120 Hz,
  slower game frame rates, a custom slider, and experimental controller prediction.
- **Graphics:** sharpness, edge blur (foveated rendering), and CPU and GPU levels.
- **Saved:** three slots to bring everything back after a restart.

It connects to the headset's own ADB service and sets `debug.oculus` properties. Normal apps aren't allowed
to change those directly, which is why the app needs developer mode and pairing.

## Set up

1. Get `release/HzChanger-2.0.apk` onto the headset and install it:
   - **On the headset:** download it in Browser. In Files, tap its three dots, then **Open with** and
     **Package Installer**.
   - **From a computer:** use SideQuest or `adb install -r HzChanger-2.0.apk`.
2. Open Hz Changer from the app library. It may be under Unknown Sources.
3. In the **Setup** tab, tap **Open About**, then tap **Build number** 7 times.
4. Go back to Hz Changer and tap **Open Developer options**. Turn on **Wireless debugging** and allow the
   network.
5. If those buttons open the normal Quest settings, tap **Backup: App info**, then **Open**.
6. Tap the words **Wireless debugging**, then **Pair device with pairing code**. Leave that window open
   beside Hz Changer.
7. Type the code into Hz Changer and tap **Pair**.
8. Pick a rate in the **Speed** tab, then close and reopen your game. On Quest 2 you may need to sleep and wake the headset.

If you can't find Wireless debugging, connect the headset to a computer and run `adb tcpip 5555`.
Then pick a rate in the app and accept the debugging prompt. No pairing code is needed.

## Limits

- "Set to 72 Hz" means the setting was saved. Check the real rate with OVR Metrics Tool, because games may
  ignore any of these settings.
- Everything clears when the headset restarts. Load a saved slot to bring it back.
- 60 Hz works on Quest 2 only, and Meta means it for video apps. Quest 2 and Quest 3S stop at 120 Hz, and
  Quest 3 normally stops at 207 Hz. Rates above 120 Hz undo themselves unless you tap **Keep**.
- The screen can't go below 60 Hz. Lower choices slow the game instead, with Meta's `swapInterval` setting:
  50, 45, 40, 36, 30, 24 or 20 FPS. Other values use the closest one. OVR Metrics Tool shows this as FPS,
  not Hz. Low rates can cause motion sickness.
- 50 FPS needs a 100 Hz screen mode. Meta says that depends on which display a Quest 2 has.
- A fixed CPU or GPU level uses more battery and heat, and skips some of the headset's heat protection.
  **Auto** hands control back.
- **Controller prediction is experimental.** It sets three unofficial `debug.oculus.phaseSync` options that
  players have shared. Meta doesn't document them, newer headset software may ignore them, and the
  meaning of the 0 to 100 value isn't known. Multiplayer games may treat it as cheating.
- Turn Wireless debugging off when you aren't using it.

## Build

Needs JDK 17 or newer, Gradle 8.13 or newer, and the Android SDK (platform 34).

    gradle assembleRelease

The APK is written to `app/build/outputs/apk/release/`. It is signed with your local debug key, so a
build from another computer won't install over it until you uninstall the old one.
