# ============================================
# ربات تلگرام سلف - نسخه بهینه شده برای Railway
# ============================================

import re
import asyncio
import aiohttp
import os
import shutil
import sys
import logging
import traceback
import time
import json
import random
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
from urllib.parse import quote

# کتابخانه‌های تلگرام
from telethon import TelegramClient, events, utils
from telethon.tl.functions.account import UpdateProfileRequest
from telethon.tl.types import (
    MessageEntityBold, MessageEntityItalic, MessageEntityUnderline, 
    MessageEntityCode, MessageEntitySpoiler
)
from telethon.sessions import StringSession

# کتابخانه‌های دیگر
import jdatetime
from PIL import Image, ImageDraw, ImageFont, ImageSequence
import io
import textwrap
from bs4 import BeautifulSoup

# ============================================
# تنظیم لاگ‌گیری برای Railway
# ============================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ============================================
# اطلاعات API (از متغیرهای محیطی)
# ============================================

# این مقادیر رو از متغیرهای محیطی می‌گیریم
API_ID = os.environ.get('API_ID', '20182995')
API_HASH = os.environ.get('API_HASH', '228e9fd91b46a98388b4e173880ccd68')
BOT_TOKEN = os.environ.get('BOT_TOKEN', '')  # برای ربات
SESSION_STRING = os.environ.get('SESSION_STRING', '')  # برای اکانت شخصی

# تبدیل به عدد
try:
    api_id = int(API_ID)
except:
    api_id = 20182995
    logger.warning("API_ID معتبر نیست، از مقدار پیش‌فرض استفاده شد")

api_hash = API_HASH

# آی‌دی تلگرام شما (اجازه دسترسی)
allowed_user_id = 928758237

# ============================================
# ساخت کلاینت تلگرام
# ============================================

client = None  # بعداً مقداردهی می‌شود

# ============================================
# متغیرهای عمومی
# ============================================

enemies = {}
friends = {}
silent_pv_users = set()
time_enabled = False
silent_pv_enabled = False
current_font_style = "classic"
message_log_enabled = False
delete_log_enabled = False
edit_log_enabled = False
auto_text_style = None
message_delete_log = {}
message_edit_log = {}

# اطلاعات کارت بانکی
card_info = {
    "number": "",
    "name": "",
    "gateway": ""
}

# ============================================
# فونت‌های اعداد
# ============================================

fonts = {
    "classic": {
        "map": str.maketrans('0123456789:', '0123456789:'),
        "sample": "12:34"
    },
    "modern": {
        "map": str.maketrans('0123456789:', '𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵:'),
        "sample": "𝟭𝟮:𝟯𝟰"
    },
    "mono": {
        "map": str.maketrans('0123456789:', '𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿:'),
        "sample": "𝟷𝟸:𝟹𝟺"
    },
    "bold": {
        "map": str.maketrans('0123456789:', '𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵:'),
        "sample": "𝟭𝟮:𝟯𝟰"
    },
    "fancy": {
        "map": str.maketrans('0123456789:', '𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡:'),
        "sample": "𝟙𝟚:𝟛𝟜"
    },
    "double": {
        "map": str.maketrans('0123456789:', '𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡:'),
        "sample": "𝟙𝟚:𝟛𝟜"
    },
    "code": {
        "map": str.maketrans('0123456789:', '𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿:'),
        "sample": "𝟷𝟸:𝟹𝟺"
    },
    "roman": {
        "map": str.maketrans('0123456789:', 'ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ:'),
        "sample": "ⅠⅡ:ⅢⅣ"
    },
    "circle": {
        "map": str.maketrans('0123456789:', '⓪①②③④⑤⑥⑦⑧⑨:'),
        "sample": "①②:③④"
    },
    "square": {
        "map": str.maketrans('0123456789:', '🄋➀➁➂➃➄➅➆➇➈:'),
        "sample": "➀➁:➂➃"
    },
    "math": {
        "map": str.maketrans('0123456789:', '𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗:'),
        "sample": "𝟏𝟐:𝟑𝟒"
    },
    "subscript": {
        "map": str.maketrans('0123456789:', '₀₁₂₃₄₅₆₇₈₉:'),
        "sample": "₁₂:₃₄"
    },
    "superscript": {
        "map": str.maketrans('0123456789:', '⁰¹²³⁴⁵⁶⁷⁸⁹:'),
        "sample": "¹²:³⁴"
    },
    "fullwidth": {
        "map": str.maketrans('0123456789:', '０１２３４５６７８９：'),
        "sample": "１２：３４"
    }
}

# ============================================
# لیست پاسخ‌ها
# ============================================

friend_responses = [
    "کیرتم مشتی",
    "داشمی",
    "بمولا که عشقمی",
    "رفاقت ابدی داپش",
    "هعی مشتی کیر تو روزگار",
    "رفاقت پابرجا",
    "ننتم گفته بهت سلام برسونم",
    "کیرم وایساده واست"
]

enemy_responses = [
    "یا الله کیرم به قلب مادرت",
    "مادرتو میدم سگ بگاد",
    "کیرمو حلقه میکنم دور گردن مادرت",
    "کسخارتو بتن ریزی کردم",
    "ننتو تو پورن هاب دیدم",
    "کسننت پدرتم",
    "میرم تو کسمادرت با بیل پارش میکنم",
    "کیر به ناموس گشادت",
    "مادرجنده کیری ناموس",
    "کسمادرت"
]

# ============================================
# توابع کمکی
# ============================================

day_names_fa = {
    "Sunday": "یکشنبه", "Monday": "دوشنبه", "Tuesday": "سه‌شنبه",
    "Wednesday": "چهارشنبه", "Thursday": "پنج‌شنبه", "Friday": "جمعه", "Saturday": "شنبه"
}

jalali_months_fa = {
    1: 'فروردین', 2: 'اردیبهشت', 3: 'خرداد', 4: 'تیر', 5: 'مرداد', 6: 'شهریور',
    7: 'مهر', 8: 'آبان', 9: 'آذر', 10: 'دی', 11: 'بهمن', 12: 'اسفند'
}

def get_jalali_month_days(year, month):
    is_leap_year = jdatetime.datetime(year, 1, 1).isleap()
    if month in [1, 2, 3, 4, 5, 6]:
        return 31
    elif month in [7, 8, 9, 10, 11]:
        return 30
    else:
        return 30 if is_leap_year else 29

def get_remaining_days_in_year(year, current_month, current_day):
    remaining_days = 0
    remaining_days_in_current_month = get_jalali_month_days(year, current_month) - current_day
    for month in range(current_month + 1, 13):
        remaining_days += get_jalali_month_days(year, month)
    return remaining_days_in_current_month + remaining_days

def get_date_time_info():
    now = jdatetime.datetime.now()
    current_day = now.day
    total_days_in_month = get_jalali_month_days(now.year, now.month)
    remaining_days_in_month = total_days_in_month - current_day
    remaining_days_in_year = get_remaining_days_in_year(now.year, now.month, current_day)
    day_name_en = now.togregorian().strftime("%A")
    day_name_fa = day_names_fa.get(day_name_en, '')
    jalali_month_name_fa = jalali_months_fa.get(now.month, '')
    
    return {
        'time_now': now.strftime("%H:%M:%S"),
        'jalali_date': now.strftime("%Y/%m/%d"),
        'gregorian_date': now.togregorian().strftime("%Y/%m/%d"),
        'day_name_fa': day_name_fa,
        'day_name_en': day_name_en,
        'jalali_month_name_fa': jalali_month_name_fa,
        'month_name_en': now.togregorian().strftime("%B"),
        'utc_date': now.togregorian().strftime("%Y-%m-%d %H:%M:%S"),
        'remaining_days_in_month': remaining_days_in_month,
        'remaining_days_in_year': remaining_days_in_year
    }

def apply_font(text, font_style):
    if font_style in fonts:
        return text.translate(fonts[font_style]["map"])
    return text

def is_command(text):
    """بررسی اینکه متن یک دستور است یا نه"""
    commands = [
        "تایم روشن", "تایم خاموش",
        "سکوت پیوی روشن", "سکوت پیوی خاموش", "سکوت آیدی", "حذف سکوت آیدی",
        "لاگ پیام روشن", "لاگ پیام خاموش",
        "تاریخ و ساعت", "آیدی من", "آیدی ریپلای", "آیدی ",
        "سرچ دیجی ",
        "لیست دستورات",
        "کارت", "تنظیم کارت", "حذف کارت",
        "اسم عوض بشه به",
        "تنظیم بدخا", "حذف بدخا", "تنظیم مشتی", "حذف مشتی"
    ]
    
    # بررسی دستورات فونت
    font_commands = ["فونت کلاسیک", "فونت مدرن", "فونت مونو", "فونت بولد", "فونت فانسی",
                     "فونت دوبل", "فونت کد", "فونت رومن", "فونت دایره", "فونت مربع",
                     "فونت ریاضی", "فونت زیرنویس", "فونت بالانویس", "فونت پهن", "فونت ارزی"]
    
    style_commands = ["تنظیم استایل بولد", "تنظیم استایل ایتالیک", "تنظیم استایل آندرلاین",
                      "تنظیم استایل مونو", "تنظیم استایل اسپویلر", "تنظیم استایل عادی"]
    
    if text.startswith("ارسال "):
        return True
    
    for cmd in font_commands:
        if text == cmd:
            return True
    
    for cmd in style_commands:
        if text == cmd:
            return True
    
    for cmd in commands:
        if text == cmd or text.startswith(cmd + " "):
            return True
    
    return False

# ============================================
# توابع اصلی
# ============================================

async def send_with_style(event, text, style="normal"):
    try:
        entities = []
        if style == "bold":
            entities = [MessageEntityBold(0, len(text))]
        elif style == "italic":
            entities = [MessageEntityItalic(0, len(text))]
        elif style == "underline":
            entities = [MessageEntityUnderline(0, len(text))]
        elif style == "mono":
            entities = [MessageEntityCode(0, len(text))]
        elif style == "spoiler":
            entities = [MessageEntitySpoiler(0, len(text))]
        
        await event.reply(text, formatting_entities=entities)
    except Exception as e:
        logger.error(f"خطا در send_with_style: {e}")

async def send_random_reply(event, responses_list):
    try:
        if responses_list:
            random_response = random.choice(responses_list)
            await send_with_style(event, random_response, "normal")
    except Exception as e:
        logger.error(f"خطا در send_random_reply: {e}")

async def save_media_with_dot(event):
    try:
        if event.is_reply and event.sender_id == allowed_user_id:
            text = event.raw_text.strip()
            
            if text.endswith('.'):
                replied_message = await event.get_reply_message()
                
                if replied_message and replied_message.media:
                    sender = await replied_message.get_sender()
                    sender_id = replied_message.sender_id
                    sender_name = "ناشناس"
                    sender_username = ""
                    
                    if sender:
                        sender_name = getattr(sender, 'first_name', '') or getattr(sender, 'title', 'ناشناس')
                        sender_username = getattr(sender, 'username', '')
                    
                    # دانلود مدیا
                    media = await client.download_media(replied_message.media, file=tempfile.gettempdir())
                    
                    if media and os.path.exists(media):
                        await client.send_file('me', media)
                        os.remove(media)
                        
                        caption = f"✅ مدیا با موفقیت ذخیره شد\n👤 فرستنده: {sender_name} (آیدی: {sender_id})"
                        if sender_username:
                            caption += f"\n📱 یوزرنیم: @{sender_username}"
                        
                        await client.send_message('me', caption)
                        logger.info(f"مدیا با نقطه ذخیره شد از {sender_name}")
    except Exception as e:
        logger.error(f"خطا در save_media_with_dot: {e}")

async def handle_name_change(event):
    try:
        match = re.match(r"اسم عوض بشه به (.+)", event.raw_text)
        if match:
            new_name = match.group(1)
            await client(UpdateProfileRequest(first_name=new_name))
            await event.message.edit("✅ اسم مورد نظر با موفقیت عوض شد")
    except Exception as e:
        logger.error(f"خطا در handle_name_change: {e}")

async def digikala_search(query):
    try:
        async with aiohttp.ClientSession() as session:
            search_url = f"https://api.digikala.com/v1/search/?q={quote(query)}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json'
            }
            
            async with session.get(search_url, headers=headers, timeout=15) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    if data.get('status') == 200 and data.get('data', {}).get('products'):
                        products = data['data']['products'][:5]
                        
                        result_text = f"🛒 **نتایج جستجو برای: {query}**\n\n"
                        
                        for i, product in enumerate(products, 1):
                            product_id = product['id']
                            title = product['title_fa'] or product['title_en']
                            
                            price_data = product.get('price', {})
                            selling_price = price_data.get('selling_price', 0)
                            rrp_price = price_data.get('rrp_price', 0)
                            is_available = price_data.get('is_available', False)
                            
                            selling_price_toman = selling_price // 10
                            rrp_price_toman = rrp_price // 10
                            
                            if selling_price_toman == 0 and rrp_price_toman > 0:
                                selling_price_toman = rrp_price_toman
                            
                            if selling_price_toman > 0:
                                price_text = f"{selling_price_toman:,} تومان"
                                if rrp_price_toman > selling_price_toman:
                                    discount = int((1 - selling_price/rrp_price) * 100)
                                    price_text += f"\n      💰 قیمت اصلی: {rrp_price_toman:,} تومان"
                                    price_text += f"\n      🔻 تخفیف: {discount}%"
                                price_text += f"\n      {'✅ موجود' if is_available else '⚠️ ناموجود'}"
                            else:
                                price_text = "❌ ناموجود"
                            
                            rating = product.get('rating', {}).get('rate', 0)
                            rate_count = product.get('rating', {}).get('count', 0)
                            
                            url = f"https://www.digikala.com/product/dkp-{product_id}"
                            
                            result_text += f"{i}. **{title}**\n"
                            result_text += f"   🆔 شناسه: `{product_id}`\n"
                            result_text += f"   💵 قیمت: {price_text}\n"
                            if rating > 0:
                                result_text += f"   ⭐ امتیاز: {rating}/5 (از {rate_count} نفر)\n"
                            result_text += f"   🔗 لینک: {url}\n\n"
                        
                        return result_text
                    else:
                        return f"❌ محصولی با نام '{query}' یافت نشد"
                else:
                    return f"❌ خطا در ارتباط با دیجی‌کالا (کد {response.status})"
    except Exception as e:
        logger.error(f"خطا در جستجوی دیجی‌کالا: {e}")
        return f"❌ خطا در جستجو: {str(e)}"

async def get_user_id_info(event, target=None):
    try:
        if target:
            if target.startswith('@'):
                target = target[1:]
            
            try:
                entity = await client.get_entity(target)
                user_id = entity.id
                user_type = "کاربر"
                
                if hasattr(entity, 'title'):
                    user_type = "کانال/گروه"
                    name = entity.title
                else:
                    name = f"{entity.first_name or ''} {entity.last_name or ''}".strip()
                
                username = getattr(entity, 'username', None)
                
                result = f"""
👤 **اطلاعات {user_type}**

🆔 آیدی عددی: `{user_id}`
📝 نام: {name}
"""
                if username:
                    result += f"📱 یوزرنیم: @{username}"
                
                return result
            except Exception as e:
                return f"❌ موجودی با شناسه '{target}' یافت نشد"
        else:
            me = await client.get_me()
            return f"""
👤 **اطلاعات شما**

🆔 آیدی عددی: `{me.id}`
📝 نام: {me.first_name or ''} {me.last_name or ''}
📱 یوزرنیم: @{me.username if me.username else 'ندارد'}
"""
    except Exception as e:
        return f"❌ خطا: {str(e)}"

async def send_command_list(event):
    try:
        font_samples = ""
        font_counter = 0
        font_list = [
            ("کلاسیک", "classic"), ("مدرن", "modern"), ("مونو", "mono"),
            ("بولد", "bold"), ("فانسی", "fancy"), ("دوبل", "double"),
            ("کد", "code"), ("رومن", "roman"), ("دایره", "circle"),
            ("مربع", "square"), ("ریاضی", "math"), ("زیرنویس", "subscript"),
            ("بالانویس", "superscript"), ("پهن", "fullwidth"), ("ارزی", "currency")
        ]
        
        for persian_name, font_key in font_list:
            if font_key in fonts:
                font_samples += f"• `فونت {persian_name}` - نمونه: {fonts[font_key]['sample']}\n"
                font_counter += 1
                if font_counter % 5 == 0:
                    font_samples += "\n"
        
        command_list = f"""
📋 **لیست دستورات سلف**

**⚡ مدیریت دشمن و دوست:**
• `تنظیم بدخا` (ریپلای) - اضافه به لیست بدخا
• `حذف بدخا` (ریپلای) - حذف از لیست بدخا
• `تنظیم مشتی` (ریپلای) - اضافه به لیست مشتی
• `حذف مشتی` (ریپلای) - حذف از لیست مشتی

**⏰ مدیریت زمان:**
• `تایم روشن` - فعال‌سازی ساعت زنده
• `تایم خاموش` - غیرفعال‌سازی ساعت

**🎨 فونت‌های اعداد:**
{font_samples}

**🎨 استایل خودکار متن:**
• `تنظیم استایل بولد` - فعال‌سازی استایل بولد
• `تنظیم استایل ایتالیک` - فعال‌سازی استایل ایتالیک
• `تنظیم استایل عادی` - غیرفعال‌سازی استایل

**🔇 مدیریت سکوت پیوی:**
• `سکوت پیوی روشن` - فعال‌سازی سکوت
• `سکوت پیوی خاموش` - غیرفعال‌سازی سکوت
• `سکوت آیدی [آیدی]` - اضافه کردن به لیست سکوت

**💳 مدیریت کارت بانکی:**
• `تنظیم کارت شماره نام [درگاه]` - تنظیم اطلاعات کارت
• `کارت` - دریافت اطلاعات کارت

**🛒 جستجو در دیجی‌کالا:**
• `سرچ دیجی [نام محصول]` - جستجوی محصول

**ℹ اطلاعات:**
• `آیدی من` - دریافت آیدی عددی
• `آیدی [یوزرنیم]` - دریافت آیدی کاربر
• `تاریخ و ساعت` - نمایش تاریخ و ساعت
• `لیست دستورات` - نمایش این راهنما
"""
        await event.message.edit(command_list)
    except Exception as e:
        logger.error(f"خطا در send_command_list: {e}")

async def handle_silent_pv(event):
    global silent_pv_enabled
    
    try:
        if event.is_private and event.sender_id != allowed_user_id:
            if silent_pv_enabled or event.sender_id in silent_pv_users:
                await event.message.delete()
                if event.is_reply:
                    replied = await event.get_reply_message()
                    if replied and replied.sender_id == allowed_user_id:
                        await replied.delete()
    except Exception as e:
        logger.error(f"خطا در سکوت پیوی: {e}")

async def log_message_action(event, action_type):
    global message_log_enabled, delete_log_enabled, edit_log_enabled
    
    if not hasattr(event, 'is_private') or not event.is_private:
        return
    
    try:
        if action_type == "edit" and edit_log_enabled:
            if hasattr(event, 'message') and event.message:
                message = event.message
                sender = await message.get_sender()
                
                sender_id = message.sender_id
                sender_name = "ناشناس"
                sender_username = "ندارد"
                
                if sender:
                    sender_name = getattr(sender, 'first_name', '') or getattr(sender, 'title', 'ناشناس')
                    sender_username = getattr(sender, 'username', 'ندارد')
                
                old_text = message_edit_log.get(message.id, "پیام جدید")
                new_text = message.text if message.text else "مدیا"
                
                message_edit_log[message.id] = new_text
                
                log_text = f"""
✏️ **پیام ادیت شد (پیوی)**

👤 **فرستنده:**
   • آیدی: `{sender_id}`
   • نام: {sender_name}
   • یوزرنیم: @{sender_username}

📝 **متن قبلی:** {old_text[:200]}
📄 **متن جدید:** {new_text[:200]}
⏰ **زمان:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
                await client.send_message('me', log_text)
                
        elif action_type == "delete" and delete_log_enabled:
            deleted_count = len(event.deleted_ids) if hasattr(event, 'deleted_ids') else 1
            
            log_text = f"""
🗑 **پیام حذف شد (پیوی)**

🔢 **تعداد پیام‌ها:** {deleted_count}
⏰ **زمان:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
            await client.send_message('me', log_text)
            
    except Exception as e:
        logger.error(f"خطا در لاگ {action_type}: {e}")

async def manage_lists_via_reply(event):
    try:
        if event.is_reply and event.sender_id == allowed_user_id:
            replied = await event.get_reply_message()
            if replied:
                sender_id = replied.sender_id
                
                if 'تنظیم بدخا' in event.raw_text:
                    enemies[sender_id] = 'دشمن'
                    await event.message.edit(f"✅ کاربر {sender_id} به لیست بدخا اضافه شد")
                elif 'تنظیم مشتی' in event.raw_text:
                    friends[sender_id] = 'دوست'
                    await event.message.edit(f"✅ کاربر {sender_id} به لیست مشتی اضافه شد")
                elif 'حذف بدخا' in event.raw_text:
                    if sender_id in enemies:
                        del enemies[sender_id]
                        await event.message.edit(f"✅ کاربر {sender_id} از لیست بدخا حذف شد")
                elif 'حذف مشتی' in event.raw_text:
                    if sender_id in friends:
                        del friends[sender_id]
                        await event.message.edit(f"✅ کاربر {sender_id} از لیست مشتی حذف شد")
    except Exception as e:
        logger.error(f"خطا در manage_lists_via_reply: {e}")

async def handle_commands(event):
    global time_enabled, current_font_style, silent_pv_enabled
    global message_log_enabled, delete_log_enabled, edit_log_enabled
    global card_info, auto_text_style
    global silent_pv_users
    
    try:
        text = event.raw_text.strip()
        
        # دستورات فونت
        font_commands = {
            "فونت کلاسیک": "classic", "فونت مدرن": "modern", "فونت مونو": "mono",
            "فونت بولد": "bold", "فونت فانسی": "fancy", "فونت دوبل": "double",
            "فونت کد": "code", "فونت رومن": "roman", "فونت دایره": "circle",
            "فونت مربع": "square", "فونت ریاضی": "math", "فونت زیرنویس": "subscript",
            "فونت بالانویس": "superscript", "فونت پهن": "fullwidth", "فونت ارزی": "currency"
        }
        
        for cmd, style in font_commands.items():
            if text == cmd:
                current_font_style = style
                sample = fonts[style]["sample"]
                await event.message.edit(f"✅ فونت به {cmd.replace('فونت ', '')} تغییر کرد\n📝 نمونه: {sample}")
                return
        
        # دستورات استایل
        style_commands = {
            "تنظیم استایل بولد": "bold",
            "تنظیم استایل ایتالیک": "italic",
            "تنظیم استایل آندرلاین": "underline",
            "تنظیم استایل مونو": "mono",
            "تنظیم استایل اسپویلر": "spoiler",
            "تنظیم استایل عادی": None
        }
        
        for cmd, style in style_commands.items():
            if text == cmd:
                if style:
                    auto_text_style = style
                    await event.message.edit(f"✅ استایل خودکار به {cmd.replace('تنظیم استایل ', '')} تغییر کرد")
                else:
                    auto_text_style = None
                    await event.message.edit("✅ استایل خودکار غیرفعال شد")
                return
        
        # ارسال با استایل
        if text.startswith("ارسال بولد "):
            await send_with_style(event, text[11:], "bold")
            await event.message.delete()
            return
        elif text.startswith("ارسال ایتالیک "):
            await send_with_style(event, text[14:], "italic")
            await event.message.delete()
            return
        
        # مدیریت کارت
        if text.startswith("تنظیم کارت "):
            parts = text[11:].strip().split(maxsplit=2)
            if len(parts) >= 2:
                card_number = parts[0].replace(' ', '').replace('-', '')
                card_name = parts[1]
                card_gateway = parts[2] if len(parts) > 2 else ""
                
                if len(card_number) == 16 and card_number.isdigit():
                    card_info = {
                        "number": card_number,
                        "name": card_name,
                        "gateway": card_gateway
                    }
                    await event.message.edit("✅ اطلاعات کارت با موفقیت ذخیره شد")
                else:
                    await event.message.edit("❌ شماره کارت باید 16 رقم باشد")
            else:
                await event.message.edit("❌ فرمت صحیح: تنظیم کارت شماره‌کارت نام [درگاه]")
            return
        
        elif text == "کارت":
            if card_info and card_info.get("number"):
                card_number = card_info["number"]
                formatted_card = ' '.join([card_number[i:i+4] for i in range(0, 16, 4)])
                
                result = f"""
💳 **اطلاعات کارت بانکی**

📌 شماره کارت: `{formatted_card}`
👤 به نام: {card_info['name']}
"""
                if card_info.get('gateway'):
                    result += f"🔗 درگاه پرداخت: {card_info['gateway']}"
                await event.message.edit(result)
            else:
                await event.message.edit("❌ اطلاعات کارتی ثبت نشده است")
            return
        
        # دستورات زمان
        elif text == "تایم روشن":
            time_enabled = True
            await event.message.edit("✅ تایم فعال شد")
            return
        elif text == "تایم خاموش":
            time_enabled = False
            await event.message.edit("❌ تایم غیرفعال شد")
            me = await client.get_me()
            current_name = me.first_name or ""
            
            patterns = [r'\s*[𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵]{1,2}:[𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵]{2}\s*$',
                       r'\s*\d{1,2}:\d{2}\s*$']
            
            for pattern in patterns:
                current_name = re.sub(pattern, '', current_name)
            await client(UpdateProfileRequest(first_name=current_name.strip()))
            return
        
        # سکوت پیوی
        elif text == "سکوت پیوی روشن":
            silent_pv_enabled = True
            await event.message.edit("✅ سکوت پیوی فعال شد")
            return
        elif text == "سکوت پیوی خاموش":
            silent_pv_enabled = False
            await event.message.edit("❌ سکوت پیوی غیرفعال شد")
            return
        
        elif text.startswith("سکوت آیدی "):
            try:
                user_id = int(text[10:].strip())
                silent_pv_users.add(user_id)
                await event.message.edit(f"✅ آیدی {user_id} به لیست سکوت اضافه شد")
            except ValueError:
                await event.message.edit("❌ لطفاً آیدی عددی معتبر وارد کنید")
            return
        
        # لاگ
        elif text == "لاگ پیام روشن":
            message_log_enabled = True
            delete_log_enabled = True
            edit_log_enabled = True
            await event.message.edit("✅ لاگ پیام فعال شد")
            return
        elif text == "لاگ پیام خاموش":
            message_log_enabled = False
            delete_log_enabled = False
            edit_log_enabled = False
            await event.message.edit("❌ لاگ پیام غیرفعال شد")
            return
        
        # تاریخ
        elif text == "تاریخ و ساعت":
            info = get_date_time_info()
            response = f"""
📅 **تاریخ و ساعت**

⏰ ساعت: `{info['time_now']}`
📆 تاریخ شمسی: `{info['jalali_date']}` - {info['day_name_fa']}
🌍 تاریخ میلادی: `{info['gregorian_date']}` - {info['day_name_en']}

⏳ روزهای باقیمانده تا پایان ماه: {info['remaining_days_in_month']} روز
"""
            await event.message.edit(response)
            return
        
        # آیدی
        elif text == "آیدی من":
            result = await get_user_id_info(event)
            await event.message.edit(result)
            return
        
        elif text == "آیدی ریپلای" and event.is_reply:
            replied = await event.get_reply_message()
            sender = await replied.get_sender()
            user_id = sender.id
            name = getattr(sender, 'first_name', '') or getattr(sender, 'title', '')
            username = getattr(sender, 'username', None)
            
            result = f"""
👤 **اطلاعات کاربر ریپلای شده**

🆔 آیدی عددی: `{user_id}`
📝 نام: {name}
"""
            if username:
                result += f"📱 یوزرنیم: @{username}"
            
            await event.message.edit(result)
            return
        
        elif text.startswith("آیدی "):
            target = text[5:].strip()
            result = await get_user_id_info(event, target)
            await event.message.edit(result)
            return
        
        # دیجی‌کالا
        elif text.startswith("سرچ دیجی "):
            query = text[9:].strip()
            await event.message.edit(f"🛒 در حال جستجوی '{query}'...")
            result = await digikala_search(query)
            await event.message.edit(result)
            return
        
        # لیست دستورات
        elif text == "لیست دستورات":
            await send_command_list(event)
            return
            
    except Exception as e:
        logger.error(f"خطا در handle_commands: {e}")

async def update_profile_name():
    global time_enabled, current_font_style
    while True:
        try:
            if time_enabled:
                now = datetime.now()
                time_now = f"{now.hour}:{now.minute:02d}"
                time_formatted = apply_font(time_now, current_font_style)

                me = await client.get_me()
                current_name = me.first_name if me.first_name else ""
                
                patterns = [r'\s*[𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵]{1,2}:[𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵]{2}\s*$',
                           r'\s*\d{1,2}:\d{2}\s*$']
                
                for pattern in patterns:
                    current_name = re.sub(pattern, '', current_name)
                
                new_name = f"{current_name.strip()} {time_formatted}"
                await client(UpdateProfileRequest(first_name=new_name.strip()))
        except Exception as e:
            logger.error(f"خطا در به‌روزرسانی نام پروفایل: {e}")
        
        await asyncio.sleep(35)

# ============================================
# هندلرهای رویداد
# ============================================

@client.on(events.NewMessage)
async def new_message_handler(event):
    try:
        # ذخیره مدیا
        await save_media_with_dot(event)
        
        # ذخیره برای لاگ
        if event.is_private and event.sender_id != allowed_user_id:
            sender = await event.get_sender()
            sender_name = getattr(sender, 'first_name', '') or getattr(sender, 'title', 'ناشناس')
            message_delete_log[event.id] = {
                'sender_id': event.sender_id,
                'sender_name': sender_name,
                'text': event.raw_text if event.raw_text else "مدیا",
                'time': datetime.now()
            }
        
        # پاسخ به دشمنان و دوستان
        if event.sender_id != allowed_user_id:
            if event.sender_id in enemies:
                await send_random_reply(event, enemy_responses)
            elif event.sender_id in friends:
                await send_random_reply(event, friend_responses)
            
            await handle_silent_pv(event)
            return
        
        # بررسی دستورات
        text = event.raw_text.strip()
        
        if auto_text_style and text and not is_command(text):
            style = auto_text_style
            entities = []
            if style == "bold":
                entities = [MessageEntityBold(0, len(text))]
            elif style == "italic":
                entities = [MessageEntityItalic(0, len(text))]
            elif style == "underline":
                entities = [MessageEntityUnderline(0, len(text))]
            elif style == "mono":
                entities = [MessageEntityCode(0, len(text))]
            elif style == "spoiler":
                entities = [MessageEntitySpoiler(0, len(text))]
            
            await event.message.edit(text, formatting_entities=entities)
            return
        
        await handle_commands(event)
        await manage_lists_via_reply(event)
        await handle_name_change(event)
        
    except Exception as e:
        logger.error(f"خطا در new_message_handler: {e}")

@client.on(events.MessageEdited)
async def message_edit_handler(event):
    try:
        if edit_log_enabled:
            await log_message_action(event, "edit")
    except Exception as e:
        logger.error(f"خطا در message_edit_handler: {e}")

@client.on(events.MessageDeleted)
async def message_delete_handler(event):
    try:
        if delete_log_enabled:
            await log_message_action(event, "delete")
        
        if hasattr(event, 'messages') and event.messages:
            for msg_id in event.messages:
                if msg_id in message_delete_log:
                    del message_delete_log[msg_id]
    except Exception as e:
        logger.error(f"خطا در message_delete_handler: {e}")

# ============================================
# تابع اصلی
# ============================================

async def main():
    global client
    
    try:
        # ساخت کلاینت بر اساس نوع احراز هویت
        if BOT_TOKEN:
            # حالت ربات
            logger.info("🤖 استفاده از توکن ربات...")
            client = TelegramClient('bot_session', api_id, api_hash)
            await client.start(bot_token=BOT_TOKEN)
        elif SESSION_STRING:
            # حالت اکانت با سشن ذخیره شده
            logger.info("🔐 استفاده از سشن ذخیره شده...")
            client = TelegramClient(StringSession(SESSION_STRING), api_id, api_hash)
            await client.start()
        else:
            # اگر هیچکدام نبود - فقط برای اولین بار روی کامپیوتر شخصی
            logger.warning("⚠️ هیچ توکن یا سشنی یافت نشد!")
            logger.warning("برای اولین بار روی کامپیوتر خودت اجرا کن و SESSION_STRING رو ذخیره کن")
            
            # ساخت کلاینت معمولی
            client = TelegramClient('session', api_id, api_hash)
            await client.start()
            
            # دریافت سشن استرینگ
            string_session = StringSession.save(client.session)
            logger.info("\n" + "="*50)
            logger.info("✅ سشن ساخته شد! این رو توی Railway بذار:")
            logger.info(f"SESSION_STRING={string_session}")
            logger.info("="*50 + "\n")
            
            # می‌تونیم برنامه رو متوقف کنیم
            await client.disconnect()
            return
        
        # دریافت اطلاعات کاربر
        me = await client.get_me()
        logger.info(f"✅ ربات با موفقیت راه‌اندازی شد!")
        logger.info(f"👤 اکانت: {me.first_name}")
        logger.info(f"🆔 آیدی: {me.id}")
        
        # شروع تسک آپدیت اسم
        asyncio.create_task(update_profile_name())
        
        # تا قطع شدن منتظر می‌مونه
        await client.run_until_disconnected()
        
    except Exception as e:
        logger.error(f"❌ خطای اصلی: {e}")
        traceback.print_exc()
        logger.info("🔄 ری‌استارت در 10 ثانیه...")
        await asyncio.sleep(10)
        await main()

# ============================================
# اجرای اصلی
# ============================================

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("❌ ربات متوقف شد")
    except Exception as e:
        logger.error(f"خطای بحرانی: {e}")
        traceback.print_exc()
        logger.info("🔄 ری‌استارت در 10 ثانیه...")
        time.sleep(10)
        # ری‌استارت خودکار
        os.execl(sys.executable, sys.executable, *sys.argv)
