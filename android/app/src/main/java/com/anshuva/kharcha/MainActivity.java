package com.anshuva.kharcha;

import android.Manifest;
import android.app.Activity;
import android.content.ContentValues;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.hardware.biometrics.BiometricManager;
import android.hardware.biometrics.BiometricPrompt;
import android.hardware.fingerprint.FingerprintManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.os.Environment;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.provider.MediaStore;
import android.graphics.Insets;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.widget.FrameLayout;
import android.window.OnBackInvokedCallback;
import android.window.OnBackInvokedDispatcher;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

public class MainActivity extends Activity {
    private WebView web;
    private FrameLayout root;
    private boolean darkBars = false;
    private int insTop = 0, insBottom = 0;
    /** Android 15+ (and every app targeting 35+) draws edge-to-edge: we size the page ourselves. */
    private static final boolean EDGE = Build.VERSION.SDK_INT >= 35;
    private ValueCallback<Uri[]> fileCb;
    private static final int PICK = 41;
    private static final int NOTIF_REQ = 42;
    private static final int STORAGE_REQ = 43;
    private boolean pageReady = false;
    private String pendingAction = null;
    private Updater updater;
    /** The running screen, so UpdateReceiver can report an install result back to the page. */
    private static java.lang.ref.WeakReference<MainActivity> current = new java.lang.ref.WeakReference<MainActivity>(null);

    static void installResult(String code, String msg) {
        MainActivity m = current.get();
        if (m != null) m.evalJs("window.onUpdInstall&&onUpdInstall(" + q(code) + "," + q(msg) + ")");
    }

    @Override protected void onDestroy() {
        if (current.get() == this) current.clear();
        super.onDestroy();
    }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        current = new java.lang.ref.WeakReference<MainActivity>(this);
        updater = new Updater(this);
        updater.cleanup(); // remove a downloaded update that was already installed or abandoned
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#F5F2EA"));
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#F5F2EA"));
        root.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(root);
        if (EDGE) root.setOnApplyWindowInsetsListener(new InsetsListener());
        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT, new BackCallback());
        }
        applyBars(false);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowFileAccessFromFileURLs(false);
        s.setAllowUniversalAccessFromFileURLs(false);
        s.setGeolocationEnabled(false);
        s.setTextZoom(100);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.addJavascriptInterface(new Bridge(), "Android");
        web.setWebViewClient(new Client());
        web.setWebChromeClient(new Chrome());
        readAction(getIntent());
        web.loadUrl("file:///android_asset/index.html");
    }

    class Client extends WebViewClient {
        @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            if ("file".equals(u.getScheme())) return false;
            // Web links (e.g. the developer's site) open in the phone's browser, never inside Kharcha. HTTPS only.
            if ("https".equals(u.getScheme())) {
                try { startActivity(new Intent(Intent.ACTION_VIEW, u).addCategory(Intent.CATEGORY_BROWSABLE)); } catch (Exception e) {}
            }
            return true;
        }
        @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
            // The page engine crashed or was killed to free memory: rebuild the screen instead of crashing.
            recreate();
            return true;
        }
        @Override public void onPageFinished(WebView v, String url) {
            pageReady = true;
            pushInsets();
            deliverAction();
        }
    }

    class Chrome extends WebChromeClient {
        @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
            if (fileCb != null) fileCb.onReceiveValue(null);
            fileCb = cb;
            Intent i = new Intent(Intent.ACTION_GET_CONTENT);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType("*/*");
            try { startActivityForResult(Intent.createChooser(i, "Choose backup"), PICK); }
            catch (Exception e) { fileCb = null; return false; }
            return true;
        }
    }

    // ---------- launch actions (home-screen shortcut / reminder tap) ----------
    private void readAction(Intent i) {
        if (i == null) return;
        Uri d = i.getData();
        if (d != null && "kharcha".equals(d.getScheme()) && "add".equals(d.getHost())) pendingAction = "add";
    }

    private void deliverAction() {
        if (pageReady && pendingAction != null) {
            evalJs("window.onLaunchAction&&onLaunchAction('" + pendingAction + "')");
            pendingAction = null;
        }
    }

    @Override protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        setIntent(i);
        readAction(i);
        deliverAction();
    }

    @Override protected void onActivityResult(int req, int res, Intent data) {
        if (req == PICK && fileCb != null) {
            Uri[] r = (res == RESULT_OK && data != null && data.getData() != null) ? new Uri[]{data.getData()} : null;
            fileCb.onReceiveValue(r);
            fileCb = null;
        }
        super.onActivityResult(req, res, data);
    }

    @Override public void onRequestPermissionsResult(int req, String[] perms, int[] res) {
        super.onRequestPermissionsResult(req, perms, res);
        boolean ok = res.length > 0 && res[0] == PackageManager.PERMISSION_GRANTED;
        if (req == NOTIF_REQ) evalJs("window.onNotifPerm&&onNotifPerm(" + ok + ")");
        if (req == STORAGE_REQ) evalJs("window.onStoragePerm&&onStoragePerm(" + ok + ")");
    }

    // ---------- back: predictive-back callback on Android 13+, legacy key below ----------
    class BackCallback implements OnBackInvokedCallback {
        @Override public void onBackInvoked() { goBack(); }
    }

    void goBack() {
        web.evaluateJavascript("window.handleBack&&window.handleBack()", new BackResult());
    }

    @Override public void onBackPressed() { goBack(); }

    // ---------- edge-to-edge insets ----------
    class InsetsListener implements View.OnApplyWindowInsetsListener {
        @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets in) {
            Insets bars = in.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
            Insets ime = in.getInsets(WindowInsets.Type.ime());
            boolean kb = in.isVisible(WindowInsets.Type.ime()) && ime.bottom > bars.bottom;
            // Keyboard open: shrink the page above it. Closed: let the page reach the bottom and pad in CSS.
            v.setPadding(bars.left, 0, bars.right, kb ? ime.bottom : 0);
            insTop = bars.top;
            insBottom = kb ? 0 : bars.bottom;
            pushInsets();
            return WindowInsets.CONSUMED;
        }
    }

    void pushInsets() {
        if (!EDGE || web == null) return;
        float d = getResources().getDisplayMetrics().density;
        final String js = "document.documentElement.style.setProperty('--sat','" + Math.round(insTop / d) + "px');"
            + "document.documentElement.style.setProperty('--sab','" + Math.round(insBottom / d) + "px')";
        evalJs(js);
    }

    class BackResult implements ValueCallback<String> {
        @Override public void onReceiveValue(String v) { if (!"true".equals(v)) finish(); }
    }

    @Override protected void onPause() { super.onPause(); web.evaluateJavascript("window.onPauseApp&&onPauseApp()", null); }
    @Override protected void onResume() { super.onResume(); if (web != null) web.evaluateJavascript("window.onResumeApp&&onResumeApp()", null); }

    // ---------- system bars ----------
    void applyBars(boolean dark) {
        darkBars = dark;
        int bg = Color.parseColor(dark ? "#111311" : "#F5F2EA");
        root.setBackgroundColor(bg);
        web.setBackgroundColor(bg);
        if (Build.VERSION.SDK_INT >= 29) {
            // No grey/white see-through strip behind 3-button navigation: the app paints that area itself
            getWindow().setNavigationBarContrastEnforced(false);
            getWindow().setStatusBarContrastEnforced(false);
        }
        if (!EDGE) {
            // Before Android 15 the bars are opaque and coloured by the app.
            getWindow().setStatusBarColor(bg);
            getWindow().setNavigationBarColor(Color.parseColor(dark ? "#191C1A" : "#FFFDF8"));
        }
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController c = getWindow().getInsetsController();
            if (c != null) {
                int mask = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS | WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                c.setSystemBarsAppearance(dark ? 0 : mask, mask);
            }
        } else {
            View d = getWindow().getDecorView();
            int f = d.getSystemUiVisibility();
            if (dark) {
                f &= ~View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
                if (Build.VERSION.SDK_INT >= 26) f &= ~View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
            } else {
                f |= View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
                if (Build.VERSION.SDK_INT >= 26) f |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
            }
            d.setSystemUiVisibility(f);
        }
    }

    // ---------- fingerprint ----------
    boolean biometricAvailable() {
        try {
            if (Build.VERSION.SDK_INT >= 30) {
                BiometricManager bm = getSystemService(BiometricManager.class);
                return bm != null && bm.canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_WEAK) == BiometricManager.BIOMETRIC_SUCCESS;
            } else if (Build.VERSION.SDK_INT == 29) {
                BiometricManager bm = getSystemService(BiometricManager.class);
                return bm != null && bm.canAuthenticate() == BiometricManager.BIOMETRIC_SUCCESS;
            } else if (Build.VERSION.SDK_INT == 28) {
                FingerprintManager fm = (FingerprintManager) getSystemService(FINGERPRINT_SERVICE);
                return fm != null && fm.isHardwareDetected() && fm.hasEnrolledFingerprints();
            }
        } catch (Exception e) {}
        return false;
    }

    class BioCallback extends BiometricPrompt.AuthenticationCallback {
        @Override public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult r) { evalJs("window.onBio&&onBio(true,'')"); }
        @Override public void onAuthenticationError(int code, CharSequence msg) {
            boolean quiet = code == BiometricPrompt.BIOMETRIC_ERROR_USER_CANCELED || code == BiometricPrompt.BIOMETRIC_ERROR_CANCELED;
            evalJs("window.onBio&&onBio(false," + q(quiet || msg == null ? "" : msg.toString()) + ")");
        }
    }

    class UsePin implements DialogInterface.OnClickListener {
        @Override public void onClick(DialogInterface d, int w) { evalJs("window.onBio&&onBio(false,'')"); }
    }

    void startBiometric(String title, String sub) {
        if (Build.VERSION.SDK_INT < 28) { evalJs("window.onBio&&onBio(false,'Fingerprint needs Android 9 or newer')"); return; }
        try {
            BiometricPrompt.Builder b = new BiometricPrompt.Builder(this).setTitle(title).setSubtitle(sub)
                .setNegativeButton("Use PIN", getMainExecutor(), new UsePin());
            if (Build.VERSION.SDK_INT >= 29) b.setConfirmationRequired(false);
            b.build().authenticate(new CancellationSignal(), getMainExecutor(), new BioCallback());
        } catch (Exception e) {
            evalJs("window.onBio&&onBio(false,'Fingerprint unavailable')");
        }
    }

    void evalJs(final String js) {
        runOnUiThread(new Runnable() { public void run() { web.evaluateJavascript(js, null); }});
    }

    static String q(String s) {
        return "'" + s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029") + "'";
    }

    class Bridge {
        @JavascriptInterface public void vibrate(int ms) {
            try {
                Vibrator v = (Vibrator) getSystemService(VIBRATOR_SERVICE);
                if (Build.VERSION.SDK_INT >= 26) v.vibrate(VibrationEffect.createOneShot(ms, VibrationEffect.DEFAULT_AMPLITUDE));
                else v.vibrate(ms);
            } catch (Exception e) {}
        }

        @JavascriptInterface public boolean canBiometric() { return biometricAvailable(); }

        // ---- durable copy of the data (written immediately, atomically) ----
        @JavascriptInterface public boolean persist(String json) {
            synchronized (MainActivity.class) {
                try {
                    File tmp = new File(getFilesDir(), "kharcha_data.json.tmp");
                    FileOutputStream o = new FileOutputStream(tmp);
                    o.write(json.getBytes(StandardCharsets.UTF_8));
                    o.getFD().sync();
                    o.close();
                    return tmp.renameTo(new File(getFilesDir(), "kharcha_data.json"));
                } catch (Exception e) { return false; }
            }
        }

        @JavascriptInterface public String restore() {
            synchronized (MainActivity.class) {
                try {
                    File f = new File(getFilesDir(), "kharcha_data.json");
                    if (!f.exists()) return "";
                    byte[] b = new byte[(int) f.length()];
                    FileInputStream in = new FileInputStream(f);
                    int off = 0, n;
                    while (off < b.length && (n = in.read(b, off, b.length - off)) > 0) off += n;
                    in.close();
                    return new String(b, 0, off, StandardCharsets.UTF_8);
                } catch (Exception e) { return ""; }
            }
        }

        @JavascriptInterface public void biometric(final String title, final String sub) {
            runOnUiThread(new Runnable() { public void run() { startBiometric(title, sub); }});
        }

        @JavascriptInterface public void setSecure(final boolean on) {
            runOnUiThread(new Runnable() { public void run() {
                if (on) getWindow().setFlags(WindowManager.LayoutParams.FLAG_SECURE, WindowManager.LayoutParams.FLAG_SECURE);
                else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_SECURE);
            }});
        }

        @JavascriptInterface public void setBars(final boolean dark) {
            runOnUiThread(new Runnable() { public void run() { applyBars(dark); }});
        }

        // ---- reminders ----
        @JavascriptInterface public void requestNotif() {
            if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                runOnUiThread(new Runnable() { public void run() { requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, NOTIF_REQ); }});
            } else {
                evalJs("window.onNotifPerm&&onNotifPerm(true)");
            }
        }

        @JavascriptInterface public boolean setReminder(boolean on, int hour, int minute) {
            ReminderReceiver.save(MainActivity.this, on, hour, minute);
            ReminderReceiver.schedule(MainActivity.this);
            return true;
        }

        @JavascriptInterface public void testReminder() {
            ReminderReceiver.notify(MainActivity.this, "Test reminder", "Reminders are working. Tap to add an expense.");
        }

        @JavascriptInterface public void httpGet(final String url, final String ok, final String err) {
            if (!url.startsWith("https://open.er-api.com/")) return;
            if (!ok.matches("[A-Za-z_]+") || !err.matches("[A-Za-z_]+")) return;
            new Thread(new Runnable() { public void run() {
                try {
                    HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                    c.setConnectTimeout(10000); c.setReadTimeout(10000);
                    // Generic label: do not reveal phone model or Android version to the rate server
                    c.setRequestProperty("User-Agent", "Kharcha");
                    c.setRequestProperty("Accept", "application/json");
                    c.setUseCaches(false);
                    BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), StandardCharsets.UTF_8));
                    StringBuilder sb = new StringBuilder(); String l;
                    while ((l = r.readLine()) != null) sb.append(l);
                    r.close();
                    evalJs("window." + ok + "(" + q(sb.toString()) + ")");
                } catch (Exception e) {
                    evalJs("window." + err + "()");
                }
            }}).start();
        }

        // ---- in-app updates from GitHub Releases (see Updater) ----
        @JavascriptInterface public String appVersion() { return updater.installedVersion(); }
        @JavascriptInterface public void updCheck() { updater.check(); }
        @JavascriptInterface public void updDownload() { updater.download(); }
        @JavascriptInterface public void updCancel() { updater.cancelDownload(); }
        @JavascriptInterface public boolean updCanInstall() { return updater.canInstall(); }
        @JavascriptInterface public void updOpenSettings() {
            runOnUiThread(new Runnable() { public void run() { updater.openInstallSettings(); }});
        }
        @JavascriptInterface public void updInstall() { updater.install(); }

        @JavascriptInterface public String saveFile(String name, String content, String mime) {
            try {
                name = name.replaceAll("[^A-Za-z0-9._-]", "_");
                byte[] data = content.getBytes(StandardCharsets.UTF_8);
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentValues v = new ContentValues();
                    v.put(MediaStore.Downloads.DISPLAY_NAME, name);
                    v.put(MediaStore.Downloads.MIME_TYPE, mime);
                    v.put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/Kharcha");
                    Uri u = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                    OutputStream o = getContentResolver().openOutputStream(u);
                    o.write(data); o.close();
                    return "Downloads/Kharcha/" + name;
                } else {
                    // Android 7–9: the public Downloads folder needs the storage permission, asked only when saving
                    if (checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED) {
                        runOnUiThread(new Runnable() { public void run() {
                            requestPermissions(new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE}, STORAGE_REQ);
                        }});
                        return "PERM";
                    }
                    File dir = new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS), "Kharcha");
                    if (!dir.exists()) dir.mkdirs();
                    File f = new File(dir, name);
                    FileOutputStream o = new FileOutputStream(f);
                    o.write(data); o.close();
                    return "Downloads/Kharcha/" + name;
                }
            } catch (Exception e) { return ""; }
        }

        @JavascriptInterface public void shareText(String text) {
            final Intent i = new Intent(Intent.ACTION_SEND);
            i.setType("text/plain");
            i.putExtra(Intent.EXTRA_TEXT, text);
            runOnUiThread(new Runnable() { public void run() { startActivity(Intent.createChooser(i, "Share via")); }});
        }
    }
}
