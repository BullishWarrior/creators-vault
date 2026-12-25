package app.hzchanger;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.os.Bundle;
import android.provider.Settings;
import android.text.InputType;
import android.util.Log;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

import io.github.muntashirakon.adb.AdbPairingRequiredException;

public final class MainActivity extends Activity {
    private static final int[] RATES = {60, 72, 80, 90};

    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final List<Button> buttons = new ArrayList<>();
    private HzController controller;
    private LinearLayout page;
    private TextView status;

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
        setContentView(scroll);

        text("Hz Changer", 28, Color.WHITE);
        status = text("Pick a rate. First time? Do the setup below.", 18, 0xFF8FC7FF);

        LinearLayout row = new LinearLayout(this);
        page.addView(row);
        for (int hz : RATES) {
            Button button = button(hz + " Hz", () -> apply(hz));
            row.addView(button, new LinearLayout.LayoutParams(0, dp(72), 1));
        }
        text("60 Hz is meant for Quest 2 video apps and may be ignored. 72 Hz is the safe low choice.",
                14, 0xFFB5BDC9);
        add(button("Reset to default", () -> apply(0)));
        add(button("Check current setting", () -> run("Checking…", () -> describe(controller.read()))));

        text("One-time setup", 22, Color.WHITE);
        text("1. Turn on developer mode for this headset in the Meta Horizon phone app.\n"
                + "2. Open developer settings below and turn on Wireless debugging.\n"
                + "3. Choose \"Pair device with pairing code\" and keep that window open.\n"
                + "4. Type the 6-digit code here and press Pair.", 16, 0xFFDDE2EA);
        add(button("Open developer settings", this::openSettings));
        EditText code = field("6-digit pairing code");
        EditText port = field("Pairing port (only if it isn't found)");
        add(button("Pair", () -> pair(code.getText().toString(), port.getText().toString())));

        text("The setting clears when the headset restarts. You may also need to turn Wireless debugging "
                + "back on then. Turn it off when you don't need it.", 14, 0xFFB5BDC9);
    }

    private void apply(int hz) {
        run(hz == 0 ? "Resetting…" : "Setting " + hz + " Hz…",
                () -> describe(controller.set(hz)) + " Close and reopen your game to use it.");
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

    private static String describe(int hz) {
        return hz == 0 ? "Set to the headset's default." : "Set to " + hz + " Hz.";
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

    private void openSettings() {
        try {
            startActivity(new Intent(Settings.ACTION_APPLICATION_DEVELOPMENT_SETTINGS)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        } catch (ActivityNotFoundException | SecurityException e) {
            status.setText("Couldn't open them. Go to Settings and look for Developer options.");
        }
    }

    @Override
    protected void onDestroy() {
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
