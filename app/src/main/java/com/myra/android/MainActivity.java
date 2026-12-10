package com.myra.android;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebSettings;

import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;
import com.chaquo.python.PyObject;

import java.io.File;

public class MainActivity extends Activity {

    private WebView webView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        webView = new WebView(this);

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);

        webView.setWebViewClient(new WebViewClient());
        setContentView(webView);

        showMessage("MYRA is starting...");

        new Thread(() -> {
            try {
                if (!Python.isStarted()) {
                    Python.start(new AndroidPlatform(getApplicationContext()));
                }

                Python py = Python.getInstance();

                // Set Android backend and private storage BEFORE importing MYRA.
                PyObject os = py.getModule("os");
                PyObject environ = os.get("environ");

                environ.callAttr(
                    "__setitem__",
                    "MYRA_BACKEND",
                    "android"
                );

                String dataDir = new File(
                    getFilesDir(),
                    "myra"
                ).getAbsolutePath();

                environ.callAttr(
                    "__setitem__",
                    "MYRA_TERMUX_HOME",
                    dataDir
                );

                // Start Python web server and receive its local URL.
                String url = py.getModule("myra_termux.web")
                    .callAttr("start_android_server")
                    .toString();

                runOnUiThread(() -> webView.loadUrl(url));

            } catch (Throwable error) {
                String message = error.toString();

                runOnUiThread(() ->
                    showMessage("MYRA startup failed:\n" + message)
                );
            }
        }, "myra-python-start").start();
    }

    private void showMessage(String message) {
        if (webView == null) return;

        String safe = message
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;");

        String html =
            "<html><body style='background:#101820;color:white;"
            + "font-family:sans-serif;text-align:center;padding:30px;'>"
            + "<h2>MYRA</h2><p>" + safe + "</p></body></html>";

        webView.loadDataWithBaseURL(
            "http://localhost/",
            html,
            "text/html",
            "UTF-8",
            null
        );
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
