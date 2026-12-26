# חומרי הייצור של הסרטונים

קבצי המקור שמהם נוצרו `videos/v1–v4.mp4`. הקורס עצמו לא משתמש בתיקייה הזאת.

## `video/` – אנימציה ורינדור
- `stage.html` – ארבע האנימציות (`V[1..4]`), כל אחת פונקציה דטרמיניסטית `render(t)`. פותחים עם `?v=1` עד `?v=4`.
- `render.py` – מצלם פריים אחרי פריים עם Playwright, מתאים את זמני האנימציה לזמני הקריינות (`np.interp` לפי `narration/plan.json`), מקודד ב-ffmpeg (libx264 crf20) ומצרף את `narration/mixN.m4a`. התוצאה ב-`video/out3/`.
  הרצה: `python render.py 1 2 3 4` (או רק מספרי הסרטונים שצריך).
- `stills.py` – תמונות בדיקה מכמה רגעים בכל סרטון.
- `og.html` – מקור התמונה הממוזערת `og.jpg` (1200x630).
- התקנה חד-פעמית: `npm install` (גופן Rubik), `pip install playwright numpy` ו-`playwright install chromium`, ו-ffmpeg.

## `narration/` – קריינות ומוזיקה
- `lines.json` – טקסט הקריינות של כל סרטון, שורה אחרי שורה.
- `lines_gemini.json`, `gemini_tts.py`, `run_gemini.bat` – הפקת הקריינות ב-Gemini TTS (קול Puck, temperature 0.6) **במחשב של הדר**. המפתח נקרא מ-`gemini_key.txt` שנמצא רק אצלה.
- `split.py` – חותך קריינות של סרטון שלם (`g_vN.wav`) לשורות, לפי השקטים.
- `vN_M.wav` – שורות הקריינות הסופיות (Puck).
- `plan.py` → `plan.json` – תזמון כל שורה בסרטון.
- `music.py` → `musicN.wav` – מוזיקת רקע עדינה שנוצרת בקוד.
- `mix.py` → `mixN.m4a` – מיקס של קריינות ומוזיקה עם נרמול עוצמה.

## סדר עבודה להחלפת קריינות בסרטון
1. לעדכן את הטקסט ב-`lines.json` / `lines_gemini.json`.
2. להפיק קריינות במחשב של הדר (`run_gemini.bat`) ולחתוך (`split.py`), או להחליף ישירות את `vN_M.wav`.
3. בתוך `narration/`: `python plan.py`, `python music.py`, `python mix.py`.
4. בתוך `video/`: `python render.py N`, ולהעתיק את `out3/vN.mp4` ל-`videos/`.
5. לבדוק שהסרטון עד 30 שניות. לשאול את הדר לפני push.
