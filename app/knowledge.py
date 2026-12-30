"""Approved knowledge base for the demo business.

Every answer the agent gives comes verbatim from one of these entries.
In a client pilot this file is replaced by content the business owner
approves in writing (their FAQ page, price list, policies). The agent
never invents prices, policies, or advice that is not written here.

Sample business: "Nava Persian Language School" — a fictional online
Persian school in Toronto, modelled on the kind of enquiry flow seen in
real diaspora education businesses. Any resemblance to a real school's
prices or policies is illustrative only.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class KnowledgeEntry:
    id: str
    topic: str
    language: str  # "en" or "fa"
    question: str  # canonical phrasing of the question
    keywords: tuple[str, ...]  # extra matching terms, both languages welcome
    answer: str  # approved answer, returned verbatim


KNOWLEDGE_BASE: tuple[KnowledgeEntry, ...] = (
    # ------------------------------------------------------------------ EN
    KnowledgeEntry(
        id="trial-en",
        topic="trial_class",
        language="en",
        question="Do you offer a free trial class?",
        keywords=("trial", "free", "assessment", "try", "demo lesson"),
        answer=(
            "Yes. Every new student starts with a free 30-minute trial and "
            "level assessment on Zoom. After the trial we recommend a class "
            "level and schedule — there is no obligation to enrol."
        ),
    ),
    KnowledgeEntry(
        id="formats-en",
        topic="class_formats",
        language="en",
        question="Are classes private or group?",
        keywords=("private", "group", "one on one", "1-on-1", "semi-private", "class size"),
        answer=(
            "We offer private 1-on-1 lessons and small group classes of "
            "3–5 students at the same level. Private lessons follow your "
            "schedule; group classes run on fixed weekly times."
        ),
    ),
    KnowledgeEntry(
        id="schedule-en",
        topic="schedule_timezones",
        language="en",
        question="What times are classes held? Which time zones do you teach in?",
        keywords=("schedule", "time", "timezone", "time zone", "evening", "weekend", "when"),
        answer=(
            "Classes run Monday to Saturday, Toronto time (Eastern), with "
            "morning and evening slots so students in North America, Europe, "
            "and Australia can join. Tell us your city and preferred times "
            "and we will match you with a teacher."
        ),
    ),
    KnowledgeEntry(
        id="enrol-en",
        topic="enrollment",
        language="en",
        question="How do I enrol / register?",
        keywords=("enrol", "enroll", "register", "sign up", "registration", "start", "join"),
        answer=(
            "Enrolment is three steps: 1) free trial and level assessment, "
            "2) a short call with our coordinator to confirm level, schedule, "
            "and tuition, 3) the registration form and first payment. "
            "Classes usually start within one week of the trial."
        ),
    ),
    KnowledgeEntry(
        id="price-en",
        topic="tuition",
        language="en",
        question="How much are lessons? What is the tuition / price?",
        keywords=("price", "cost", "tuition", "fee", "how much", "pay", "payment"),
        answer=(
            "From our approved price list: private lessons start from "
            "CAD 45 per 45-minute session, and small group classes from "
            "CAD 25 per session, billed monthly. Your exact tuition "
            "depends on level and weekly frequency and is confirmed by our "
            "coordinator after the free trial — the agent cannot quote "
            "discounts or custom prices."
        ),
    ),
    KnowledgeEntry(
        id="materials-en",
        topic="materials",
        language="en",
        question="What books or materials do students need?",
        keywords=("book", "materials", "textbook", "workbook", "resources", "homework"),
        answer=(
            "All materials are included: digital textbook, workbook, and "
            "audio files are shared after enrolment, and homework is set "
            "after every lesson. You do not need to buy anything separately."
        ),
    ),
    KnowledgeEntry(
        id="cancel-en",
        topic="cancellation",
        language="en",
        question="What is the cancellation / rescheduling policy?",
        keywords=("cancel", "reschedule", "change", "miss", "absent", "makeup", "make-up", "policy"),
        answer=(
            "Private lessons can be rescheduled free of charge with at "
            "least 12 hours' notice. Lessons cancelled with less notice, "
            "and missed group classes, cannot be made up, but the teacher "
            "sends the lesson notes and homework."
        ),
    ),
    KnowledgeEntry(
        id="platform-en",
        topic="online_platform",
        language="en",
        question="Are classes online? What do I need to join?",
        keywords=("online", "zoom", "internet", "computer", "tablet", "join class", "remote"),
        answer=(
            "All classes are live online on Zoom. You need a computer or "
            "tablet with a camera, a microphone, and a stable internet "
            "connection. We send the class link before every lesson."
        ),
    ),
    KnowledgeEntry(
        id="contact-en",
        topic="contact_hours",
        language="en",
        question="How can I contact you? What are your office hours?",
        keywords=("contact", "phone", "email", "office", "hours", "reach", "whatsapp"),
        answer=(
            "Our coordinator answers messages Monday to Friday, "
            "9am–6pm Toronto time. Leave your name and contact here and we "
            "will reply within one business day."
        ),
    ),
    # ------------------------------------------------------------------ FA
    KnowledgeEntry(
        id="trial-fa",
        topic="trial_class",
        language="fa",
        question="کلاس آزمایشی رایگان دارید؟",
        keywords=("آزمایشی", "رایگان", "تعیین سطح", "امتحانی", "جلسه آزمایشی"),
        answer=(
            "بله. هر دانش‌آموز جدید با یک جلسه‌ی آزمایشی و تعیین سطح "
            "رایگان ۳۰ دقیقه‌ای در زوم شروع می‌کند. بعد از جلسه، سطح و "
            "برنامه‌ی مناسب را پیشنهاد می‌دهیم و هیچ اجباری برای ثبت‌نام نیست."
        ),
    ),
    KnowledgeEntry(
        id="formats-fa",
        topic="class_formats",
        language="fa",
        question="کلاس‌ها خصوصی هستند یا گروهی؟",
        keywords=("خصوصی", "گروهی", "تک نفره", "نیمه خصوصی", "تعداد"),
        answer=(
            "هم کلاس خصوصی تک‌نفره داریم و هم کلاس گروهی کوچک با "
            "۳ تا ۵ دانش‌آموز هم‌سطح. کلاس خصوصی با برنامه‌ی شما تنظیم "
            "می‌شود؛ کلاس گروهی ساعت ثابت هفتگی دارد."
        ),
    ),
    KnowledgeEntry(
        id="schedule-fa",
        topic="schedule_timezones",
        language="fa",
        question="کلاس‌ها چه ساعت‌هایی برگزار می‌شوند؟ با چه منطقه زمانی؟",
        keywords=("ساعت", "زمان", "برنامه", "منطقه زمانی", "عصر", "آخر هفته", "کی"),
        answer=(
            "کلاس‌ها دوشنبه تا شنبه به وقت تورنتو (شرقی) برگزار می‌شوند و "
            "سانس صبح و عصر داریم تا دانش‌آموزان آمریکای شمالی، اروپا و "
            "استرالیا بتوانند شرکت کنند. شهر و ساعت‌های موردنظرتان را "
            "بگویید تا معلم مناسب را معرفی کنیم."
        ),
    ),
    KnowledgeEntry(
        id="enrol-fa",
        topic="enrollment",
        language="fa",
        question="چطور ثبت‌نام کنم؟",
        keywords=("ثبت نام", "ثبت‌نام", "شروع", "نام نویسی", "عضویت"),
        answer=(
            "ثبت‌نام سه مرحله دارد: ۱) جلسه‌ی آزمایشی و تعیین سطح رایگان، "
            "۲) تماس کوتاه با هماهنگ‌کننده برای تأیید سطح، برنامه و شهریه، "
            "۳) فرم ثبت‌نام و پرداخت اول. کلاس‌ها معمولاً ظرف یک هفته بعد "
            "از جلسه‌ی آزمایشی شروع می‌شوند."
        ),
    ),
    KnowledgeEntry(
        id="price-fa",
        topic="tuition",
        language="fa",
        question="شهریه چقدر است؟ قیمت کلاس‌ها؟",
        keywords=("شهریه", "قیمت", "هزینه", "چقدر", "پرداخت"),
        answer=(
            "طبق لیست قیمت تأییدشده‌ی ما: کلاس خصوصی از جلسه‌ای "
            "۴۵ دلار کانادا (۴۵ دقیقه) و کلاس گروهی کوچک از جلسه‌ای "
            "۲۵ دلار کانادا شروع می‌شود و پرداخت ماهانه است. شهریه‌ی دقیق "
            "به سطح و تعداد جلسه در هفته بستگی دارد و بعد از جلسه‌ی "
            "آزمایشی توسط هماهنگ‌کننده تأیید می‌شود؛ ایجنت نمی‌تواند "
            "تخفیف یا قیمت سفارشی اعلام کند."
        ),
    ),
    KnowledgeEntry(
        id="materials-fa",
        topic="materials",
        language="fa",
        question="چه کتاب یا منابعی لازم است؟",
        keywords=("کتاب", "منابع", "جزوه", "تمرین", "تکلیف"),
        answer=(
            "همه‌ی منابع شامل شهریه است: کتاب دیجیتال، دفتر تمرین و "
            "فایل‌های صوتی بعد از ثبت‌نام ارسال می‌شود و بعد از هر جلسه "
            "تکلیف داده می‌شود. لازم نیست چیزی جداگانه بخرید."
        ),
    ),
    KnowledgeEntry(
        id="cancel-fa",
        topic="cancellation",
        language="fa",
        question="قانون لغو یا جابه‌جایی کلاس چیست؟",
        keywords=("لغو", "جابه‌جایی", "جابجایی", "غیبت", "جبرانی", "قانون"),
        answer=(
            "کلاس خصوصی با اطلاع حداقل ۱۲ ساعت قبل، رایگان جابه‌جا "
            "می‌شود. کلاسی که دیرتر لغو شود و کلاس گروهی ازدست‌رفته "
            "جبرانی ندارد، اما معلم جزوه و تکلیف آن جلسه را ارسال می‌کند."
        ),
    ),
    KnowledgeEntry(
        id="platform-fa",
        topic="online_platform",
        language="fa",
        question="کلاس‌ها آنلاین است؟ برای شرکت چه لازم است؟",
        keywords=("آنلاین", "زوم", "اینترنت", "کامپیوتر", "تبلت", "حضوری"),
        answer=(
            "همه‌ی کلاس‌ها زنده و آنلاین در زوم برگزار می‌شود. به "
            "کامپیوتر یا تبلت با دوربین، میکروفون و اینترنت پایدار نیاز "
            "دارید. لینک کلاس قبل از هر جلسه ارسال می‌شود."
        ),
    ),
    KnowledgeEntry(
        id="contact-fa",
        topic="contact_hours",
        language="fa",
        question="چطور با شما تماس بگیرم؟ ساعات پاسخ‌گویی؟",
        keywords=("تماس", "تلفن", "ایمیل", "واتساپ", "پاسخ", "دفتر"),
        answer=(
            "هماهنگ‌کننده‌ی ما دوشنبه تا جمعه، ساعت ۹ صبح تا ۶ عصر به "
            "وقت تورنتو پاسخ می‌دهد. نام و راه تماس‌تان را اینجا بگذارید "
            "تا ظرف یک روز کاری پاسخ دهیم."
        ),
    ),
)
