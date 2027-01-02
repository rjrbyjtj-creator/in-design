# REPLIK Meet backend

این سرویس مستقل از بک‌اند اصلی REPLIK است و فقط برای جلسه Codex Meet استفاده می‌شود.

## وضعیت پیاده‌سازی

- API صدور توکن LiveKit در سرور پیاده‌سازی شده است؛ Secret به مرورگر ارسال نمی‌شود.
- رابط `codex_meet.html` به این API متصل شده و پس از مجوز، صدای میکروفون را از طریق LiveKit منتشر می‌کند و صدای ترک‌های ورودی را پخش می‌کند.
- اتصال کاربر به اتاق صوتی قابل آزمایش است.
- دو Worker مجزای Agora برای Laira و Loki در Blueprint Render تعریف شده‌اند و API هنگام ورود کاربر هر دو را به اتاق dispatch می‌کند. فعال شدن پاسخ صوتی منوط به Deploy موفق Workerها و وارد کردن URLهای Gateway معتبر آن‌هاست.

## معماری هدف

```
codex_meet.html -> REPLIK Meet API (Render) -> صدور JWT
       |                                      |
       +-------------- LiveKit Cloud <--------+
                              ^
                              |
                     Agora agent workers
                       Laira + Loki
```

پروژه متن‌باز منتخب برای ارکستراسیون دو ایجنت: [Agora](https://github.com/0xyg3n/Agora) با مجوز MIT. این پوشه لایه API مستقل و مخصوص این مخزن است. ایمیج Worker در زمان Build، کد Agora را از upstream و روی commit ثابت `d731f3063db98be8fbd747c59739b9bdef977b7c` دریافت می‌کند؛ سورس upstream در این مخزن کپی نشده است.

## اجرای محلی

```bash
cd meet-backend
pip install -r requirements.txt
# متغیرهای .env.example را در محیط تنظیم کن
uvicorn main:app --host 0.0.0.0 --port 8000
```

آدرس سلامت: `GET /health`

## متغیرهای محیطی

- `LIVEKIT_URL`: آدرس WebSocket پروژه LiveKit Cloud با پیشوند `wss://`
- `LIVEKIT_API_KEY`: کلید API پروژه
- `LIVEKIT_API_SECRET`: Secret پروژه؛ فقط در Environment سرور
- `ALLOWED_ORIGINS`: دامنه دقیق فرانت‌اند

## اتصال فرانت‌اند

در `codex_meet.html` مقدار meta با نام `meet-api-base` را به آدرس سرویس Render تغییر بده؛ نمونه: `https://YOUR-MEET-API.onrender.com`. اگر خالی باشد، صفحه از origin خودش استفاده می‌کند.

## Render و WebRTC

فایل `render.yaml` سرویس API و دو Background Worker مجزا را از این پوشه می‌سازد. Workerها از ایمیج `agents.Dockerfile` استفاده می‌کنند و هرکدام با `AGENT_NAME` متفاوت اجرا می‌شوند. کلیدها و URLهای Gateway را فقط در Environment سرویس‌های Render وارد کن، نه در Git یا چت. Workerها Background Worker با پلن Starter هستند و ممکن است هزینه داشته باشند؛ پیش از تأیید Blueprint، هزینه‌های نمایش‌داده‌شده Render را بررسی کن.

Render برای API مناسب است، اما این API جایگزین سرور رسانه WebRTC نیست. برای رسانه از LiveKit Cloud یا میزبان مستقل سازگار با UDP/WebRTC استفاده کن. Workerهای Agora در مرحله بعد به‌صورت سرویس جداگانه به همین اتاق LiveKit وصل می‌شوند.
