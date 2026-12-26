# Campus Events

## راهنمای ارزیابی پروژه

[اجرای آنلاین](https://campus-events-kx6b.onrender.com/) · [رویدادهای دارای پرسش‌نامه](https://campus-events-kx6b.onrender.com/?scope=survey) · [آزمون‌ها در GitHub Actions](https://github.com/mimji12/campus-events/actions) · [دستورهای عامل](PROMPTS.md) · [معماری](AGENTS.md)

برای بررسی آنلاین، [حساب دانشجویی بسازید](https://campus-events-kx6b.onrender.com/signup/). در «کارگاه عکاسی با موبایل» به پرسش الزامی پاسخ دهید و پس از ثبت‌نام، وضعیت را در «رویدادهای من» ببینید. بارگذاری نخست سرویس رایگان ممکن است طول بکشد.

برای بررسی هر سه نقش، نسخه محلی را با پایگاه داده خالی و طبق بخش Run locally اجرا کنید. رمزهای جدول Demo accounts فقط برای همین محیط هستند. در نسخه آنلاین رمز مدیر و برگزارکننده جداگانه تولید می‌شود و در مخزن قرار ندارد.

۱. با `student_queue` در «رویدادهای من» جایگاه اول صف کارگاه عملی پایتون را بررسی کنید. خارج شوید و با `student_demo` ثبت‌نام قطعی همین کارگاه را لغو کنید. با ورود دوباره نفر اول، وضعیت باید قطعی شده باشد.

۲. با `organizer_demo` فهرست شرکت‌کنندگان همان کارگاه و پاسخ‌های کارگاه عکاسی را باز کنید. یک رویداد جدید بسازید و از بخش «پرسش‌نامه و پاسخ‌ها» سؤال اضافه کنید.

۳. با `admin_demo` از پنل کاربران، نقش یک حساب دانشجویی تازه را به برگزارکننده تغییر دهید. پس از ورود با همان حساب، امکان ایجاد رویداد فراهم می‌شود.

در ویندوز برای اجرای محلی از `run-local.cmd` هم می‌توانید استفاده کنید. این فایل در پوشه پروژه محیط مجازی می‌سازد و بعد از نصب وابستگی‌ها، برنامه را روی آدرس محلی اجرا می‌کند. اجرای اول به اینترنت و پایتون ۳٫۱۲ یا ۳٫۱۳ نیاز دارد.

A university event registration system built with Django 5.2. Students browse and register, organizers manage their own events, and administrators manage users and roles.

[ویدئوی نسخه اولیه](campus-demo.mp4) مربوط به پیش از فارسی‌سازی، افزودن پرسش‌نامه و بازطراحی پنل‌هاست.

## راهنمای نقش‌ها و ایجاد رویداد

هر حساب دقیقاً یک نقش دارد. نام کاربری و رمز حساب‌های نمونه در بخش Demo accounts آمده‌اند.

| نقش | مسیر | دسترسی |
|---|---|---|
| دانشجو | `/` و `/my-events/` | جست‌وجو، فیلتر، پاسخ به سؤال‌ها، ثبت‌نام، لغو ثبت‌نام و مشاهده جایگاه در صف |
| برگزارکننده | `/events/new/` و `/my-events/` | ساخت رویداد، ویرایش و لغو رویدادهای خود، مدیریت سؤال‌ها و مشاهده پاسخ‌ها و فهرست شرکت‌کنندگان خود |
| مدیر | `/admin/` و `/admin/events/` | مدیریت نقش و فعال بودن حساب‌های غیرمدیر، مشاهده آمار و ویرایش اطلاعات و تصویر رویدادهای لغونشده |

۱. در مسیر `/signup/` با نام کاربری، ایمیل و گذرواژه ثبت‌نام کنید. نقش اولیه دانشجو است.

۲. مدیر در «پنل مدیریت ← کاربران» نام کاربری یا ایمیل را جست‌وجو می‌کند، نقش «برگزارکننده» را انتخاب می‌کند و با فعال نگه داشتن حساب، «ذخیره» را می‌زند. این تغییر جایگزین نقش دانشجو می‌شود.

۳. با حساب برگزارکننده وارد شوید و «ایجاد رویداد» را انتخاب کنید. عنوان، توضیحات، دسته‌بندی، زمان شروع و پایان، محل و ظرفیت الزامی‌اند. ظرفیت باید عدد صحیح مثبت و پایان بعد از شروع باشد. تاریخ میلادی و ساعت جهانی (UTC) است.

۴. تصویر اختیاری است. با ذخیره، رویداد دارای زمان شروع آینده بدون مرحله تأیید مدیر در فهرست عمومی نمایش داده می‌شود. برای افزودن سؤال‌های اختیاری یا الزامی پس از ذخیره، «رویدادهای من ← پرسش‌نامه و پاسخ‌ها» را باز کنید.

۵. برای مشاهده ثبت‌نام‌های قطعی و صف انتظار، روی «شرکت‌کنندگان» بزنید. ایجاد رویداد با نقش برگزارکننده انجام می‌شود. مدیر هنگام ویرایش رویداد مالک آن نمی‌شود و به پاسخ‌های خصوصی، فهرست افراد یا لغو رویداد دسترسی ندارد.

## Run locally

Requires Python 3.12 or newer.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/. Times are shown and entered in UTC. SQLite is the local default; set `DATABASE_URL` to a PostgreSQL URL to use PostgreSQL.

## Demo accounts

Locally with DEBUG=true, all four accounts use the disposable password `CampusDemo!2026`:

| Username | Role |
|---|---|
| student_demo | Student, confirmed in the sample lab |
| student_queue | Student, first on its waiting list |
| organizer_demo | Organizer |
| admin_demo | Admin, at /admin/ |

Use the organizer to create events or inspect participants. Sign in as student_demo and cancel the lab registration, then sign in as student_queue to see automatic promotion. The admin panel can grant the organizer role. Seed only a disposable demo database: the command creates publicly documented admin credentials.

## پنل مدیریت و تصاویر

مدیر از مسیر `/admin/` کاربران را مدیریت می‌کند و در `/admin/events/` همه رویدادها و آمارشان را می‌بیند و با همان حساب مشخصات و تصویر رویدادهای لغونشده را ویرایش می‌کند. برگزارکننده در `/my-events/` رویداد خودش را ویرایش می‌کند. در فرم ویرایش می‌توانید توضیحات چندخطی بنویسید و تصویر JPG، PNG یا WebP تا ۵ مگابایت و ۲۰ مگاپیکسل بارگذاری کنید. برنامه تصویر را به WebP تبدیل می‌کند و در پایگاه داده نگه می‌دارد. پس از به‌روزرسانی کد، وابستگی‌ها را نصب و دستور migrate را اجرا کنید.

## پرسش‌نامه رویداد

با حساب `organizer_demo` وارد «رویدادهای من» شوید و «پرسش‌نامه و پاسخ‌ها» را روی کارت کارگاه عکاسی با موبایل باز کنید. دو سؤال و پاسخ نمونه دانشجوی `student_queue` در این صفحه قرار دارد. سؤال متنی می‌تواند الزامی یا اختیاری باشد. بایگانی سؤال، پاسخ‌های قبلی را حفظ می‌کند.

با `student_demo` در صفحه همان رویداد به سؤال‌ها پاسخ دهید و ثبت‌نام کنید. ثبت‌نام‌کنندگان قطعی و افراد صف انتظار تا پیش از شروع رویداد فعال می‌توانند پاسخ‌های خود را تغییر دهند. لغو ثبت‌نام دانشجو پاسخ‌های او را حذف می‌کند. لغو رویداد سوابق را نگه می‌دارد.

## Tests

قواعد در [لایه سرویس](events/services.py) و آزمون‌های زیر در [فایل تست‌ها](events/tests.py) قرار دارند.

| قاعده | رفتار قابل بررسی | آزمون خودکار |
|---|---|---|
| R1 | عبور نکردن تعداد ثبت‌نام قطعی از ظرفیت، حتی در درخواست‌های هم‌زمان | `test_r1_capacity` و `test_simultaneous_registration_respects_capacity` |
| R2 | ورود به انتهای صف پس از تکمیل ظرفیت | `test_r2_fifo_and_r3_promotion` |
| R3 | ارتقای نفر اول صف پس از لغو ثبت‌نام قطعی | `test_r2_fifo_and_r3_promotion` |
| R4 | جلوگیری از ثبت‌نام تکراری در هر دو وضعیت | `test_r4_duplicate_confirmed_and_waitlisted` |
| R5 | بسته شدن ثبت‌نام و لغو ثبت‌نام از زمان شروع | `test_r5_started` |
| R6 | جلوگیری از کاهش ظرفیت به کمتر از تعداد ثبت‌نام قطعی | `test_r6_capacity_reduction` |
| R7 | حذف رویداد لغوشده از فهرست عمومی و حفظ آن در رویدادهای من | `test_r7_cancelled_visibility` |

```bash
python manage.py test
```

GitHub Actions runs the suite against PostgreSQL on every push and pull request. Tests cover R1–R7, authorization, login/logout, ownership, FIFO promotion and concurrent registrations. To check migrations: `python manage.py makemigrations --check --dry-run`.

## Design

Django MVT handles requests and templates. Models define persistence and constraints; `events/services.py` owns mutations and business rules. Views enforce HTTP boundaries and call services. The event row is locked inside a transaction before registrations or capacity are changed. PostgreSQL uses row locks; SQLite uses immediate write transactions for local development. A unique constraint prevents duplicate registrations. Registration IDs define queue order. Cancelling an event retains registrations for My Events.

## Deploy

The included `render.yaml` describes a Render web service and PostgreSQL database. Create a Blueprint from the repository. The Render hostname is automatically added to allowed hosts and trusted CSRF origins. The blueprint generates a random `SECRET_KEY` and supplies `DATABASE_URL`. `DB_SSLMODE` defaults to `require`; the blueprint uses `prefer` for Render's internal network. Build runs collectstatic; startup runs migrations and Gunicorn. With DEBUG=false, the initial seed only runs on an empty user table. Render generates separate private passwords for admin_demo (INITIAL_ADMIN_PASSWORD) and organizer_demo (INITIAL_ORGANIZER_PASSWORD) in the service Environment panel. Student samples cannot log in online. Set SEED_DEMO=false before first launch for a blank installation. Check hosting plans and database expiration before provisioning. Never commit secrets or .env files.

## AI use

OpenAI Codex assisted with architecture, implementation, templates, tests, and deployment configuration. The service layer and permissions were reviewed alongside automated tests. See [PROMPTS.md](PROMPTS.md) for the work log and [AGENTS.md](AGENTS.md) for architecture rules.
