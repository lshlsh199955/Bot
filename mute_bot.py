import os
import random
import time
from datetime import datetime, timedelta, timezone

from telegram import ChatPermissions, Update
from telegram.error import TelegramError
from telegram.ext import Application, ContextTypes, MessageHandler, filters

TOKEN = os.environ["BOT_TOKEN"]


async def is_allowed(update: Update) -> bool:
    """يسمح فقط لمالك القروب أو مشرف عنده صلاحية حظر الأعضاء."""
    msg = update.effective_message
    chat = update.effective_chat
    # المشرف المتخفي يرسل باسم القروب نفسه
    if msg.sender_chat and msg.sender_chat.id == chat.id:
        return True
    member = await chat.get_member(update.effective_user.id)
    if member.status == "creator":
        return True
    return member.status == "administrator" and member.can_restrict_members


async def get_target(update: Update):
    if not await is_allowed(update):
        return None
    msg = update.effective_message
    reply = msg.reply_to_message
    if not reply or not reply.from_user or reply.sender_chat:
        await msg.reply_text("رد على رسالة العضو ثم اكتب الأمر.")
        return None
    return reply.from_user


async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = await get_target(update)
    if not user:
        return
    try:
        await update.effective_chat.restrict_member(
            user.id,
            permissions=ChatPermissions.no_permissions(),
            until_date=datetime.now(timezone.utc) + timedelta(hours=1),
        )
        await update.effective_message.reply_text(f"🔇 تم كتم {user.full_name} لمدة ساعة.")
    except TelegramError as e:
        await update.effective_message.reply_text(f"ما قدرت أكتمه: {e.message}")


async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = await get_target(update)
    if not user:
        return
    try:
        await update.effective_chat.restrict_member(
            user.id, permissions=ChatPermissions.all_permissions()
        )
        await update.effective_message.reply_text(f"🔊 تم فك الكتم عن {user.full_name}.")
    except TelegramError as e:
        await update.effective_message.reply_text(f"ما قدرت أفك الكتم: {e.message}")


WORDS = """
أسد نمر فهد ذئب ثعلب دب فيل زرافة قرد غزال
جمل ناقة حصان حمار بغل بقرة ثور خروف نعجة ماعز
أرنب فأر جرذ قط كلب ضبع تمساح سلحفاة ثعبان أفعى
عقرب عنكبوت نملة نحلة دبور ذبابة بعوضة فراشة جرادة صرصور
خنفساء دودة حلزون ضفدع سمكة قرش حوت دلفين أخطبوط حبار
روبيان سرطان محار نسر صقر عقاب بومة غراب حمامة يمامة
عصفور ببغاء طاووس نعامة بطريق دجاجة ديك بطة إوزة بجعة
هدهد بلبل كناري لقلق خفاش قنفذ سنجاب كنغر كوالا باندا
غوريلا شمبانزي وحيد خنزير وشق غرير قندس فقمة أيل جاموس
تفاح موز برتقال ليمون يوسفي عنب رمان تين زيتون تمر
رطب بلح مشمش خوخ دراق كمثرى سفرجل توت فراولة كرز
برقوق بطيخ شمام أناناس مانجو جوافة كيوي بابايا أفوكادو جزر
خيار طماطم بصل ثوم بطاطس باذنجان كوسا قرع يقطين فلفل
خس ملفوف قرنبيط سبانخ جرجير بقدونس كزبرة نعناع ريحان شبت
كرفس فجل لفت شمندر بامية فاصوليا بازلاء عدس حمص فول
ذرة قمح شعير أرز شوفان سمسم لوز جوز فستق بندق
كاجو صنوبر زبيب خبز كعك بسكويت حلوى شوكولاتة عسل سكر
ملح زيت زبدة سمن جبن لبن حليب قشطة بيض لحم
دجاج كبسة مندي جريش قرصان مرقوق هريس سليق مطبق سمبوسة
شوربة سلطة معكرونة شطيرة فطيرة بيتزا برجر كباب شاورما فلافل
متبل تبولة فتوش محشي كنافة بقلاوة قطايف لقيمات معمول حنيني
مهلبية بوظة عصير قهوة شاي ماء زعفران هيل قرفة زنجبيل
كمون كركم قرنفل خردل مربى طحينة بيت منزل غرفة صالة
مطبخ حمام سطح حديقة فناء باب نافذة جدار سقف أرضية
درج مصعد مفتاح قفل سرير وسادة لحاف بطانية فراش خزانة
دولاب طاولة كرسي أريكة سجادة ستارة مرآة ساعة مصباح ثريا
شمعة مروحة مكيف مدفأة ثلاجة فرن غسالة مكنسة مكواة خلاط
غلاية إبريق فنجان كوب كأس صحن طبق ملعقة شوكة سكين
قدر مقلاة صينية دلة مبخرة منشفة صابون فرشاة معجون مشط
مقص إبرة خيط مسمار مطرقة منشار مفك كماشة سلم حبل
دلو مجرفة فأس ثوب قميص بنطال سروال فستان عباءة بشت
شماغ غترة عقال طاقية قبعة معطف سترة حزام جورب حذاء
نعال صندل قفاز وشاح خاتم سوار قلادة عقد قرط نظارة
حقيبة محفظة مظلة مدرسة جامعة معهد فصل سبورة طباشير قلم
رصاص دفتر كتاب ورقة ممحاة مبراة مسطرة فرجار حبر صمغ
ملف مكتبة معلم طالب مدير اختبار واجب درس شهادة نجاح
تفوق قراءة كتابة حساب هندسة علوم تاريخ جغرافيا لغة أدب
شعر قصة رواية مقال قاموس معجم طبيب ممرض صيدلي مهندس
طيار بحار سائق نجار حداد خباز طباخ خياط حلاق مزارع
صياد تاجر بائع محاسب محامي قاضي شرطي جندي ضابط رسام
نحات مصور صحفي كاتب شاعر خطيب مترجم مبرمج مصمم سباك
كهربائي دهان بناء راعي غواص مدرب لاعب حكم حارس سيارة
شاحنة حافلة قطار طائرة مروحية سفينة قارب غواصة دراجة صاروخ
مركبة عربة مقطورة جرافة رافعة إسعاف إطفاء محرك عجلة إطار
مقود فرامل وقود بنزين طريق شارع جسر نفق رصيف إشارة
محطة مطار ميناء موقف مدينة قرية بلدة عاصمة دولة حي
سوق متجر مطعم مقهى فندق مستشفى عيادة صيدلية مسجد مئذنة
قصر قلعة حصن برج متحف مسرح ملعب مسبح نادي مصنع
مزرعة مخبز مصرف بريد محكمة سفارة وزارة شركة مكتب مستودع
سماء أرض شمس قمر نجم كوكب مجرة فضاء سحاب غيمة
مطر رعد برق ثلج برد ضباب ندى رياح عاصفة إعصار
زلزال بركان فيضان جفاف ربيع صيف خريف شتاء صباح ظهر
عصر مغرب عشاء فجر ليل نهار غروب شروق بحر محيط
نهر بحيرة شلال ينبوع بئر واد جبل تل هضبة سهل
صحراء رمل صخر حجر حصى تراب طين غابة شجرة نخلة
سدرة أثل أرطى غضا طلح سمر زهرة وردة ياسمين نرجس
خزامى أقحوان صبار عشب غصن ورق جذر جذع بذرة ثمرة
ساحل شاطئ جزيرة خليج مضيق كهف واحة روضة ذهب فضة
نحاس حديد ألمنيوم زئبق كبريت فحم نفط غاز ألماس ياقوت
زمرد لؤلؤ مرجان عقيق كهرمان رخام زجاج خشب جلد قطن
صوف حرير كتان بلاستيك مطاط إسمنت رأس وجه جبين حاجب
رمش عين أنف أذن فم شفة سن ضرس لسان خد
ذقن رقبة كتف ذراع مرفق معصم كف إصبع إبهام ظفر
صدر بطن خصر ساق ركبة فخذ قدم كعب قلب رئة
كبد كلية معدة دماغ عظم عضلة وريد أبيض أسود أحمر
أخضر أزرق أصفر برتقالي بنفسجي وردي بني رمادي ذهبي فضي
سماوي كحلي شجاعة كرم صدق أمانة وفاء صبر حلم حكمة
عدل رحمة تواضع إخلاص مروءة نخوة شهامة إحسان تعاون محبة
سلام أمل فرح سرور سعادة طموح إرادة عزيمة إبداع ذكاء
فطنة نشاط همة حاسوب هاتف جوال شاشة لوحة فأرة طابعة
كاميرا سماعة ميكروفون شاحن بطارية سلك برنامج تطبيق موقع شبكة
رابط رسالة صورة مقطع تلفاز مذياع آلة روبوت مجهر منظار
بوصلة ميزان مقياس كرة سلة تنس سباحة جري قفز رماية
فروسية ملاكمة مصارعة شطرنج هدف شباك مرمى صافرة ميدالية بطولة
فريق جمهور قسطنطينية استقلال استكشاف استثمار استقبال استخراج ديمقراطية تكنولوجيا
إلكترونيات مغناطيس ديناصور إمبراطورية مستعمرة مستشار متفجرات مسؤولية طمأنينة اطمئنان
اشمئزاز قشعريرة زلزلة وسوسة دغدغة غرغرة همهمة طقطقة خشخشة زقزقة
رفرفة لؤلؤة سنبلة قنديل فانوس خيمة هودج سرج لجام مهباش
نجر محماس رحى تنور موقد حطب جمر رماد دخان لهب
شرارة يكتب يقرأ يلعب يجري يمشي يقفز يسبح يطير يزحف
يضحك يبكي ينام يصحو يأكل يشرب يطبخ يغسل يكنس يرسم
يلون يغني يسمع يرى يلمس يشم يتذوق يفكر يتذكر ينسى
يتعلم يدرس يفهم يشرح يسأل يجيب يبني يهدم يزرع يحصد
يسقي يصيد يبيع يشتري يدفع يقبض يفتح يغلق يدخل يخرج
يصعد ينزل يجلس يقف يسافر يعود يصل يغادر يبدأ ينتهي
يربح يخسر يسابق ينتصر يساعد يشكر يعتذر يسامح يزور يستقبل
يودع كبير صغير طويل قصير عريض ضيق ثقيل خفيف سريع
بطيء قوي ضعيف جديد قديم جميل نظيف مرتب حار بارد
دافئ جاف ناعم خشن حلو مالح حامض لذيذ طازج ناضج
عميق واسع بعيد قريب عالي منخفض مضيء مظلم هادئ مزعج
صعب غني شجاع كريم صبور ذكي نشيط كسول مبتسم سعيد
متحمس مجتهد ماهر خبير مشهور نادر ثمين رخيص مجاني مغامرة
رحلة سفر جواز تذكرة خريطة مخيم كشتة نزهة إجازة عطلة
عيد حفلة وليمة هدية مفاجأة مسابقة جائزة فوز تحدي سباق
لغز فزورة نكتة حكاية أسطورة خيال حقيقة سؤال جواب فكرة
خطة مشروع هواية موهبة مهارة خبرة تجربة ذكرى دقيقة ثانية
يوم أسبوع شهر سنة قرن موعد تقويم أمس غدا السبت
الأحد الاثنين الثلاثاء الأربعاء الخميس الجمعة محرم صفر رجب شعبان
رمضان شوال واحد اثنان ثلاثة أربعة خمسة ستة سبعة ثمانية
تسعة عشرة عشرون ثلاثون أربعون خمسون ستون سبعون ثمانون تسعون
""".split()


async def start_race(update: Update, context: ContextTypes.DEFAULT_TYPE):
    race = context.chat_data.get("race")
    if race and time.monotonic() - race["start"] < 60:
        await update.effective_message.reply_text("فيه جولة شغالة الحين!")
        return
    word = random.choice(WORDS)
    # protect_content يمنع نسخ الكلمة
    await update.effective_chat.send_message(
        f"⚡ أسرع واحد يكتب:\n\n{word}", protect_content=True
    )
    context.chat_data["race"] = {"word": word, "start": time.monotonic()}


async def check_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    race = context.chat_data.get("race")
    msg = update.effective_message
    if not race or msg.text.strip() != race["word"]:
        return
    seconds = time.monotonic() - race["start"]
    del context.chat_data["race"]
    name = msg.sender_chat.title if msg.sender_chat else update.effective_user.full_name
    await msg.reply_text(f"🏆 الفائز: {name}\n⏱ كتبها في {seconds:.2f} ثانية")


def main():
    app = Application.builder().token(TOKEN).build()
    group = filters.ChatType.SUPERGROUP & filters.UpdateType.MESSAGE
    app.add_handler(MessageHandler(group & filters.Regex(r"^\s*~\s*$"), mute))
    app.add_handler(MessageHandler(group & filters.Regex(r"^\s*~~\s*$"), unmute))
    app.add_handler(MessageHandler(group & filters.Regex(r"^\s*[اأ]سرع\s*$"), start_race))
    app.add_handler(MessageHandler(group & filters.TEXT, check_answer))
    app.run_polling()


if __name__ == "__main__":
    main()
