package app.hzchanger;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.os.CountDownTimer;
import android.provider.Settings;
import android.text.InputType;
import android.util.Log;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.function.IntConsumer;

import io.github.muntashirakon.adb.AdbPairingRequiredException;

public final class MainActivity extends Activity {
    private static final int[] RATES = {60, 72, 80, 90, 120};
    private static final int[] SLOW_RATES = {50, 45, 40, 36, 30, 24, 20};
    private static final int BUTTONS_PER_ROW = 4;
    // Fixed levels skip some of the headset's heat protection, so the highest ones aren't offered.
    private static final int[] LEVELS = {Setup.AUTO, 1, 2, 3, 4};
    private static final int[] BLUR_LEVELS = {Setup.AUTO, 0, 1, 2, 3, 4};
    private static final int SHARPNESS_MIN = 50;
    private static final int SHARPNESS_MAX = 150;
    private static final int SHARPNESS_STEP = 5;
    private static final int SLOTS = 3;
    private static final int ACCENT = 0xFF7C5CFF;
    private static final int CARD = 0xFF1D2230;
    private static final int CHIP = 0xFF323A4D;
    private static final int BODY = 0xFFDDE2EA;
    private static final int QUIET = 0xFFB5BDC9;
    private static final int WARNING = 0xFFFFC773;
    private static final String ANDROID_SETTINGS = "com.android.settings";
    private static final int SLIDER_MIN = 5;
    private static final int SLIDER_MAX = 320;
    // Rates above this undo themselves unless the user confirms the display still works.
    private static final int USUAL_MAX = 120;
    private static final int KEEP_SECONDS = 15;
    private static final int PREDICTION_MAX = 100;

    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final List<Button> buttons = new ArrayList<>();
    private HzController controller;
    private final List<TextView> tabs = new ArrayList<>();
    private final List<View> pages = new ArrayList<>();
    private SharedPreferences slots;
    private LinearLayout tabBar;
    private FrameLayout content;
    /** The page or card that new views are added to. */
    private LinearLayout page;
    /** The page that new cards are added to. */
    private LinearLayout tabPage;
    private TextView status;
    private CountDownTimer keepTimer;
    private Setup previous = Setup.DEFAULT;

    private interface Task {
        String run() throws Exception;
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        controller = new HzController(this);

        slots = getSharedPreferences("slots", MODE_PRIVATE);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        tabBar = new LinearLayout(this);
        tabBar.setPadding(dp(12), dp(12), dp(12), dp(4));
        root.addView(tabBar);
        // The status stays put while the rest scrolls, so results are always visible.
        page = root;
        status = text("Pick a speed. First time? Open the Setup tab.", 17, 0xFFC9BEFF);
        status.setPadding(dp(20), dp(8), dp(20), dp(8));
        content = new FrameLayout(this);
        root.addView(content, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1));
        setContentView(root);

        addSpeedTab();
        addGraphicsTab();
        addSavedTab();
        addSetupTab();
        showTab(0);
    }

    private void addSpeedTab() {
        addTab("Speed");
        card("Smooth play");
        text("90 Hz with lighter graphics, for less lag in fast games.", 14, QUIET);
        add(button("Use smooth play", () -> run("Setting smooth play…", () -> {
            controller.apply(Setup.SMOOTH);
            return "Smooth play is on. Close and reopen your game.";
        })));
        card("Screen rate (Hz)");
        addRates(RATES);
        card("Slower than 60 (game FPS)");
        addRates(SLOW_RATES);
        text("These slow the game, not the screen. In OVR Metrics Tool, look at FPS. Close your game first. "
                + "The headset will blink off and on. Low rates can make you feel sick.", 14, WARNING);
        text("50 needs a 100 Hz screen mode that only some Quest 2 headsets have. If you don't get 50, use "
                + "45.", 14, QUIET);
        card("Custom");
        addSlider();
        card("Controller prediction");
        addPredictionSlider();
        card("Check");
        add(button("Check current settings", () -> run("Checking…", () -> controller.read().toString())));
        add(button("Which rates does my screen have?", () -> run("Checking…", () -> {
            String rates = controller.screenRates();
            return rates.isEmpty() ? "Your headset doesn't list its screen rates."
                    : "Your headset lists these screen rates: " + rates + " Hz.";
        })));
        add(button("Reset everything", () -> run("Resetting…", () -> {
            controller.apply(Setup.DEFAULT);
            return "Everything is back to default. Close and reopen your game.";
        })));
    }

    private void addGraphicsTab() {
        addTab("Graphics");
        card("Sharpness");
        TextView label = text("Normal", 18, Color.WHITE);
        SeekBar sharpness = new SeekBar(this);
        sharpness.setMax((SHARPNESS_MAX - SHARPNESS_MIN) / SHARPNESS_STEP);
        add(sharpness);
        sharpness.setOnSeekBarChangeListener(new SliderListener(step -> {
            int percent = percent(step);
            label.setText(percent == Setup.NORMAL_SHARPNESS ? "Normal" : percent + "% of normal");
        }));
        sharpness.setProgress((Setup.NORMAL_SHARPNESS - SHARPNESS_MIN) / SHARPNESS_STEP);
        text("Lower is blurrier but smoother. Higher is sharper but can lag.", 14, QUIET);

        card("Edge blur");
        Choice blur = new Choice(BLUR_LEVELS);
        text("Blurs the edges of your view to make games run smoother. 0 is off, 4 is the most.", 14, QUIET);

        card("CPU level");
        Choice cpu = new Choice(LEVELS);
        card("GPU level");
        Choice gpu = new Choice(LEVELS);
        text("Auto is best for most games. High levels use more battery and run hotter, and a fixed level "
                + "skips some of the headset's heat protection. Go back to Auto if it feels hot.",
                14, WARNING);

        add(button("Apply graphics", () -> {
            int percent = percent(sharpness.getProgress());
            int cpuLevel = cpu.value;
            int gpuLevel = gpu.value;
            int blurLevel = blur.value;
            run("Setting graphics…", () -> {
                Setup setup = controller.read().withGraphics(percent, cpuLevel, gpuLevel, blurLevel);
                controller.apply(setup);
                return "Graphics saved. Close and reopen your game. Some games ignore these.";
            });
        }));
    }

    private static int percent(int step) {
        return SHARPNESS_MIN + step * SHARPNESS_STEP;
    }

    private void addSavedTab() {
        addTab("Saved");
        text("Settings clear when the headset restarts. Save them here, then load them with one tap.",
                15, BODY);
        for (int slot = 1; slot <= SLOTS; slot++) {
            String key = "slot" + slot;
            card("Slot " + slot);
            String saved = slots.getString(key, null);
            TextView summary = text(saved == null ? "Empty" : Setup.load(saved).toString(), 15, BODY);
            LinearLayout row = new LinearLayout(this);
            page.addView(row);
            addToRow(row, button("Load", () -> {
                String value = slots.getString(key, null);
                if (value == null) {
                    status.setText("That slot is empty. Pick your settings, then tap Save.");
                    return;
                }
                Setup setup = Setup.load(value);
                run("Loading…", () -> {
                    applySafely(setup);
                    return "Loaded. Close and reopen your game.";
                });
            }));
            addToRow(row, button("Save current", () -> run("Saving…", () -> {
                Setup now = controller.read();
                slots.edit().putString(key, now.save()).apply();
                runOnUiThread(() -> summary.setText(now.toString()));
                return "Saved.";
            })));
        }
    }

    private void addSetupTab() {
        addTab("Setup");
        card("Step 1");
        text("Open About, scroll down and tap Build number 7 times.", 16, BODY);
        add(button("Open About", () -> openSettings(new Intent(Settings.ACTION_DEVICE_INFO_SETTINGS))));
        card("Step 2");
        text("Open Developer options and turn on Wireless debugging. Then tap the words Wireless "
                + "debugging, and \"Pair device with pairing code\".", 16, BODY);
        add(button("Open Developer options", () -> openSettings(
                new Intent(Settings.ACTION_APPLICATION_DEVELOPMENT_SETTINGS)
                        .putExtra(":settings:fragment_args_key", "toggle_adb_wireless"))));
        text("If those open the normal Quest settings, use this button, then tap Open on the page it shows.",
                14, QUIET);
        add(button("Backup: App info", () -> openSettings(new Intent(
                Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + ANDROID_SETTINGS)))));
        card("Step 3");
        text("Keep the code window open beside this one. Type its 6-digit code here. The 5-digit "
                + "code in Quest settings is a different one.", 16, BODY);
        EditText code = field("6-digit pairing code");
        EditText port = field("Pairing port (only if it isn't found)");
        add(button("Pair", () -> pair(code.getText().toString(), port.getText().toString())));
        text("After a restart, you may need to turn Wireless debugging back on. Turn it off when you don't "
                + "need it.", 14, QUIET);
    }

    private void addTab(String name) {
        int index = pages.size();
        TextView tab = chip(name, () -> showTab(index));
        tabs.add(tab);
        addToRow(tabBar, tab);
        tabPage = new LinearLayout(this);
        tabPage.setOrientation(LinearLayout.VERTICAL);
        tabPage.setPadding(dp(16), dp(4), dp(16), dp(24));
        page = tabPage;
        ScrollView scroll = new ScrollView(this);
        scroll.addView(tabPage);
        pages.add(scroll);
        content.addView(scroll);
    }

    private void showTab(int shown) {
        for (int i = 0; i < pages.size(); i++) {
            pages.get(i).setVisibility(i == shown ? View.VISIBLE : View.GONE);
            highlight(tabs.get(i), i == shown);
        }
    }

    /** Starts a new titled card. Views added after this go inside it. */
    private void card(String title) {
        page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(14), dp(8), dp(14), dp(12));
        page.setBackground(rounded(CARD, 18));
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        params.topMargin = dp(12);
        tabPage.addView(page, params);
        text(title, 19, Color.WHITE);
    }

    private void addRates(int[] rates) {
        LinearLayout row = null;
        for (int i = 0; i < rates.length; i++) {
            if (i % BUTTONS_PER_ROW == 0) {
                row = new LinearLayout(this);
                page.addView(row);
            }
            int rate = rates[i];
            addToRow(row, button(Integer.toString(rate), () -> applyRate(rate)));
        }
    }

    private void addToRow(LinearLayout row, View view) {
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(0, dp(56), 1);
        params.setMargins(dp(3), dp(3), dp(3), dp(3));
        row.addView(view, params);
    }

    /** A row of options where one is picked. Nothing is sent to the headset until it is applied. */
    private final class Choice {
        int value;

        Choice(int[] options) {
            value = options[0];
            LinearLayout row = new LinearLayout(MainActivity.this);
            page.addView(row);
            List<TextView> chips = new ArrayList<>();
            for (int option : options) {
                TextView[] self = new TextView[1];
                self[0] = chip(option == Setup.AUTO ? "Auto" : Integer.toString(option), () -> {
                    value = option;
                    for (TextView other : chips) highlight(other, other == self[0]);
                });
                chips.add(self[0]);
                highlight(self[0], option == value);
                addToRow(row, self[0]);
            }
        }
    }

    private TextView chip(String label, Runnable action) {
        TextView view = new TextView(this);
        view.setText(label);
        view.setTextSize(15);
        view.setTextColor(Color.WHITE);
        view.setGravity(Gravity.CENTER);
        view.setSingleLine();
        view.setOnClickListener(v -> action.run());
        return view;
    }

    private void highlight(TextView chip, boolean on) {
        chip.setSelected(on);
        chip.setBackground(rounded(on ? ACCENT : CHIP, 14));
    }

    private GradientDrawable rounded(int color, int radius) {
        GradientDrawable shape = new GradientDrawable();
        shape.setColor(color);
        shape.setCornerRadius(dp(radius));
        return shape;
    }

    private void addSlider() {
        TextView label = text("", 20, Color.WHITE);
        SeekBar slider = new SeekBar(this);
        slider.setMin(SLIDER_MIN);
        slider.setMax(SLIDER_MAX);
        add(slider);
        TextView hint = text("", 14, WARNING);
        slider.setOnSeekBarChangeListener(new SliderListener(hz -> {
            label.setText("Custom: " + hz);
            hint.setText(hint(hz));
        }));
        slider.setProgress(72);
        add(button("Apply custom rate", () -> applyRate(slider.getProgress())));
    }

    private void addPredictionSlider() {
        TextView label = text("", 20, Color.WHITE);
        SeekBar slider = new SeekBar(this);
        slider.setMax(PREDICTION_MAX);
        add(slider);
        text("Experimental. Uses unofficial settings that newer headset software may ignore. If tracking "
                + "feels wrong, set it to 0. Some games ban players for this.", 14, WARNING);
        slider.setOnSeekBarChangeListener(new SliderListener(
                amount -> label.setText("Controller prediction: " + (amount == 0 ? "off" : amount))));
        label.setText("Controller prediction: off");
        add(button("Apply prediction", () -> {
            int amount = slider.getProgress();
            run("Setting prediction…", () -> {
                controller.apply(controller.read().withPrediction(amount));
                return amount == 0 ? "Prediction is off. Close and reopen your game."
                        : "Prediction saved at " + amount + ". Close and reopen your game to test it.";
            });
        }));
    }

    private static final class SliderListener implements SeekBar.OnSeekBarChangeListener {
        private final IntConsumer onChange;

        SliderListener(IntConsumer onChange) {
            this.onChange = onChange;
        }

        @Override
        public void onProgressChanged(SeekBar bar, int value, boolean fromUser) {
            onChange.accept(value);
        }

        @Override
        public void onStartTrackingTouch(SeekBar bar) {
        }

        @Override
        public void onStopTrackingTouch(SeekBar bar) {
        }
    }

    private static String hint(int hz) {
        if (hz < Rate.LOWEST_SCREEN_HZ) return "Closest your headset can do: " + Rate.closest(hz) + ".";
        if (hz < 72) return "60 Hz is meant for Quest 2 video apps. Others in this range may be ignored.";
        if (hz <= USUAL_MAX) return "72, 80, 90 and 120 Hz are the usual rates. Others may be ignored.";
        if (hz <= 207) return "Above 120 Hz needs a Quest 3 on recent software.";
        return "Above what Quest screens normally support. Expect it to be ignored.";
    }

    private void applyRate(int hz) {
        Rate rate = Rate.closest(hz);
        run("Setting " + rate + "…", () -> {
            applySafely(controller.read().withRate(rate));
            return "Set to " + rate + ". Close and reopen your game. No change? Press the power button "
                    + "to sleep the headset, then wake it.";
        });
    }

    /** Applies a setup. If its screen rate is unusually high, it is undone unless the user confirms. */
    private void applySafely(Setup setup) throws Exception {
        boolean unusual = setup.rate.hz > USUAL_MAX;
        Setup before = unusual ? controller.read() : null;
        controller.apply(setup);
        if (!unusual) return;
        if (isDestroyed()) {
            controller.apply(before);
            return;
        }
        runOnUiThread(() -> askToKeep(setup.rate.hz, before));
    }

    /** Undoes an unusual rate unless the user confirms, in case the display became unusable. */
    private void askToKeep(int hz, Setup before) {
        previous = before;
        if (isDestroyed()) return;
        AlertDialog dialog = new AlertDialog.Builder(this)
                .setTitle("Keep " + hz + " Hz?")
                .setMessage(" ")
                .setCancelable(false)
                .setPositiveButton("Keep", (d, which) -> stopTimer())
                .setNegativeButton("Undo", (d, which) -> {
                    stopTimer();
                    undo();
                })
                .show();
        keepTimer = new CountDownTimer(KEEP_SECONDS * 1000L, 1000) {
            @Override
            public void onTick(long left) {
                dialog.setMessage("Undoing in " + (left / 1000 + 1) + " seconds.");
            }

            @Override
            public void onFinish() {
                keepTimer = null;
                dialog.dismiss();
                undo();
            }
        }.start();
    }

    private void stopTimer() {
        if (keepTimer != null) keepTimer.cancel();
        keepTimer = null;
    }

    private void undo() {
        run("Undoing…", () -> {
            controller.apply(previous);
            return "Set to " + previous.rate + ".";
        });
    }

    private void pair(String code, String port) {
        if (!code.matches("\\d{6}")) {
            status.setText("Enter the 6-digit pairing code first.");
            return;
        }
        int portNumber = port.isEmpty() ? 0 : Integer.parseInt(port);
        if (!port.isEmpty() && (portNumber < 1 || portNumber > 65535)) {
            status.setText("The port must be between 1 and 65535.");
            return;
        }
        run("Pairing…", () -> {
            controller.pair(code, portNumber);
            return "Paired. Now pick a speed in the Speed tab.";
        });
    }

    private void run(String progress, Task task) {
        status.setText(progress);
        for (Button button : buttons) button.setEnabled(false);
        worker.execute(() -> {
            String result;
            try {
                result = task.run();
            } catch (AdbPairingRequiredException e) {
                result = "Not paired yet. Follow the steps in the Setup tab.";
            } catch (Exception e) {
                Log.e("HzChanger", progress, e);
                result = "Failed: " + (e.getMessage() == null ? e.toString() : e.getMessage());
            }
            String message = result;
            runOnUiThread(() -> {
                status.setText(message);
                for (Button button : buttons) button.setEnabled(true);
            });
        });
    }

    /**
     * Opens a page in Android's own Settings app, beside this one so the pairing window stays open.
     * Without the package name, Horizon OS can send the request to Meta's settings instead.
     */
    private void openSettings(Intent page) {
        page.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_LAUNCH_ADJACENT);
        try {
            startActivity(new Intent(page).setPackage(ANDROID_SETTINGS));
        } catch (ActivityNotFoundException | SecurityException blocked) {
            try {
                startActivity(page);
            } catch (ActivityNotFoundException | SecurityException e) {
                status.setText("This headset blocked that page. Try the other buttons.");
            }
        }
    }

    @Override
    protected void onDestroy() {
        if (keepTimer != null) {
            stopTimer();
            undo();
        }
        worker.shutdown();
        super.onDestroy();
    }

    private TextView text(String value, int sp, int color) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(sp);
        view.setTextColor(color);
        view.setPadding(0, dp(8), 0, dp(8));
        page.addView(view);
        return view;
    }

    private EditText field(String hint) {
        EditText view = new EditText(this);
        view.setHint(hint);
        view.setInputType(InputType.TYPE_CLASS_NUMBER);
        view.setFilters(new android.text.InputFilter[]{new android.text.InputFilter.LengthFilter(6)});
        add(view);
        return view;
    }

    private Button button(String label, Runnable action) {
        Button view = new Button(this);
        view.setText(label);
        view.setTextSize(17);
        view.setAllCaps(false);
        view.setTextColor(Color.WHITE);
        view.setStateListAnimator(null);
        view.setBackground(new RippleDrawable(ColorStateList.valueOf(0x66FFFFFF), rounded(CHIP, 14), null));
        view.setOnClickListener(v -> action.run());
        buttons.add(view);
        return view;
    }

    private void add(View view) {
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(56));
        params.topMargin = dp(6);
        page.addView(view, params);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
