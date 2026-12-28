package app.hzchanger;

import android.content.Context;
import android.net.nsd.NsdManager;
import android.net.nsd.NsdServiceInfo;
import android.util.Log;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.NetworkInterface;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.SocketException;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;

/**
 * Finds the port of this headset's own ADB service. After a restart the old port can still be announced
 * beside the new one, so each is checked in turn. Android can only look up one at a time.
 */
final class AdbFinder {
    static final String CONNECT = "_adb-tls-connect._tcp";
    static final String PAIRING = "_adb-tls-pairing._tcp";
    private static final long LOOKUP_MS = 4_000;
    private static final int FIRST_PORT = 30_000;
    private static final int LAST_PORT = 61_000;
    private static final int SCAN_THREADS = 8;
    private static final long SCAN_MS = 90_000;

    private AdbFinder() {
    }

    /** Returns null if no working service turns up in time. */
    static InetSocketAddress find(Context context, String type, int waitMs)
            throws InterruptedException {
        NsdManager nsd = context.getSystemService(NsdManager.class);
        BlockingQueue<NsdServiceInfo> announced = new LinkedBlockingQueue<>();
        Listener listener = new Listener(announced);
        nsd.discoverServices(type, NsdManager.PROTOCOL_DNS_SD, listener);
        try {
            long end = System.currentTimeMillis() + waitMs;
            long left;
            while ((left = end - System.currentTimeMillis()) > 0) {
                NsdServiceInfo service = announced.poll(left, TimeUnit.MILLISECONDS);
                if (service == null) break;
                InetSocketAddress address = lookUp(nsd, service);
                if (address != null && isOurs(address) && isInUse(address)) return address;
            }
            return null;
        } finally {
            try {
                nsd.stopServiceDiscovery(listener);
            } catch (IllegalArgumentException e) {
                Log.w("HzChanger", "Discovery never started", e);
            }
        }
    }

    /**
     * Tries every open port on this headset, in the range Android picks from for wireless debugging,
     * until one is accepted. Returns 0 if none is.
     */
    static int scan(PortTest test) throws Exception {
        BlockingQueue<Integer> open = new LinkedBlockingQueue<>();
        ExecutorService pool = Executors.newFixedThreadPool(SCAN_THREADS);
        try {
            for (int thread = 0; thread < SCAN_THREADS; thread++) {
                int first = FIRST_PORT + thread;
                pool.execute(() -> {
                    for (int port = first; port <= LAST_PORT; port += SCAN_THREADS) {
                        if (Thread.interrupted()) return;
                        if (isListening(port)) open.add(port);
                    }
                });
            }
            pool.shutdown();
            long end = System.currentTimeMillis() + SCAN_MS;
            while (System.currentTimeMillis() < end) {
                boolean finished = pool.isTerminated();
                Integer port = open.poll(200, TimeUnit.MILLISECONDS);
                if (port != null && test.accepts(port)) return port;
                if (port == null && finished) return 0;
            }
            return 0;
        } finally {
            pool.shutdownNow();
        }
    }

    interface PortTest {
        boolean accepts(int port) throws Exception;
    }

    static boolean isListening(int port) {
        try (Socket socket = new Socket()) {
            socket.connect(new InetSocketAddress("127.0.0.1", port), 500);
            // A socket can connect to itself when it is given the same port number.
            return socket.getLocalPort() != port;
        } catch (IOException e) {
            return false;
        }
    }

    private static InetSocketAddress lookUp(NsdManager nsd, NsdServiceInfo service)
            throws InterruptedException {
        BlockingQueue<InetSocketAddress> result = new LinkedBlockingQueue<>();
        nsd.resolveService(service, new NsdManager.ResolveListener() {
            @Override
            public void onResolveFailed(NsdServiceInfo info, int error) {
                result.add(new InetSocketAddress(0));
            }

            @Override
            public void onServiceResolved(NsdServiceInfo info) {
                result.add(new InetSocketAddress(info.getHost(), info.getPort()));
            }
        });
        InetSocketAddress address = result.poll(LOOKUP_MS, TimeUnit.MILLISECONDS);
        return address == null || address.getPort() == 0 ? null : address;
    }

    /** Other devices on the same Wi-Fi can announce ADB too. */
    private static boolean isOurs(InetSocketAddress address) {
        try {
            return NetworkInterface.getByInetAddress(address.getAddress()) != null;
        } catch (SocketException e) {
            return false;
        }
    }

    /** Checks without connecting, because a stray connection could disturb pairing. */
    private static boolean isInUse(InetSocketAddress address) {
        try (ServerSocket socket = new ServerSocket()) {
            socket.bind(address);
            return false;
        } catch (IOException e) {
            return true;
        }
    }

    private static final class Listener implements NsdManager.DiscoveryListener {
        private final BlockingQueue<NsdServiceInfo> announced;

        Listener(BlockingQueue<NsdServiceInfo> announced) {
            this.announced = announced;
        }

        @Override
        public void onServiceFound(NsdServiceInfo service) {
            announced.add(service);
        }

        @Override
        public void onServiceLost(NsdServiceInfo service) {
        }

        @Override
        public void onDiscoveryStarted(String type) {
        }

        @Override
        public void onDiscoveryStopped(String type) {
        }

        @Override
        public void onStartDiscoveryFailed(String type, int error) {
        }

        @Override
        public void onStopDiscoveryFailed(String type, int error) {
        }
    }
}
