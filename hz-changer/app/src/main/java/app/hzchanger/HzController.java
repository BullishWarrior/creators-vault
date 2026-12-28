package app.hzchanger;

import android.content.Context;
import android.content.SharedPreferences;
import android.util.Log;

import java.io.IOException;
import java.io.InputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import io.github.muntashirakon.adb.AdbPairingRequiredException;
import io.github.muntashirakon.adb.AdbStream;

/** Reads and writes the headset's performance settings. Every method blocks. */
final class HzController {
    private static final String PROP = "debug.oculus.refreshRate";
    // Meta's documented way to hold games to a fraction of the screen rate.
    private static final String SYS_PROP_DEBUG = "debug.oculus.sysPropDebug";
    private static final String SWAP_INTERVAL = "debug.oculus.swapInterval";
    private static final String WIDTH = "debug.oculus.textureWidth";
    private static final String HEIGHT = "debug.oculus.textureHeight";
    // Meta documents -1 as the way to hand these two back to the headset.
    private static final String CPU = "debug.oculus.cpuLevel";
    private static final String GPU = "debug.oculus.gpuLevel";
    // The blur level only counts while the dynamic mode is off.
    private static final String BLUR = "debug.oculus.foveation.level";
    private static final String BLUR_DYNAMIC = "debug.oculus.foveation.dynamic";
    // Reported by players as adding tracking prediction. Meta doesn't document these.
    private static final String PHASE_SYNC = "debug.oculus.phaseSync";
    private static final String PHASE_DELAY = "debug.oculus.phaseSyncDelayOverride";
    private static final String PHASE_PADDING = "debug.oculus.phaseSyncAdditionalPadding";
    private static final String LOCALHOST = "127.0.0.1";
    private static final int TCPIP_PORT = 5555;
    private static final int PAIRING_WAIT_MS = 15_000;
    private static final int CONNECT_WAIT_MS = 6_000;

    private final Context context;

    HzController(Context context) {
        this.context = context.getApplicationContext();
    }

    /**
     * Saves everything in the setup. Changing how games are slowed also sleeps and wakes the headset,
     * which Meta's instructions for that setting call for.
     */
    void apply(Setup setup) throws Exception {
        boolean wasSlowed = read().rate.slowsGames();
        Rate rate = setup.rate;
        boolean normalSize = setup.sharpness == Setup.NORMAL_SHARPNESS;
        boolean autoBlur = setup.edgeBlur == Setup.AUTO;
        boolean predict = setup.prediction > 0;
        shell(put(PROP, rate.hz == 0 ? "" : rate.hz)
                + put(SYS_PROP_DEBUG, rate.slowsGames() ? 1 : "")
                + put(SWAP_INTERVAL, rate.slowsGames() ? rate.interval : "")
                + put(WIDTH, normalSize ? "" : scale(Setup.normalWidth(), setup.sharpness))
                + put(HEIGHT, normalSize ? "" : scale(Setup.normalHeight(), setup.sharpness))
                + put(CPU, setup.cpu)
                + put(GPU, setup.gpu)
                + put(BLUR_DYNAMIC, autoBlur ? "" : 0)
                + put(BLUR, autoBlur ? "" : setup.edgeBlur)
                + put(PHASE_SYNC, predict ? 1 : "")
                + put(PHASE_DELAY, predict ? 1 : "")
                + put(PHASE_PADDING, predict ? setup.prediction : ""));
        Setup actual = read();
        if (!actual.save().equals(setup.save())) {
            throw new IOException("The headset refused some of that. It now has:\n" + actual);
        }
        if (rate.slowsGames() || wasSlowed) sleepAndWake();
    }

    private static String put(String property, Object value) {
        return "setprop " + property + " '" + value + "'\n";
    }

    /** Scales a texture size, rounded to a multiple of 8. */
    private static int scale(int normal, int percent) {
        return Math.round(normal * percent / 800f) * 8;
    }

    /**
     * Runs in its own session, because sleeping can drop the connection before the wake command is
     * sent. The short wait lets that session start before this connection closes.
     */
    private void sleepAndWake() throws Exception {
        shell("(setsid nohup sh -c 'sleep 1; input keyevent 26; sleep 2; input keyevent 26'"
                + " </dev/null >/dev/null 2>&1 &); sleep 0.5");
    }

    /** Returns what is saved now. */
    Setup read() throws Exception {
        StringBuilder command = new StringBuilder("echo \"");
        String[] properties = {PROP, SWAP_INTERVAL, WIDTH, CPU, GPU, BLUR, PHASE_PADDING};
        for (String property : properties) command.append("$(getprop ").append(property).append("),");
        String[] values = shell(command + "\"").split(",", -1);
        if (values.length != properties.length + 1) throw new IOException("Unexpected reply from the headset.");
        int width = parse(values[2], 0);
        // The app only sets steps of 5%, so this undoes the rounding in scale().
        int sharpness = width == 0 ? Setup.NORMAL_SHARPNESS
                : Math.round(width * 20f / Setup.normalWidth()) * 5;
        return new Setup(new Rate(parse(values[0], 0), Math.max(1, parse(values[1], 1))), sharpness,
                parse(values[3], Setup.AUTO), parse(values[4], Setup.AUTO), parse(values[5], Setup.AUTO),
                parse(values[6], 0));
    }

    /** Lists the refresh rates the headset's display reports, such as "72, 90, 120". */
    String screenRates() throws Exception {
        TreeSet<Integer> rates = new TreeSet<>();
        Matcher fps = Pattern.compile("(?:fps|refreshRate|vsyncRate)=(\\d+(?:\\.\\d+)?)")
                .matcher(shell("dumpsys display | grep -iE 'fps=|refreshRate=|vsyncRate='"));
        while (fps.find()) {
            int rate = Math.round(Float.parseFloat(fps.group(1)));
            if (rate > 0) rates.add(rate);
        }
        return rates.isEmpty() ? "" : rates.toString().replaceAll("[\\[\\]]", "");
    }

    /** Pairs using the code shown by Wireless debugging. A port of 0 means find it automatically. */
    void pair(String code, int port) throws Exception {
        String host = LOCALHOST;
        if (port == 0) {
            InetSocketAddress found = AdbFinder.find(context, AdbFinder.PAIRING, PAIRING_WAIT_MS);
            if (found == null) {
                throw new IOException("Couldn't find the pairing window. Keep it open next to this app, "
                        + "or type its port (the digits after the colon).");
            }
            host = found.getAddress().getHostAddress();
            port = found.getPort();
        }
        try {
            Adb.get(context).pair(host, port, code);
        } catch (Exception e) {
            throw new IOException("Pairing didn't work. Check the code, or open a new pairing window "
                    + "and use its new code.", e);
        }
    }

    private void connect() throws Exception {
        Adb adb = Adb.get(context);
        if (adb.isConnected()) return;
        if (AdbFinder.isListening(TCPIP_PORT)) {
            if (!adb.connect(LOCALHOST, TCPIP_PORT)) {
                throw new IOException("Not allowed yet. Accept the USB debugging prompt, then try again.");
            }
            return;
        }
        SharedPreferences saved = context.getSharedPreferences("adb", Context.MODE_PRIVATE);
        int lastPort = saved.getInt("port", 0);
        if (lastPort != 0 && AdbFinder.isListening(lastPort)) {
            if (tryPort(adb, lastPort)) return;
            // The headset can still be closing an earlier connection, so give it a moment.
            Thread.sleep(1000);
            if (tryPort(adb, lastPort)) return;
        }

        InetSocketAddress announced = AdbFinder.find(context, AdbFinder.CONNECT, CONNECT_WAIT_MS);
        if (announced != null && tryPort(adb, announced.getPort())) {
            saved.edit().putInt("port", announced.getPort()).apply();
            return;
        }
        // Android can stop announcing the port while it is still open, so look for it directly.
        long start = System.currentTimeMillis();
        int port = AdbFinder.scan(candidate -> tryPort(adb, candidate));
        Log.i("HzChanger", "Port scan took " + (System.currentTimeMillis() - start) + " ms");
        if (port != 0) {
            saved.edit().putInt("port", port).apply();
            return;
        }
        throw new IOException("Couldn't connect. Turn Wireless debugging off and on in developer "
                + "settings, then try again.");
    }

    private static boolean tryPort(Adb adb, int port) throws Exception {
        try {
            if (adb.connect(LOCALHOST, port)) return true;
        } catch (AdbPairingRequiredException e) {
            // Only the headset's ADB service asks for this, so there is no point trying other ports.
            adb.disconnect();
            throw e;
        } catch (IOException | InterruptedException e) {
            Log.w("HzChanger", "No ADB on port " + port, e);
        }
        adb.disconnect();
        return false;
    }

    private String shell(String command) throws Exception {
        connect();
        try {
            return run(command);
        } catch (IOException e) {
            // The old connection can be dead after sleep or a Wi-Fi change, so retry once.
            Adb.get(context).disconnect();
            connect();
            return run(command);
        }
    }

    private String run(String command) throws Exception {
        // The end marker lets us tell a full reply from a dropped connection.
        String marker = "__HZ_DONE__";
        StringBuilder out = new StringBuilder();
        try (AdbStream stream = Adb.get(context).openStream("shell:" + command + "\necho " + marker)) {
            InputStream in = stream.openInputStream();
            byte[] buffer = new byte[1024];
            int count;
            while (out.indexOf(marker) < 0 && (count = in.read(buffer)) >= 0) {
                out.append(new String(buffer, 0, count, StandardCharsets.UTF_8));
            }
        }
        int end = out.indexOf(marker);
        if (end < 0) throw new IOException("The headset dropped the connection.");
        return out.substring(0, end).trim();
    }

    private static int parse(String value, int ifEmpty) throws IOException {
        if (value.trim().isEmpty()) return ifEmpty;
        try {
            return Integer.parseInt(value.trim());
        } catch (NumberFormatException e) {
            throw new IOException("Unexpected reply from the headset: " + value);
        }
    }
}
