import asyncio
from aiogram import Bot,Dispatcher,types,Router,F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup,KeyboardButton
from aiogram.enums import ChatAction
from config import token
from storage import load_data,save_data,get_user
from dify import send_message

bot=Bot(token=token)
dp=Dispatcher()
router=Router()
data=load_data()
menu=ReplyKeyboardMarkup(
keyboard=[
[KeyboardButton(text="💬 Новый диалог")],
[KeyboardButton(text="📚 История")],
[KeyboardButton(text="ℹ️ Помощь")]],resize_keyboard=True)
@router.message(Command("start"))
async def start(message:types.Message):
 user=get_user(data,message.from_user.id)
 user["conversation_id"]=None
 user["history"].clear()
 save_data(data)
 await message.answer(
 f"🏨 Добро пожаловать, {message.from_user.first_name}!\n\n"
 "Я ваш виртуальный ассистент отеля 🤖\n"
 "Я помогу вам:\n"
 "• выбрать и забронировать номер\n"
 "• узнать услуги и правила проживания\n"
 "• ответить на любые вопросы\n\n"
 "✨ Чем я могу вам помочь сегодня?",
 reply_markup=menu
 )
@router.message(Command("help"))
async def help_cmd(message:types.Message):
 await message.answer(
 "ℹ️ Доступные команды:\n\n"
 "/start — начать диалог\n"
 "/new — новый диалог\n"
 "/history — история сообщений\n"
 "/clear — очистить историю\n"
 "/stats — ваша статистика\n"
 "/about — информация об отеле\n\n"
 "💡 Просто напишите сообщение, и я помогу вам с бронированием 😊"
 )
@router.message(Command("new"))
async def new_chat(message:types.Message):
 user=get_user(data,message.from_user.id)
 user["conversation_id"]=None
 user["history"].clear()
 save_data(data)
 await message.answer("Новый диалог 🆕")
@router.message(Command("history"))
async def history(message:types.Message):
 user=get_user(data,message.from_user.id)
 text="\n\n".join([f"{h['role']}: {h['text']}" for h in user["history"][-10:]]) or "Пусто"
 await message.answer(text)
@router.message(Command("clear"))
async def clear(message:types.Message):
 user=get_user(data,message.from_user.id)
 user["history"].clear()
 user["conversation_id"]=None
 save_data(data)
 await message.answer("Очищено 🧹")
@router.message(F.photo)
async def photo(message:types.Message):
 await message.answer("🖼 не поддерживается")
@router.message(F.voice)
async def voice(message:types.Message):
 await message.answer("🎤 не поддерживается")
@router.message(F.sticker)
async def sticker(message:types.Message):
 await message.answer("😊 стикеры не поддерживаются")
@router.message(Command('stats'))
async def stats(message:types.Message):
 user=get_user(data,message.from_user.id)
 h=user["history"]
 count=sum(1 for i in h if i["role"]=="user")
 await message.answer(
 f"📊 Ваша статистика\n\n"
 f"👤 Гость: {message.from_user.first_name}\n"
 f"💬 Всего сообщений: {count}\n"
 f"📚 Всего записей в истории: {len(h)}\n\n"
 "🏨 Спасибо, что пользуетесь нашим сервисом!"
 )
@router.message(Command("about"))
async def about(message:types.Message):
 user=get_user(data,message.from_user.id)
 cid=user.get("conversation_id","")
 await bot.send_chat_action(message.chat.id,ChatAction.TYPING)
 try:
  r=send_message("Расскажи о себе",message.from_user.id,cid)
  if r.get("success"):
   user["conversation_id"]=r.get("conversation_id","")
   save_data(data)
  await message.answer(r.get("text","нет ответа"))
 except:
  await message.answer("❌ ошибка")
@router.message()
async def chat(message:types.Message):
 user=get_user(data,message.from_user.id)
 await bot.send_chat_action(message.chat.id,ChatAction.TYPING)
 user["history"].append({"role":"user","text":message.text})
 user["history"]=user["history"][-50:]
 r=send_message(message.text,message.from_user.id,user["conversation_id"])
 if not r.get("success"):
  await message.answer(r.get("text","ошибка"))
  return
 answer=r.get("text","нет ответа")
 user["conversation_id"]=r.get("conversation_id")
 user["history"].append({"role":"assistant","text":answer})
 save_data(data)
 await message.answer(answer)
async def main():
 dp.include_router(router)
 await dp.start_polling(bot)
if __name__=="__main__":
 asyncio.run(main())