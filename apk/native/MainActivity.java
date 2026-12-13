package io.github.nannolo45.palestra;

import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.WebView;
import com.getcapacitor.BridgeActivity;

// Palestra's Android app. Everything is the web app (in assets/public); this only adds "share to Palestra":
// text shared from another app (a scheda from WhatsApp, notes…) opens in Importa, as the web app's ?text= does;
// and the launcher icon that follows the theme (AppIconPlugin).
public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(AppIconPlugin.class);
        super.onCreate(savedInstanceState);
        takeShared(getIntent());
    }

    @Override
    public void onStop() {
        super.onStop();
        // the icon of a theme changed in Tema: switched once the app is off screen
        if (!isChangingConfigurations()) AppIconPlugin.apply(this);
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        takeShared(intent);
    }

    private void takeShared(Intent intent) {
        if (intent == null || !Intent.ACTION_SEND.equals(intent.getAction())) return;
        String text = intent.getStringExtra(Intent.EXTRA_TEXT);
        if (text == null || text.trim().isEmpty()) return;
        if (bridge == null) return;
        WebView web = bridge.getWebView();
        if (web == null) return;
        String url = bridge.getLocalUrl() + "/?text=" + Uri.encode(text);
        web.post(() -> web.loadUrl(url));
        intent.setAction(Intent.ACTION_MAIN); // a later return to the app doesn't import it again
    }
}
