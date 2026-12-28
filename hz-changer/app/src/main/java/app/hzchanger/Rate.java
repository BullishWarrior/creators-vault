package app.hzchanger;

/**
 * A screen refresh rate, plus how many refreshes each game frame stays up. An interval of 2 at 90 Hz
 * holds games to 45 FPS. A screen rate of 0 means the headset's default.
 */
final class Rate {
    static final Rate DEFAULT = new Rate(0, 1);
    /** Below this, the screen can't slow down any more, so the game is slowed instead. */
    static final int LOWEST_SCREEN_HZ = 60;

    // Built from rates Meta lists for Quest 2 and intervals Meta lists (1 to 3). Meta says 100 Hz
    // depends on which display the headset has, so it is only used for 50, which needs it.
    private static final Rate[] SLOW = {
            new Rate(60, 1), new Rate(100, 2), new Rate(90, 2), new Rate(80, 2), new Rate(72, 2),
            new Rate(90, 3), new Rate(72, 3), new Rate(60, 3)};

    final int hz;
    final int interval;

    Rate(int hz, int interval) {
        this.hz = hz;
        this.interval = interval;
    }

    /** Returns the closest thing to the requested rate that the headset can really do. */
    static Rate closest(int wanted) {
        if (wanted >= LOWEST_SCREEN_HZ) return new Rate(wanted, 1);
        Rate best = SLOW[0];
        for (Rate rate : SLOW) {
            if (Math.abs(rate.fps() - wanted) < Math.abs(best.fps() - wanted)) best = rate;
        }
        return best;
    }

    int fps() {
        return hz / interval;
    }

    boolean slowsGames() {
        return interval > 1;
    }

    @Override
    public String toString() {
        if (hz == 0) return "the headset's default";
        return slowsGames() ? "games locked to " + fps() + " FPS (screen at " + hz + " Hz)" : hz + " Hz";
    }
}
