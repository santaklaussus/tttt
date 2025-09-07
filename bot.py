from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes,CallbackQueryHandler
import os
from dotenv import load_dotenv
# from llm import HistoryCreater
import json
import asyncio
from openai import AsyncOpenAI
from io import BytesIO
from openai import AsyncOpenAI, APIConnectionError, APIStatusError
import asyncio
import re
from transformers import pipeline
from llm import ChronologyAnalyzer
from telegram.ext import CommandHandler
import torch
from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from transformers import pipeline
from llm import PhotoAnalyzer, MainBot
import os 
from dotenv import load_dotenv 
import base64
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from datetime import datetime, timedelta
import calendar
from llm import ContextWriter, PsychoAnalyzer, AudioToText
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

from datetime import datetime

def is_valid_date(text: str) -> bool:
    try:
        datetime.strptime(text, "%d/%m/%Y")
        return True
    except ValueError:
        return False

photo_analyzer = PhotoAnalyzer()

context_writer = ContextWriter()

psycho_analysis = PsychoAnalyzer()

mainbot = MainBot()
whisper = AudioToText()
chronology_analyzer = ChronologyAnalyzer()
load_dotenv()
TELEGRAM_API = os.getenv("TELEGRAM_BOT_API")
CHATGPT_API_KEY = os.getenv("OPENAI_API_KEY")




def clear_user_flags(context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Удаляет из context.user_data все ключи, кроме 'phone_number' и 'is_logged'.
    """
    keys_to_keep = {"phone_number", "is_logged"}
    for key in list(context.user_data.keys()):
        if key not in keys_to_keep:
            context.user_data.pop(key, None)




async def handle_date(update:Update, context:ContextTypes.DEFAULT_TYPE):
    context.user_data["date"] = update.message.text 
    context.user_data["waiting_for_context"] = True
    await update.message.reply_text("Напишите контекст того что случилось")
    














async def handle_number(update:Update, context:ContextTypes.DEFAULT_TYPE):
    phone_number = update.message.text
    context.user_data["phone_number"] = phone_number
    with open("users.json",'r', encoding='utf8') as file:
        users = json.load(file)
    number_exists = False
    for user in users:
        if user["phone_number"] == phone_number:
            await update.message.reply_text("Данный номер уже существует!Введите другой!")
            number_exists = True
            context.user_data["registering_number"] = True 
            return
        
    if number_exists == False:
        context.user_data["registering_password"]  = True  
        await update.message.reply_text("Номер успешно записан!Теперь напишите пароль")

async def handle_password(update:Update, context:ContextTypes.DEFAULT_TYPE):
    password = update.message.text 
    phone_number = context.user_data.get("phone_number")
    new_user = {
        "phone_number":phone_number,
        "password":password
    }
    with open("users.json",'r', encoding='utf8') as file:
        users = json.load(file)
    
    users.append(new_user)
    
    with open("./users.json",'w', encoding='utf8') as file:
        json.dump(users, file, ensure_ascii=False, indent=2)
    
    await update.message.reply_text("Успешная регистрация!Введите /login для того чтобы войти в свой аккаунт")


async def handle_login_phone_number(update:Update, context:ContextTypes.DEFAULT_TYPE):
    phone_number = update.message.text 
    context.user_data["phone_number"] = phone_number 
    exists = False
    with open("./users.json","r", encoding='utf8') as file:
        users = json.load(file)
    for user in users:
        if user["phone_number"] == phone_number:
            await update.message.reply_text("Номер найден!Теперь введите пароль")
            context.user_data["login_password"] = True
            exists = True
            return
    if not exists:
        await update.message.reply_text("Нет номера, введите другой!")
        context.user_data["login_phone_number"] = True 
        return



async def handle_login_password(update:Update, context:ContextTypes.DEFAULT_TYPE):
    password = update.message.text 
    kb = [
        [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
    ]
    markup = InlineKeyboardMarkup(kb)
    with open("./users.json","r",encoding='utf8') as file:
        users = json.load(file)
    correct_password = False
    for user in users:
        if user["phone_number"] == context.user_data["phone_number"]:
            if user["password"] == password:
                await update.message.reply_text("Вы успешно залогинились!",reply_markup=markup)
                context.user_data["is_logged"] = True
                correct_password = True
                return 
    if correct_password == False:
        await update.message.reply_text("Неверный пароль. Введите заново")
        context.user_data["login_password"] = True 
        return



    
            



    
    # with open("./objects.json",'w', encoding='utf8') as file:
    #     json.dump(objects, file, ensure_ascii=False, indent=2)
    # kb = [
    #   [InlineKeyboardButton("Главное меню", callback_data="main_menu")]]
    # markup = InlineKeyboardMarkup(kb)
    # await update.message.reply_text("Успешно записана хронология и сделан псих анализ", reply_markup=markup)
    

async def perepiska(update:Update, context:ContextTypes.DEFAULT_TYPE):

    new_object = {
    "phone_number": context.user_data.get("phone_number"),
    "name": context.user_data["name"],
    "history": []
}

    # 1. Загрузим существующий список
    with open("history.json", "r", encoding="utf8") as f:
        history = json.load(f)
    
    

    # 2. Проверяем, есть ли уже такой объект
    exists = any(
        item.get("phone_number") == new_object["phone_number"]
        and item.get("name") == new_object["name"]
        for item in history
    )

    # 3. Если нет — добавляем и сохраняем
    if not exists:
        history.append(new_object)
        with open("history.json", "w", encoding="utf8") as f:
            json.dump(history, f, ensure_ascii=False, indent=4)
    
    for hist in history:
        if hist["phone_number"] == context.user_data.get("phone_number") and hist["name"] == context.user_data["name"]:
            needed_history = hist["history"]


    
    name = context.user_data["name"]
    bio = context.user_data["bio"]
    purpose = context.user_data["purpose"]
    chronology = context.user_data["chronology"]
    psycho = context.user_data["psycho"]
    psycho_photo = context.user_data["psycho_photo"]
    contextt = f"Имя человека, с которым общается наш герой:{name}\n\nИнформация об этом человеке:{bio},\n\n цель общения:{purpose}\n\n,Вот вся хронология событий от нашего героя:{chronology}\n\n, вот психологический портрет человека который взаимодействует с нашим героем:{psycho},псих анализ на основе фото:{psycho_photo}\n"
    prompt = f"Вот что пишет главный герой тебе, обращаясь за помощью:\n{update.message.text}\nОЧЕНЬ ВАЖНО - ответь ему напрямую как будто бы говоришь с ним, чтобы он думал, что он настоящий, реальный"
    result = mainbot._call(contextt, prompt, needed_history)
    new = [
        {"role": "user",      "content": prompt},
        {"role": "assistant", "content": result}
    ]
    with open("history.json",'r', encoding='utf8') as file:
        hist = json.load(file)
    for obj in hist:
        if obj["phone_number"] == context.user_data.get("phone_number") and obj["name"] == context.user_data["name"]:
            obj["history"].extend(new)
            break
    with open("history.json",'w', encoding='utf8') as file:
        json.dump(hist,file, ensure_ascii=False, indent=4)
    await send_long_message(update.message, result)




async def message_router(update:Update, context:ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("perepiska",False) == True:

        await perepiska(update, context)
    elif context.user_data.get("registering_number", False) == True:
        context.user_data["registering_number"] = False
        await handle_number(update, context)
    elif context.user_data.get("registering_password", False) == True:
        context.user_data["registering_password"] = False
        await handle_password(update, context)
    elif context.user_data.get('waiting_for_date', False):
        context.user_data['waiting_for_date'] = False
        await handle_date(update,context)
    elif context.user_data.get("waiting_for_admin_psycho") == True:
        context.user_data["waiting_for_admin_psycho"] = False 
        name = context.user_data.get("name")
        phone = context.user_data.get("phone")
        with open("objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone:
                obj["psycho_photo"] = update.message.text
        with open("objects.json",'w', encoding='utf8') as file:
            json.dump(objects,file, ensure_ascii=False, indent=2)
        kb = [[InlineKeyboardButton("Главное меню",callback_data="main_menu")]]
        markup = InlineKeyboardMarkup(kb)
        await update.message.reply_text("Анализ записан", reply_markup=markup)
        

    elif context.user_data.get("login_phone_number", False) == True:
        context.user_data["login_phone_number"] = False
        await handle_login_phone_number(update, context)
    elif context.user_data.get("login_password", False) == True:
        context.user_data["login_password"] = False 
        await handle_login_password(update, context)
    elif context.user_data.get("waiting_for_chronology_date", False) == True:
        
        if is_valid_date(update.message.text) == True:
            context.user_data["chronology_date"] = update.message.text 
            context.user_data["waiting_for_chronology"] = True
            context.user_data["waiting_for_chronology_date"] = False
            await update.message.reply_text("Теперь напишите события того дня максимально подробно, либо скиньте голосовое")
        else:
            await update.message.reply_text("Неверный формат!Напишите заново")
        # await add_hronology(update,context)
    elif context.user_data.get("waiting_for_chronology") == True:
        context.user_data["waiting_for_chronology"] = False
        date = context.user_data["chronology_date"]
        chronology = update.message.text 
        block = {
            "date":date, 
            "description":chronology
        }
        # block = f"{date}\n:{chronology}."
        with open("./objects.json","r", encoding='utf8') as file:
            objects = json.load(file)

        name = context.user_data["name_for_change_chronology"]
        for obj in objects:
            if obj["phone_number"] == context.user_data.get("phone_number") \
            and obj["name"] == context.user_data["name_for_change_chronology"]:
                lst = obj.setdefault("chronology", [])

                break
        
        d_new = datetime.strptime(date,"%d/%m/%Y") 
        inserted = False
        for i, e in enumerate(lst):
            if datetime.strptime(e["date"],"%d/%m/%Y") == d_new:
                e["description"] += "\n" + chronology
                inserted = True
                break


            elif datetime.strptime(e["date"],"%d/%m/%Y") > d_new:
                lst.insert(i, block)
                inserted = True
                break
           
        if not inserted:

            lst.append(block)




        with open("./objects.json","w", encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        # user_id = update.effective_user.id 
        phone_number = context.user_data.get("phone_number")
        kb = [
            [InlineKeyboardButton("Добавить хронологию общения", callback_data=f"add_chronology_{phone_number}_{name}")],
            [InlineKeyboardButton("Начать псих-анализ", callback_data=f"start_psycho_analysis_{phone_number}_{name}")],
            [InlineKeyboardButton("Добавить информацию о самом обьекте", callback_data=f"change_bio_{phone_number}_{name}")],
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        text = json.dumps(lst, ensure_ascii=False)
        print(f"ТО ЧТО ПОПАДАЕТ В ХРОНИКА:{text}")
        result = chronology_analyzer._call(text)
        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                obj["new_chronology"] = result 
            
                break 
        with open("objects.json",'w',encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        await update.message.reply_text("Успешно записана хронология. Жеалете продолжить добавлять новые детали или сделать псих анализ на основе хронологии?На каждое событие отдельного дня нажимаете ДОБАВИТЬ ХРОНОЛОГИЯ.", reply_markup=markup)
        
        


        

        


    elif context.user_data.get("waiting_for_bio", False) == True:
        context.user_data["waiting_for_bio"] = False
        name = context.user_data["name_for_change_chronology"]
        with open("objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == context.user_data.get("phone_number"):
                obj["bio"] = update.message.text 
                
                break 
        
        with open("objects.json",'w', encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        kb = [
            
            [InlineKeyboardButton("Добавить хронологию общения", callback_data=f"add_chronology_{context.user_data.get("phone_number")}_{name}")],
            [InlineKeyboardButton("Начать псих-анализ", callback_data=f"start_psycho_analysis_{context.user_data.get("phone_number")}_{name}")],
            [InlineKeyboardButton("Добавить информацию о самом обьекте", callback_data=f"change_bio_{context.user_data.get("phone_number")}_{name}")],
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        await update.message.reply_text("Новая инфа записана", reply_markup=markup)







    elif context.user_data.get("waiting_for_creating_object_name", False) == True:
        context.user_data["new_object_name"] = update.message.text
        with open("./objects.json", "r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == context.user_data["new_object_name"] and obj["phone_number"] == context.user_data["phone_number"]:
                await update.message.reply_text("У вас уже есть обьект с таким именем!")
                return
        # context.user_data["new_object_name"] = update.message.text   
        context.user_data["waiting_for_creating_object_name"] = False
        context.user_data["waiting_for_creating_object_purpose"] = True
        await update.message.reply_text("Напишите цель общения")
                
    elif context.user_data.get("waiting_for_creating_object_purpose") == True:
        context.user_data["waiting_for_creating_object_purpose"] = False 
        context.user_data["new_object_purpose"] = update.message.text
        kb = [
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        with open("./objects.json","r",encoding='utf8') as file:
            objects = json.load(file)
        
        woman = {"phone_number":context.user_data.get("phone_number"), "name":context.user_data["new_object_name"], "purpose":context.user_data["new_object_purpose"]}
        objects.append(woman)
        with open("./objects.json","w", encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)



        await update.message.reply_text("Обьект успешно создан!",reply_markup=markup)
        


async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    clear_user_flags(context)
    # phone_number = context.user_data.get("phone_number")
    


    
    # kb = [[InlineKeyboardButton("Посмотреть фото для анализа",callback_data="admin_photo_see")]]
    # markup = InlineKeyboardMarkup(kb)
    # await update.message.reply_text("Меню",reply_markup=markup)

    
        
    if not context.user_data.get("is_logged"):
        await update.message.reply_text("⚠️ Сначала войдите командой /login")
        return
    clear_user_flags(context)
    context.user_data["perepiska"] = False
        # user_id = update.effective_user.id

        # Собираем кнопки из objects.json
    kb = []
    with open("./objects.json", "r", encoding="utf8") as file:
        objects = json.load(file)

    for obj in objects:
        if obj["phone_number"] == context.user_data.get("phone_number"):
            # Берём первый предложение психологического портрета
            psycho_raw = obj.get("psycho", "")
            psycho = psycho_raw.split(".")[0] or "Нет информации"
            label = (
                f"Имя: {obj['name']}\n "
                f"Цель общения: {obj['purpose']}\n "
                    
            )
            cb_data = f"object_{context.user_data.get("phone_number")}_{obj['name']}"
            kb.append([InlineKeyboardButton(label, callback_data=cb_data)])

        # Кнопка добавления нового объекта
    kb.append([
        InlineKeyboardButton("Добавить новый объект", callback_data="add_new_object")
        ])

    markup = InlineKeyboardMarkup(kb)

        # Отправляем главное меню как ответ на команду /menu
    await update.message.reply_text(
        "👥 Главное меню — выберите объект или добавьте новый:",
        reply_markup=markup
    )


async def main_menu(update:Update, context:ContextTypes.DEFAULT_TYPE):
    clear_user_flags(context)
    phone_number = context.user_data.get("phone_number")
    with open("users.json",'r', encoding='utf8') as file:
        users = json.load(file)
    for user in users:
        if user["phone_number"] == phone_number:
            role = user.get("role")
    with open("users.json",'r',encoding='utf8') as file:
        users = json.load(file)
    

    if role == "admin":
        kb = [[InlineKeyboardButton("Посмотреть фото для анализа",callback_data="admin_photo_see")],
              
              
              ]
        for user in users:
            if "role" not in user:  # кнопка только если нет поля "role"
                kb.append([InlineKeyboardButton(
                    user["phone_number"], 
                    callback_data=f"info_{user['phone_number']}"
                )])
            
        markup = InlineKeyboardMarkup(kb)
        await update.callback_query.message.edit_text("Меню",reply_markup=markup)

    else:
        phone_number = context.user_data.get("phone_number")
        kb = []
        with open("./objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        for object in objects:
            if object["phone_number"] == phone_number:
                psycho_raw = object.get("psycho", "")
                psycho = psycho_raw.split(".")[0]
                if not psycho:
                    psycho = "Нет информации"
                kb.append([InlineKeyboardButton(f"Имя:{object["name"]}\n Цель общения:{object["purpose"]}\n Типаж:{psycho}", callback_data=f"object_{phone_number}_{object["name"]}")])
        kb.append([InlineKeyboardButton("Добавить новый обьект",callback_data="add_new_object")])
        kb.append([InlineKeyboardButton("Инструкция", callback_data="instruction")])
        markup = InlineKeyboardMarkup(kb)
        await update.callback_query.message.edit_text("👥 Главное меню — выберите объект или добавьте новый:",reply_markup=markup)
    
              
    

  

async def show_object_profile(update:Update, context:ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    
    data = query.data
    name = data.split("_")[-1]
    # user_id = data.split("_")[-2]
    phone_number = context.user_data.get("phone_number")
    kb = [
        [InlineKeyboardButton("Начать чат",callback_data=f"start_chat_{phone_number}_{name}")],
        [InlineKeyboardButton("Добавить информацию обьекте",callback_data=f"start_info_{phone_number}_{name}")],
        [InlineKeyboardButton("Посмотреть псих анализ обьекта", callback_data=f"psycho_analysis_see_{phone_number}_{name}")],
        [InlineKeyboardButton("Посмотреть ключевые точки общения", callback_data=f"lenta_{phone_number}_{name}")],
        [InlineKeyboardButton("Скинуть фото для псих анализа",callback_data=f"photo_psycho_{phone_number}_{name}")],
        [InlineKeyboardButton("Посмотреть псих анализ на основе фото",callback_data=f"see_photo_psycho_{phone_number}_{name}")],
        [InlineKeyboardButton("Главное меню",callback_data="main_menu")]
    ]
    markup = InlineKeyboardMarkup(kb)
    await query.message.edit_text("Выберите действие:",reply_markup=markup)

async def start(update:Update, context:ContextTypes.DEFAULT_TYPE):
    clear_user_flags(context)
    await update.message.reply_text(f"""👋 Привет! Я Chathitch – твой личный помощник в общении с противоположным полом.
Ты можешь рассказать мне о человеке, с которым хочешь общаться: кто он/она, где вы познакомились и какие у тебя цели.

✨ Я сделаю психологический разбор, помогу понять, как лучше вести разговор, и даже перепишусь с ним/ней вместе с тобой.
Давай сделаем твоё общение лёгким и интересным! 🚀
                                    """)
    await update.message.reply_text("Вот туториал\nhttps://youtu.be/inUx81Fl_8w")
    # await update.message.reply_text(f"Ваши флаги до:{context.user_data.get("is_logged")}, {context.user_data.get("phone_number")}")
    context.user_data.pop("is_logged", None)
    context.user_data.pop("phone_number", None)
    # await update.message.reply_text(f"Ваши флаги после:{context.user_data.get("is_logged")}, {context.user_data.get("phone_number")}")
    context.user_data["registering_number"] = True
    await update.message.reply_text("После того как посмотрите видео, напишите свой номер телефона для начала регистрации")

async def login(update:Update, context:ContextTypes.DEFAULT_TYPE):
    clear_user_flags(context)
    context.user_data["login_phone_number"] = True
    await update.message.reply_text("Введите номер телефона")


async def save_photos(update:Update, context:ContextTypes.DEFAULT_TYPE):
    url = context.user_data.get("current_photo")
    with open("objects.json",'r', encoding='utf8') as file:
        objects = json.load(file)
    for obj in objects:
        if obj["phone_number"] == context.user_data.get("phone_number") and obj["name"] == context.user_data.get("name_for_change_chronology"):
            if "photos" not in obj:
                obj["photos"] = []
            obj["photos"].append(url)  # Добавляем новые URL
            
            break 
    with open("objects.json", 'w', encoding='utf-8') as file:
        json.dump(objects, file, ensure_ascii=False, indent=2)
    
    await update.message.reply_text("✅ Фотографии успешно сохранены!")




# async def send_photos_to_llm(update:Update, context:ContextTypes.DEFAULT_TYPE):
#     photo_urls = context.user_data.get("photo_urls")
#     name = context.user_data["name_for_change_chronology"]
#     result = photo_analyzer._call(photo_urls)
#     await update.message.reply_text(result)


async def add_photos(update:Update, context:ContextTypes.DEFAULT_TYPE):
    phone = context.user_data.get("phone_number")
    name = context.user_data.get('name_for_photos')
    # await update.message.reply_text(f"Начинаем добавлять фото, имя {name}, номер {phone}")
    with open("objects.json",'r', encoding='utf8') as file:
        objects = json.load(file)
    for obj in objects:
        if obj["phone_number"] == context.user_data.get("phone_number") and obj["name"] == context.user_data.get("name_for_photos"):
            if "photos" not in obj:
                obj["photos"] = []
            obj["photos"].extend(context.user_data.get("photo_urls", []))
            if "psycho_photo" in obj:
                del obj["psycho_photo"]
            break 
    with open("objects.json",'w', encoding='utf8') as file:
        json.dump(objects, file, ensure_ascii=False, indent=2)


async def photo_handler(update:Update, context:ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_for_photos") == True:
        highest_res_photo = update.message.photo[-1]
        file = await context.bot.get_file(highest_res_photo.file_id)
        if "photo_urls" not in context.user_data:
            context.user_data["photo_urls"] = []
        context.user_data["photo_urls"].append(file.file_path)
        
        # await update.message.reply_text(f"✅ Фото сохранено!")
        # await update.message.reply_text(context.user_data["photo_urls"])
        
        # Сбрасываем предыдущий таймер (если был)
        if 'delay_task' in context.user_data:
            context.user_data['delay_task'].cancel()
        
        # Создаем новую задачу для задержки
        async def delayed_action():
            try:
                await asyncio.sleep(5)
                # Выполняется только если не было нового вызова
                # await update.message.reply_text("2сек прошло!")
                await update.message.reply_text("Анализ начат, ждите пока не придет ответ./menu")
                await add_photos(update,context)
            except asyncio.CancelledError:
                # Задача была отменена новым вызовом
                pass
        
        # Сохраняем задачу в user_data
        context.user_data['delay_task'] = asyncio.create_task(delayed_action())


# async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     if context.user_data.get("waiting_for_chronology"):
#         highest_res_photo = update.message.photo[-1]
#         file = await context.bot.get_file(highest_res_photo.file_id)
#         if "photo_urls" not in context.user_data:
#             context.user_data["photo_urls"] = []
#         context.user_data["photo_urls"].append(file.file_path)
        
#         # await update.message.reply_text(f"✅ Фото сохранено!")
#         # await update.message.reply_text(context.user_data["photo_urls"])
        
#         # Сбрасываем предыдущий таймер (если был)
#         if 'delay_task' in context.user_data:
#             context.user_data['delay_task'].cancel()
        
#         # Создаем новую задачу для задержки
#         async def delayed_action():
#             try:
#                 await asyncio.sleep(2)
#                 # Выполняется только если не было нового вызова
#                 await update.message.reply_text("2сек прошло!")
#                 await send_photos_to_llm(update,context)
#             except asyncio.CancelledError:
#                 # Задача была отменена новым вызовом
#                 pass
        
#         # Сохраняем задачу в user_data
#         context.user_data['delay_task'] = asyncio.create_task(delayed_action())
        
        












        
# async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     if context.user_data.get("waiting_for_chronology"):
#         # Отключаем флаг ожидания только после завершения обработки
#         date = context.user_data["chronology_date"]
        
#         # Для хранения URL всех фотографий из сообщения
#         urls = []
#         # print(update.message.photo.file_id)

#         # Обрабатываем ВСЕ фотографии в сообщении
#         best_quality = update.message.photo[-1]
            
#             # Получаем файл и его URL
#         tg_file = await context.bot.get_file(update.message.photo.file_id)
#         urls.append(tg_file)
        
#         # Отправляем пользователю все URL
#         await update.message.reply_text("Сохраненные фотографии:")
#         for url in urls:
#             await update.message.reply_text(url)
        
        # # Выключаем режим ожидания
        # context.user_data["waiting_for_chronology"] = False
        # name = context.user_data["name_for_change_chronology"]
        # chronology = photo_analyzer._call(name, urls)
        # block = {
        #     "date":date, 
        #     "description":chronology
        # }
        # # block = f"{date}\n:{chronology}."
        # with open("./objects.json","r", encoding='utf8') as file:
        #     objects = json.load(file)

        # name = context.user_data["name_for_change_chronology"]
        # for obj in objects:
        #     if obj["phone_number"] == context.user_data.get("phone_number") \
        #     and obj["name"] == context.user_data["name_for_change_chronology"]:
        #         lst = obj.setdefault("chronology", [])

        #         break
        
        # d_new = datetime.strptime(date,"%d/%m/%Y") 
        # inserted = False
        # for i, e in enumerate(lst):
        #     if datetime.strptime(e["date"],"%d/%m/%Y") == d_new:
        #         e["description"] += "\n" + chronology
        #         inserted = True
        #         break


        #     elif datetime.strptime(e["date"],"%d/%m/%Y") > d_new:
        #         lst.insert(i, block)
        #         inserted = True
        #         break
           
        # if not inserted:

        #     lst.append(block)




        # with open("./objects.json","w", encoding='utf8') as file:
        #     json.dump(objects, file, ensure_ascii=False, indent=2)
        

        # kb = [
            
        #     [InlineKeyboardButton("Добавить хронологию общения", callback_data=f"add_chronology_{context.user_data.get("phone_number")}_{name}")],
        #     [InlineKeyboardButton("Начать псих-анализ", callback_data=f"start_psycho_analysis_{context.user_data.get("phone_number")}_{name}")],
        #     [InlineKeyboardButton("Добавить информацию о самом обьекте", callback_data=f"change_bio_{context.user_data.get("phone_number")}_{name}")],
        #     [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        # ]
        # markup = InlineKeyboardMarkup(kb)


        # text = json.dumps(lst, ensure_ascii=False)
        # print(f"ТО ЧТО ПОПАДАЕТ В ХРОНИКА:{text}")
        # result = chronology_analyzer._call(text)
        # with open("objects.json","r", encoding='utf8') as file:
        #     objects = json.load(file)

        # phone_number = context.user_data.get("phone_number")
        # for obj in objects:
        #     if obj["name"] == name and obj["phone_number"] == phone_number:
        #         obj["new_chronology"] = result 
            
        #         break 
        # with open("objects.json",'w',encoding='utf8') as file:
        #     json.dump(objects, file, ensure_ascii=False, indent=2)


        # await update.message.reply_text("Успешно записана хронология. Жеалете продолжить добавлять новые детали или сделать псих анализ на основе хронологии?", reply_markup=markup)
        
   

MAX_LEN = 4000

async def send_long_message(message, text):
    for i in range(0, len(text), MAX_LEN):
        # передаём любые доп. параметры (например reply_markup) только в последнем куске
        chunk = text[i : i + MAX_LEN]
        kb = [
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        if i + MAX_LEN >= len(text):
            await message.reply_text(chunk, reply_markup=markup)
        else:
            await message.reply_text(chunk)
        # if i == 0 and i + MAX_LEN >= len(text):
        #     await message.reply_text(chunk, reply_markup=markup)
        # elif i == 0:
        #     await message.reply_text(chunk)
        # elif i + MAX_LEN >= len(text):
        #     await message.reply_text(chunk, reply_markup = markup)
        # else:
        #     await message.reply_text(chunk)

async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_for_chronology") == True:
        try:
            await update.message.reply_text("🔊 Обрабатываю голосовое сообщение...")
            
            voice = update.message.voice
            voice_file = await voice.get_file()
            
            # Скачиваем содержимое в BytesIO
            voice_data = BytesIO()
            await voice_file.download_to_memory(out=voice_data)
            voice_data.seek(0)  # Важно: перемотка в начало!
            
            # Используем асинхронный клиент
            client = AsyncOpenAI(api_key=CHATGPT_API_KEY)
            
            try:
                # Отправка в Whisper
                transcript = await client.audio.transcriptions.create(
                    model="whisper-1",
                    file=("voice.ogg", voice_data, "audio/ogg")
                )
                date = context.user_data["chronology_date"]
                chronology = transcript.text
                context.user_data["block"] = {
                    "date":date, 
                    "description":chronology
                }
                name = context.user_data.get("name_for_change_chronology")
                phone_number = context.user_data.get("phone_number")
                kb = [
                    
                    [InlineKeyboardButton("Да, все правильно",callback_data="continue_voice")],
                      [InlineKeyboardButton("Нет,перезаписать либо написать текстом",callback_data=f"add_chronology_{phone_number}_{name}")],
                       [InlineKeyboardButton("Главное меню",callback_data="main_menu")]
                       
                       ]
                      
                markup = InlineKeyboardMarkup(kb)
                await update.message.reply_text(f"Вот текст вашего голосового:{chronology}",reply_markup=markup)
                
            except APIConnectionError:
                await update.message.reply_text("❌ Ошибка соединения с OpenAI. Проверьте интернет-соединение.")
            except APIStatusError as e:
                await update.message.reply_text(f"🚫 Ошибка API: {e.status_code} - {e.message}")
            except asyncio.TimeoutError:
                await update.message.reply_text("⏳ Превышено время ожидания ответа от сервера")
            
        except Exception as e:
            await update.message.reply_text(f"⚠️ Ошибка: {str(e)}")
    else:
        return
    


async def callback_handler(update:Update, context:ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    if data == "main_menu":
        await main_menu(update,context)
    if data.startswith("object_"):
        await show_object_profile(update, context)
    if data.startswith("see_photo_psycho_"):
        name = data.split("_")[-1]
        with open("objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == context.user_data.get("phone_number"):
                psycho_photo = obj.get("psycho_photo","")

        await query.message.edit_text(f"Псих анализ на основе фото:{psycho_photo}")



    if data == "continue_voice":
        block = context.user_data.get("block")
        chronology = block.get("chronology")
        date = block.get("date")
        with open("./objects.json","r", encoding='utf8') as file:
            objects = json.load(file)

        name = context.user_data["name_for_change_chronology"]
        for obj in objects:
            if obj["phone_number"] == context.user_data.get("phone_number") \
            and obj["name"] == context.user_data["name_for_change_chronology"]:
                lst = obj.setdefault("chronology", [])

                break
                
        d_new = datetime.strptime(date,"%d/%m/%Y") 
        inserted = False
        for i, e in enumerate(lst):
            if datetime.strptime(e["date"],"%d/%m/%Y") == d_new:
                e["description"] += "\n" + chronology
                inserted = True
                break


            elif datetime.strptime(e["date"],"%d/%m/%Y") > d_new:
                lst.insert(i, block)
                inserted = True
                break
                
        if not inserted:

            lst.append(block)




        with open("./objects.json","w", encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
                # user_id = update.effective_user.id 
        phone_number = context.user_data.get("phone_number")
        kb = [
                    [InlineKeyboardButton("Добавить хронологию общения", callback_data=f"add_chronology_{phone_number}_{name}")],
                    [InlineKeyboardButton("Начать псих-анализ", callback_data=f"start_psycho_analysis_{phone_number}_{name}")],
                    [InlineKeyboardButton("Добавить информацию о самом обьекте", callback_data=f"change_bio_{phone_number}_{name}")],
                    [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
                ]
        markup = InlineKeyboardMarkup(kb)
        text = json.dumps(lst, ensure_ascii=False)
        print(f"ТО ЧТО ПОПАДАЕТ В ХРОНИКА:{text}")
        result = chronology_analyzer._call(text)
        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
                
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                obj["new_chronology"] = result 
                    
                break 
        with open("objects.json",'w',encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        await query.message.reply_text("Успешно записана хронология. Жеалете продолжить добавлять новые детали или сделать псих анализ на основе хронологии?На каждое событие отдельного дня нажимаете ДОБАВИТЬ ХРОНОЛОГИЯ.", reply_markup=markup)
        

               
        
        
        
        
        


    if data.startswith("admin_photo_see"):
        buttons = []
        with open("objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if "photos" in obj and "psycho_photo" not in obj:
                phone = obj.get("phone_number")
                name = obj.get("name")
                # context.user_data["photo_urls"] = obj.get("photos")
                buttons.append([InlineKeyboardButton(f"Номер:{phone}, имя обьекта:{name}", callback_data=f"write_psycho_{phone}_{name}")])
        
        buttons.append([InlineKeyboardButton("Главное меню",callback_data="main_menu")])
        markup = InlineKeyboardMarkup(buttons)
        await query.message.edit_text(f"Вот люди ждущие анализ", reply_markup=markup)

    if data.startswith("photo_psycho_"):
        name = data.split("_")[-1]
        context.user_data["name_for_photos"] = name
        context.user_data["waiting_for_photos"] = True
        await query.message.edit_text("Скиньте фото")




    if data.startswith("info_"):
        phone_number = data.split("_")[-1]
        context.user_data["peasent_phone_number"] = phone_number
        with open("objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        kb = []
        for obj in objects:
            if obj["phone_number"] == phone_number:
                kb.append([InlineKeyboardButton(obj["name"],callback_data=f"admin_see_{phone_number}_{obj['name']}")])
        kb.append([InlineKeyboardButton("Главное меню",callback_data="main_menu")])

        
        markup = InlineKeyboardMarkup(kb)
        await query.message.reply_text(f"Вот обьекты пользователя {phone_number}",reply_markup=markup)



    if data.startswith("admin_see_"):
        phone_number = data.split("_")[-2]
        name = data.split("_")[-1]
        with open("objects.json",'r',encoding='utf8') as file:
            objects = json.load(file)
        
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                purpose = obj.get("purpose")
                chronology = obj.get("chronology")
                chronology_text = ""
                for item in chronology:
                    chronology_text += f"{item['date']}\n{item['description']}\n\n"
                new_chronology = obj.get("new_chronology")
                bio = obj.get("bio")
                psycho = obj.get("psycho")
                psycho_photo = obj.get("psycho_photo")
                photos = obj.get("photos")

        with open("history.json",'r',encoding='utf8') as file:
            histories = json.load(file)

        for history in histories:
            if history["name"] == name and history["phone_number"] == phone_number:
                history_to_show = history["history"]
        kb = [[InlineKeyboardButton("Главное меню",callback_data="main_menu")]]
        markup = InlineKeyboardMarkup(kb)
        text = f"**********ПОЛЬЗОВАТЕЛЬ**********:{phone_number}\n\n\n**********ИМЯ ОБЬЕКТА**********:{name}\n\n\n**********ЦЕЛЬ ОБЩЕНИЯ**********:{purpose}\n\n\n**********ХРОНОЛОГИЯ**********:{chronology_text}\n\n\n**********ОПИСАНИЕ ХРОНОЛОГИИ**********:{new_chronology}\n\n\n**********ИНФА ОБ ОБЬЕКТЕ**********:{bio}\n\n\n**********ПСИХ ПОРТРЕТ**********:{psycho}\n\n\n**********ФОТО**********:{photos}\n\n\n**********ПСИХ АНАЛИЗ НА ОСНОВЕ ФОТО**********:{psycho_photo}"
        await send_long_message(query.message,text) 
        
            
        

    if data.startswith("write_psycho_"):
        phone = data.split("_")[-2]
        name = data.split("_")[-1]
        context.user_data["phone"] = phone 
        context.user_data["name"]= name
        with open("objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone:
                photo_urls = obj["photos"]
                break 
        context.user_data["waiting_for_admin_psycho"] = True
        await query.message.edit_text(f"Фотографии:{photo_urls}\nНапишите псих анализ")

    if data.startswith("change_bio_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id
        phone_number = context.user_data.get("phone_number")

        context.user_data["waiting_for_bio"] = True 
        with open("objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                bio = obj.get("bio")
            
        await query.message.edit_text(f"Нынешняя информация о человеке:{bio}\nНапишите новую информацию о данном человеке")



    if data == "instruction":
        kb = [[InlineKeyboardButton("Главное меню", callback_data="main_menu")]]
        markup = InlineKeyboardMarkup(kb)
        await query.edit_message_text("""Как работает система:

Для начала выберите один из объектов, затем воспользуйтесь опцией «Добавить информацию» и нажмите «Добавить хронологию общения». После завершения вы также можете указать дополнительную информацию об объекте — кто он/она, биографические данные и т.д.

Чтобы сформировать психологический портрет объекта, необходимо вручную нажать кнопку «Начать психоанализ».
⚠️ Важно: если хронология общения или информация об объекте окажется недостаточной, анализ выполнен не будет.

Обратите внимание: начать взаимодействие с ботом можно только после добавления хотя бы части хронологии общения — без этого анализ невозможен.""", reply_markup=markup)


    if data.startswith("start_info_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id 
        phone_number = context.user_data.get("phone_number")
        context.user_data["name_for_change_chronology"] = name 
        kb = [
            [InlineKeyboardButton("Добавить хронологию общения", callback_data=f"add_chronology_{phone_number}_{name}")],
            [InlineKeyboardButton("Начать псих-анализ", callback_data=f"start_psycho_analysis_{phone_number}_{name}")],
            [InlineKeyboardButton("Добавить информацию о самом обьекте", callback_data=f"change_bio_{phone_number}_{name}")],
            [InlineKeyboardButton("Главное меню",callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        await query.edit_message_text(
    text="Выберите, что вы хотите сделать",
    reply_markup=markup
)


    if data.startswith("lenta_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id 
        phone_number = context.user_data.get("phone_number")
        kb = [
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
            
        ]
        markup = InlineKeyboardMarkup(kb)
        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                lenta = obj.get("new_chronology")
        if lenta:
            await send_long_message(query.message, lenta)
        else:
            await query.edit_message_text("Вы не добавили никакой хронологии общения с этой девушкой",reply_markup=markup)
    if data.startswith("add_chronology_"):
        name = data.split("_")[-1]
        # user_id = data.split("_")[-2]
        phone_number = context.user_data.get("phone_number")
        
        
        context.user_data["waiting_for_chronology_date"] = True
        await query.message.edit_text("Прежде чем написать текст, сначала введите дату в формате день/месяц/год")
    
    
    if data.startswith("start_chat_"):
        name = data.split("_")[-1]
        
        with open("./objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == context.user_data.get("phone_number"):
                context.user_data["chronology"] = obj.get("chronology", [])
                context.user_data["psycho"] = obj.get("psycho")
                context.user_data["name"] = obj.get("name")
                context.user_data["purpose"] = obj.get("purpose")
                context.user_data["bio"] = obj.get("bio")
                context.user_data["psycho_photo"] = obj.get("psycho_photo")
                break
        if not context.user_data.get("chronology") and not context.user_data.get("bio"):
            kb = [[InlineKeyboardButton("ГЛавное меню",callback_data="main_menu")]]
            markup = InlineKeyboardMarkup(kb)
            await query.message.edit_text("Напишите хоть какую то инфу об обьекте", reply_markup=markup)
            return
        context.user_data["perepiska"] = True
        await query.message.edit_text("Чат с ботом-романтиком активен!Начните писать")

    if data == "add_new_object":
        context.user_data["waiting_for_creating_object_name"] = True
        await query.message.edit_text("Напишите имя обьекта")


    if data.startswith("psycho_analysis_see_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id 
        phone_number = context.user_data.get("phone_number")
        psycho_portret = ""
        with open("./objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["phone_number"] == phone_number and obj["name"] == name:
                psycho_portret = obj.get("psycho", "Информация отсутствует, добавьте хоть какую-то информацию и хронологию общения")
        MAX_LEN = 4000
        

        await send_long_message(query.message, f"Вот психологический портрет {name}:\n\n{psycho_portret}")


    if data.startswith("start_psycho_analysis_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id
        kb = [
            [InlineKeyboardButton("Главное меню",callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        phone_number = context.user_data.get("phone_number")
        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                chronology = obj.get("chronology",[])
                bio = obj.get("bio", "")
                bio_length = len(bio.strip())
                chronology_length = sum(len(item.get("description", "")) for item in chronology)

                if not chronology and not bio:
                    await update.callback_query.message.edit_text("У вашего обьекта нет био и хронологии!", reply_markup=markup)
                    return
                

                elif bio_length < 100 and chronology_length < 400:
                    await update.callback_query.message.edit_text(f"Слишком мало информации для анализа, chronnology:{chronology_length}, bio:{bio_length}", reply_markup=markup)
                    return
                else:
                    await update.callback_query.message.edit_text(f"Начало анализа...")
                
                break

        text = "\n".join(f"{e['date']}: {e['description']}" for e in chronology)
        text += f"\n{bio}"
        result = psycho_analysis._call(text)

        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["phone_number"] == phone_number and obj["name"] == name:
                
                obj["psycho"] = result

        with open("objects.json","w", encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        kb = [
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        await update.callback_query.message.reply_text("Псих анализ готов. Чтобы посмотреть зайдите в меню", reply_markup=markup)
       
        
async def logout(update:Update, context:ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("is_logged") == True:
        clear_user_flags(context)
        context.user_data.pop("is_logged", None)
        context.user_data.pop("phone_number", None)
        await update.message.reply_text(f"Вы вышли из аккаунта, {context.user_data.keys()}")
    else:
        await update.message.reply_text("Вы и так не залогинены")




if __name__ == "__main__":
    print("Бот запущен...")
    app = ApplicationBuilder().token(TELEGRAM_API).build()
    
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_router))
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("login",login))
    app.add_handler(CommandHandler("menu",menu_command))
    app.add_handler(CommandHandler("logout", logout))
    app.add_handler(CallbackQueryHandler(callback_handler ))
    app.add_handler(MessageHandler(filters.VOICE, voice_handler))
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
   


    app.run_polling()