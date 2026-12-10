package com.myra.android;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.PermissionRequest;

import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;
import com.chaquo.python.PyObject;

import java.io.File;
import java.util.ArrayList;
import java.util.List;

public class MainActivity extends Activity {

    private WebView webView;
    private PermissionRequest pendingWebPermissionRequest;

    private static final int WEB_PERMISSION_REQUEST = 1001;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        webView = new WebView(this);

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);

        webView.setWebViewClient(new WebViewClient());

        webView.setWebChromeClient(new WebChromeClient() {

            @Override
            public void onPermissionRequest(PermissionRequest request) {
                runOnUiThread(() -> handleWebPermission(request));
            }

            @Override
            public void onPermissionRequestCanceled(
                    PermissionRequest request) {

                if (pendingWebPermissionRequest == request) {
                    pendingWebPermissionRequest = null;
                }
            }
        });

        setContentView(webView);

        showMessage("MYRA is starting...");

        new Thread(() -> {
            try {
                if (!Python.isStarted()) {
                    Python.start(
                        new AndroidPlatform(getApplicationContext())
                    );
                }

                Python py = Python.getInstance();

                // Android backend and private storage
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

                // Start Python web server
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

    private void handleWebPermission(PermissionRequest request) {

        // Only allow the local MYRA server
        Uri origin = request.getOrigin();
        String host = origin.getHost();

        if (host == null ||
            !(host.equals("localhost") ||
              host.equals("127.0.0.1") ||
              host.equals("::1"))) {

            request.deny();
            return;
        }

        if (pendingWebPermissionRequest != null) {
            pendingWebPermissionRequest.deny();
        }

        pendingWebPermissionRequest = request;

        List<String> needed = new ArrayList<>();

        String[] resources = request.getResources();

        for (String resource : resources) {

            if (resource.equals(
                    PermissionRequest.RESOURCE_AUDIO_CAPTURE)) {

                if (checkSelfPermission(
                        Manifest.permission.RECORD_AUDIO)
                        != PackageManager.PERMISSION_GRANTED) {

                    if (!needed.contains(
                            Manifest.permission.RECORD_AUDIO)) {
                        needed.add(Manifest.permission.RECORD_AUDIO);
                    }
                }
            }

            if (resource.equals(
                    PermissionRequest.RESOURCE_VIDEO_CAPTURE)) {

                if (checkSelfPermission(
                        Manifest.permission.CAMERA)
                        != PackageManager.PERMISSION_GRANTED) {

                    if (!needed.contains(
                            Manifest.permission.CAMERA)) {
                        needed.add(Manifest.permission.CAMERA);
                    }
                }
            }
        }

        if (needed.isEmpty()) {
            grantWebPermissions();
        } else {
            requestPermissions(
                needed.toArray(new String[0]),
                WEB_PERMISSION_REQUEST
            );
        }
    }

    private void grantWebPermissions() {

        if (pendingWebPermissionRequest == null) {
            return;
        }

        List<String> granted = new ArrayList<>();

        for (String resource :
                pendingWebPermissionRequest.getResources()) {

            if (resource.equals(
                    PermissionRequest.RESOURCE_AUDIO_CAPTURE)) {

                if (checkSelfPermission(
                        Manifest.permission.RECORD_AUDIO)
                        == PackageManager.PERMISSION_GRANTED) {

                    granted.add(resource);
                }
            }

            if (resource.equals(
                    PermissionRequest.RESOURCE_VIDEO_CAPTURE)) {

                if (checkSelfPermission(
                        Manifest.permission.CAMERA)
                        == PackageManager.PERMISSION_GRANTED) {

                    granted.add(resource);
                }
            }
        }

        PermissionRequest request = pendingWebPermissionRequest;
        pendingWebPermissionRequest = null;

        if (granted.isEmpty()) {
            request.deny();
        } else {
            request.grant(granted.toArray(new String[0]));
        }
    }

    @Override
    public void onRequestPermissionsResult(
            int requestCode,
            String[] permissions,
            int[] grantResults) {

        super.onRequestPermissionsResult(
            requestCode,
            permissions,
            grantResults
        );

        if (requestCode == WEB_PERMISSION_REQUEST) {
            grantWebPermissions();
        }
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
    protected void onDestroy() {

        if (pendingWebPermissionRequest != null) {
            pendingWebPermissionRequest.deny();
            pendingWebPermissionRequest = null;
        }

        if (webView != null) {
            webView.destroy();
            webView = null;
        }

        super.onDestroy();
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
