# טייקון ישראלי: משחק הנדל"ן

משחק לוח ישראלי תלת ממדי לאנדרואיד ולאייפון. מקור אחד (תיקיית `web`) משמש את שתי האפליקציות.

| תיקייה | מה יש בה |
|---|---|
| `web/` | המשחק עצמו: `index.html`, מנוע התלת ממד `three.min.js` והגופנים. הכול מקומי, בלי תלות ברשת |
| `android/` | עטיפת אנדרואיד (WebView) |
| `ios/` | עטיפת iPhone (WKWebView) |
| `build/`, `.github/workflows/` | בנייה בענן, חתימה והעלאה לחנויות |
| `store/` | טקסטים, אייקונים וצילומי מסך לחנויות |
| `docs/` | דף המשחק ומדיניות הפרטיות (GitHub Pages) |

## בנייה
- כל דחיפה ל-main בונה AAB ו-APK חתומים (צריך את הסודות `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`).
- בניית iPhone ידנית: Actions, "Build iPhone app", Run workflow (צריך `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8`, `APPLE_TEAM_ID`).
- הגרסה נקבעת ב-`version.txt`.

## אונליין
שרת החדרים ולוח המובילים נמצאים בריפו `tycoon-rooms` (Cloudflare Workers). הכתובת מוגדרת ב-`web/index.html` תחת `SERVER_URL`.

## פרסומות
בגרסה הראשונה הפרסומות כבויות (`android/admob.properties`, `ios/Tycoon/AdsConfig.swift`). כדי להפעיל: יוצרים אפליקציות ויחידות ב-AdMob, מזינים את המזהים ומחברים קריאות להצגת פרסומות במשחק.
