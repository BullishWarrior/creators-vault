package app.hzchanger;

import android.os.Build;

/** Everything the app can change, apart from pairing. AUTO leaves the choice to the headset or game. */
final class Setup {
    static final int AUTO = -1;
    static final int NORMAL_SHARPNESS = 100;

    final Rate rate;
    /** Percentage of the headset's normal width and height. */
    final int sharpness;
    final int cpu;
    final int gpu;
    final int edgeBlur;
    final int prediction;

    Setup(Rate rate, int sharpness, int cpu, int gpu, int edgeBlur, int prediction) {
        this.rate = rate;
        this.sharpness = sharpness;
        this.cpu = cpu;
        this.gpu = gpu;
        this.edgeBlur = edgeBlur;
        this.prediction = prediction;
    }

    static final Setup DEFAULT = new Setup(Rate.DEFAULT, NORMAL_SHARPNESS, AUTO, AUTO, AUTO, 0);

    /** A higher rate for quicker response, with lighter graphics so games can keep up with it. */
    static final Setup SMOOTH = new Setup(new Rate(90, 1), 85, AUTO, AUTO, 3, 0);

    Setup withRate(Rate value) {
        return new Setup(value, sharpness, cpu, gpu, edgeBlur, prediction);
    }

    Setup withGraphics(int sharpness, int cpu, int gpu, int edgeBlur) {
        return new Setup(rate, sharpness, cpu, gpu, edgeBlur, prediction);
    }

    Setup withPrediction(int value) {
        return new Setup(rate, sharpness, cpu, gpu, edgeBlur, value);
    }

    /** Meta's documented normal width for this headset. */
    static int normalWidth() {
        return Build.MODEL.contains("Quest 3") ? 1680 : isFirstQuest() ? 1216 : 1440;
    }

    /** Meta's documented normal height for this headset. */
    static int normalHeight() {
        return Build.MODEL.contains("Quest 3") ? 1760 : isFirstQuest() ? 1344 : 1584;
    }

    private static boolean isFirstQuest() {
        return Build.MODEL.equals("Quest");
    }

    String save() {
        return rate.hz + "," + rate.interval + "," + sharpness + "," + cpu + "," + gpu + "," + edgeBlur
                + "," + prediction;
    }

    static Setup load(String saved) {
        String[] parts = saved.split(",");
        int[] n = new int[7];
        for (int i = 0; i < n.length; i++) n[i] = Integer.parseInt(parts[i]);
        return new Setup(new Rate(n[0], n[1]), n[2], n[3], n[4], n[5], n[6]);
    }

    private static String level(int value) {
        return value == AUTO ? "auto" : Integer.toString(value);
    }

    @Override
    public String toString() {
        return "Speed: " + rate + "\nSharpness: " + sharpness + "%   CPU: " + level(cpu) + "   GPU: "
                + level(gpu) + "   Edge blur: " + level(edgeBlur)
                + (prediction == 0 ? "" : "   Prediction: " + prediction);
    }
}
