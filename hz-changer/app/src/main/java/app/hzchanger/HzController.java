package app.hzchanger;

import android.content.Context;

import java.io.IOException;
import java.io.InputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

import io.github.muntashirakon.adb.AdbStream;
import io.github.muntashirakon.adb.android.AdbMdns;

/** Reads and writes the headset's refresh rate override. Every method blocks. */
final class HzController {
    private static final String PROP = "debug.oculus.refreshRate";
    // Reported by players as adding tracking prediction. Meta doesn't document these.
    private static final String PHASE_SYNC = "debug.oculus.phaseSync";
    private static final String PHASE_DELAY = "debug.oculus.phaseSyncDelayOverride";
    private static final String PHASE_PADDING = "debug.oculus.phaseSyncAdditionalPadding";
    private static final String LOCALHOST = "127.0.0.1";
    private static final int TCPIP_PORT = 5555;

    private final Context context;

    HzController(Context context) {
        this.context = context.getApplicationContext();
    }

    /** Sets the override, or clears it when hz is 0. Returns the value read back. */
    int set(int hz) throws Exception {
        String value = hz == 0 ? "''" : Integer.toString(hz);
        int actual = parse(shell("setprop " + PROP + " " + value + "; getprop " + PROP));
        if (actual != hz) {
            throw new IOException("The headset refused the change. It still reads "
                    + (actual == 0 ? "default" : actual + " Hz") + ".");
        }
        return actual;
    }

    /** Sets the experimental prediction amount, or clears it when amount is 0. */
    void setPrediction(int amount) throws Exception {
        String toggle = amount == 0 ? "''" : "1";
        String value = amount == 0 ? "''" : Integer.toString(amount);
        int actual = parse(shell("setprop " + PHASE_SYNC + " " + toggle
                + "; setprop " + PHASE_DELAY + " " + toggle
                + "; setprop " + PHASE_PADDING + " " + value
                + "; getprop " + PHASE_PADDING));
        if (actual != amount) throw new IOException("The headset refused the prediction change.");
    }

    /** Clears everything this app can set. */
    void reset() throws Exception {
        setPrediction(0);
        set(0);
    }

    /** Returns the current override, or 0 when there is none. */
    int read() throws Exception {
        return parse(shell("getprop " + PROP));
    }

    /** Pairs using the code shown by Wireless debugging. A port of 0 means find it automatically. */
    void pair(String code, int port) throws Exception {
        String host = LOCALHOST;
        if (port == 0) {
            InetSocketAddress found = findPairingService();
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

    private InetSocketAddress findPairingService() throws Exception {
        AtomicReference<InetSocketAddress> found = new AtomicReference<>();
        CountDownLatch latch = new CountDownLatch(1);
        AdbMdns mdns = new AdbMdns(context, AdbMdns.SERVICE_TYPE_TLS_PAIRING, (address, port) -> {
            if (address != null && port > 0) {
                found.set(new InetSocketAddress(address, port));
                latch.countDown();
            }
        });
        mdns.start();
        try {
            if (!latch.await(15, TimeUnit.SECONDS)) {
                throw new IOException("Couldn't find the pairing window. Keep it open next to this app, "
                        + "or type its port (the digits after the colon).");
            }
        } finally {
            mdns.stop();
        }
        return found.get();
    }

    private void connect() throws Exception {
        Adb adb = Adb.get(context);
        if (adb.isConnected()) return;
        if (isTcpipOpen()) {
            if (!adb.connect(LOCALHOST, TCPIP_PORT)) {
                throw new IOException("Not allowed yet. Accept the USB debugging prompt, then try again.");
            }
            return;
        }
        try {
            if (!adb.connectTls(context, 15_000)) throw new IOException("Couldn't connect to the headset.");
        } catch (IOException | InterruptedException e) {
            // The library reports a timeout as an interrupt, and a stale address as a blank IOException.
            throw new IOException("Couldn't connect. Turn Wireless debugging off and on in developer "
                    + "settings, then try again.", e);
        }
    }

    private static boolean isTcpipOpen() {
        try (Socket socket = new Socket()) {
            socket.connect(new InetSocketAddress(LOCALHOST, TCPIP_PORT), 500);
            return true;
        } catch (IOException e) {
            return false;
        }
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
        try (AdbStream stream = Adb.get(context).openStream("shell:" + command + "; echo " + marker)) {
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

    private static int parse(String value) throws IOException {
        if (value.isEmpty()) return 0;
        try {
            return Integer.parseInt(value);
        } catch (NumberFormatException e) {
            throw new IOException("Unexpected reply from the headset: " + value);
        }
    }
}
