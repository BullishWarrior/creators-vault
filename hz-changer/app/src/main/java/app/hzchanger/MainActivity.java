package app.hzchanger;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.os.CountDownTimer;
import android.provider.Settings;
import android.text.InputType;
import android.util.Log;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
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
    private static final String ANDROID_SETTINGS = "com.android.settings";
    private static final int SLIDER_MIN = 5;
    private static final int SLIDER_MAX = 320;
    private static final int[] SLOW_RATES = {45, 40, 36, 30, 24, 20};
    // Rates above this undo themselves unless the user confirms the display still works.
    private static final int USUAL_MAX = 120;
    private static final int KEEP_SECONDS = 15;
    private static final int PREDICTION_MAX = 100;

    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final List<Button> buttons = new ArrayList<>();
    private HzController controller;
    private LinearLayout page;
    private TextView status;
    private CountDownTimer keepTimer;
    private Rate previousRate = Rate.DEFAULT;

    private interface Task {
        String run() throws Exception;
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        controller = new HzController(this);

        page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(24), dp(20), dp(24), dp(24));
        ScrollView scroll = new ScrollView(this);
        scroll.addView(page);

        text("Hz Changer", 28, Color.WHITE);
        status = text("Pick a rate. First time? Do the setup below.", 18, 0xFF8FC7FF);

        // The status stays put while the rest scrolls, so results are always visible.
        page.removeView(status);
        status.setPadding(dp(24), dp(12), dp(24), dp(12));
        status.setBackgroundColor(0xFF1E2530);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.addView(status, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT));
        root.addView(scroll, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1));
        setContentView(root);

        text("Screen rate (Hz)", 20, Color.WHITE);
        addRow(RATES);
        text("Slower than 60 (game FPS)", 20, Color.WHITE);
        addRow(SLOW_RATES);
        text("The screen can't go below 60 Hz, so these slow the game instead. In OVR Metrics Tool, look at "
                + "FPS, not Hz. Close your game first. The headset will blink off and on. Low rates can make "
                + "you feel sick.", 14, 0xFFFFC773);
        addSlider();
        addPredictionSlider();
        add(button("Reset everything", () -> run("Resetting…", () -> {
            controller.reset();
            return "Everything is back to default. Close and reopen your game.";
        })));
        add(button("Check current setting", () -> run("Checking…", () -> describe(controller.read()))));

        text("One-time setup", 22, Color.WHITE);
        text("Step 1. Open About, scroll down and tap Build number 7 times.", 16, 0xFFDDE2EA);
        add(button("Open About", () -> openSettings(new Intent(Settings.ACTION_DEVICE_INFO_SETTINGS))));
        text("Step 2. Open Developer options and turn on Wireless debugging. Then tap the words Wireless "
                + "debugging, and \"Pair device with pairing code\".", 16, 0xFFDDE2EA);
        add(button("Open Developer options", () -> openSettings(
                new Intent(Settings.ACTION_APPLICATION_DEVELOPMENT_SETTINGS)
                        .putExtra(":settings:fragment_args_key", "toggle_adb_wireless"))));
        text("If those open the normal Quest settings, use this button, then tap Open on the page it shows.",
                14, 0xFFB5BDC9);
        add(button("Backup: App info", () -> openSettings(new Intent(
                Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + ANDROID_SETTINGS)))));
        text("Step 3. Keep the code window open beside this one. Type its 6-digit code here. The 5-digit "
                + "code in Quest settings is a different one.", 16, 0xFFDDE2EA);
        EditText code = field("6-digit pairing code");
        EditText port = field("Pairing port (only if it isn't found)");
        add(button("Pair", () -> pair(code.getText().toString(), port.getText().toString())));

        text("The setting clears when the headset restarts. You may also need to turn Wireless debugging "
                + "back on then. Turn it off when you don't need it.", 14, 0xFFB5BDC9);
    }

    private void addRow(int[] rates) {
        LinearLayout row = new LinearLayout(this);
        page.addView(row);
        for (int rate : rates) {
            Button button = button(Integer.toString(rate), () -> apply(rate));
            row.addView(button, new LinearLayout.LayoutParams(0, dp(72), 1));
        }
    }

    private void addSlider() {
        TextView label = text("", 20, Color.WHITE);
        SeekBar slider = new SeekBar(this);
        slider.setMin(SLIDER_MIN);
        slider.setMax(SLIDER_MAX);
        add(slider);
        TextView hint = text("", 14, 0xFFFFC773);
        slider.setOnSeekBarChangeListener(new SliderListener(hz -> {
            label.setText("Custom: " + hz);
            hint.setText(hint(hz));
        }));
        slider.setProgress(72);
        add(button("Apply custom rate", () -> apply(slider.getProgress())));
    }

    private void addPredictionSlider() {
        TextView label = text("", 20, Color.WHITE);
        SeekBar slider = new SeekBar(this);
        slider.setMax(PREDICTION_MAX);
        add(slider);
        text("Experimental. Uses unofficial settings that newer headset software may ignore. If tracking "
                + "feels wrong, set it to 0. Some games ban players for this.", 14, 0xFFFFC773);
        slider.setOnSeekBarChangeListener(new SliderListener(
                amount -> label.setText("Controller prediction: " + (amount == 0 ? "off" : amount))));
        label.setText("Controller prediction: off");
        add(button("Apply prediction", () -> {
            int amount = slider.getProgress();
            run("Setting prediction…", () -> {
                controller.setPrediction(amount);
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

    private void apply(int hz) {
        Rate rate = Rate.closest(hz);
        boolean unusual = hz > USUAL_MAX;
        run("Setting " + rate + "…", () -> {
            Rate before = unusual ? controller.read() : Rate.DEFAULT;
            controller.set(rate);
            if (unusual) {
                if (isDestroyed()) {
                    controller.set(before);
                    return describe(before);
                }
                runOnUiThread(() -> askToKeep(hz, before));
            }
            return describe(rate) + " Close and reopen your game. No change? Press the power button "
                    + "to sleep the headset, then wake it.";
        });
    }

    /** Undoes an unusual rate unless the user confirms, in case the display became unusable. */
    private void askToKeep(int hz, Rate before) {
        previousRate = before;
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
            controller.set(previousRate);
            return describe(previousRate);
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
            return "Paired. Now pick a rate.";
        });
    }

    private static String describe(Rate rate) {
        return "Set to " + rate + ".";
    }

    private void run(String progress, Task task) {
        status.setText(progress);
        for (Button button : buttons) button.setEnabled(false);
        worker.execute(() -> {
            String result;
            try {
                result = task.run();
            } catch (AdbPairingRequiredException e) {
                result = "Not paired yet. Do the one-time setup below.";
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
        view.setTextSize(18);
        view.setAllCaps(false);
        view.setOnClickListener(v -> action.run());
        buttons.add(view);
        return view;
    }

    private void add(android.view.View view) {
        page.addView(view, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(60)));
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
