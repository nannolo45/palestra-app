package io.github.nannolo45.palestra;

import android.content.ComponentName;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.Arrays;
import java.util.List;

// The launcher icon follows the theme chosen in Tema (v49). Each theme has its own launcher entry, an
// <activity-alias> ".Icon<Theme>" (added to the manifest by apk/build.sh); exactly one of them is enabled.
// Switching entries while the app is on screen can close it on some phones, so setIcon() only remembers the
// theme, and MainActivity calls apply() when the app goes to the background.
@CapacitorPlugin(name = "AppIcon")
public class AppIconPlugin extends Plugin {
    static final List<String> THEMES = Arrays.asList("svizzero", "grafite", "salvia", "sabbia");
    static final String DEFAULT = "svizzero"; // the entry enabled in the manifest
    private static final String PREFS = "palestra-icon";

    @PluginMethod
    public void setIcon(PluginCall call) {
        String theme = call.getString("theme", "");
        if (!THEMES.contains(theme)) { call.reject("unknown theme " + theme); return; }
        Context c = getContext();
        prefs(c).edit().putString("want", theme).apply();
        JSObject r = new JSObject();
        r.put("current", current(c));
        r.put("pending", !theme.equals(current(c)));
        call.resolve(r);
    }

    private static SharedPreferences prefs(Context c) { return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE); }

    private static ComponentName alias(Context c, String theme) {
        String name = "Icon" + Character.toUpperCase(theme.charAt(0)) + theme.substring(1);
        return new ComponentName(c.getPackageName(), c.getPackageName() + "." + name);
    }

    private static boolean enabled(Context c, String theme) {
        int s = c.getPackageManager().getComponentEnabledSetting(alias(c, theme));
        if (s == PackageManager.COMPONENT_ENABLED_STATE_DEFAULT) return theme.equals(DEFAULT);
        return s == PackageManager.COMPONENT_ENABLED_STATE_ENABLED;
    }

    /** The theme whose launcher entry is on now. */
    static String current(Context c) {
        for (String t : THEMES) if (enabled(c, t)) return t;
        return DEFAULT;
    }

    /** Switch the launcher entry to the remembered theme, if it changed. Never throws. */
    static void apply(Context c) {
        try {
            String want = prefs(c).getString("want", null);
            if (want == null || !THEMES.contains(want)) return;
            PackageManager pm = c.getPackageManager();
            if (enabled(c, want) && THEMES.stream().filter(t -> !t.equals(want)).noneMatch(t -> enabled(c, t))) return;
            // the new entry first, so the launcher is never left without Palestra
            pm.setComponentEnabledSetting(alias(c, want), PackageManager.COMPONENT_ENABLED_STATE_ENABLED, PackageManager.DONT_KILL_APP);
            for (String t : THEMES) {
                if (t.equals(want)) continue;
                pm.setComponentEnabledSetting(alias(c, t), PackageManager.COMPONENT_ENABLED_STATE_DISABLED, PackageManager.DONT_KILL_APP);
            }
        } catch (Exception e) { /* keep the icon there is */ }
    }
}
