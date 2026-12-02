# הגשר בין JavaScript ל-Kotlin: אסור לשנות את שמות המתודות
-keepattributes JavascriptInterface
-keepclassmembers class com.sapirproductions.tycoon.AppBridge {
    @android.webkit.JavascriptInterface <methods>;
}
