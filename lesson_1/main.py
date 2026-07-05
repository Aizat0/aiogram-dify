from aiogram import Bot,Dispatcher,Router,F
from aiogram.enums.chat_action import ChatAction
from aiogram.filters import Command
from aiogram.types import Message
from dify import send_message
from lesson_1.config import token
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
bot=Bot(token=token)
router=Router()
dp=Dispatcher()
conversation_ids={}
messages_counter={}
users=set()
@router.message(Command('start'))
async def start_command(message:Message):
    name=message.from_user.first_name
    await message.answer(f'👋 Добро пожаловать, {name}!\n\nЯ AI помощник.\nМожете задавать любые вопросы.\n\nДоступные команды\n/start -- запуск\n/help -- помощь\n/clear -- очистка истории\n/about -- информация')
@router.message(Command('help'))
async def help_command(message:Message):
    await message.answer('Доступные команды\n/start -- запуск\n/help -- помощь\n/clear -- очистка истории\n/about -- информация')
@router.message(Command('about'))
async def about_command(message:Message):
    user_id=message.from_user.id
    conversation_id=conversation_ids.get(user_id,'')
    await bot.send_chat_action(chat_id=message.chat.id,action=ChatAction.TYPING)
    try:
        result=send_message('Расскажи о себе и своих возможностях.',user_id,conversation_id)
        if result['success']:
            conversation_ids[user_id]=result['conversation_id']
        await message.answer(result['text'])
    except:
        await message.answer('❌ Произошла ошибка.')
@router.message(Command('clear'))
async def clear_command(message:Message):
    user_id=message.from_user.id
    conversation_ids[user_id]=''
    await message.answer('✅ История успешно очищена')
@router.message(F.photo)
async def photo_command(message:Message):
    await message.answer('🖼 Пока я не умею работать с фото.')
@router.message(F.voice)
async def voice_command(message:Message):
    await message.answer('🎤 Голосовые сообщения пока не поддерживаются.')
@router.message(F.sticer)
async def gif_command(message:Message):
    await message.answer('Стикеры пока не поддерживаются.')
@router.message(F.text)
async def chat_command(message:Message):
    if not message.text.strip():
        await message.answer('Введите сообщение')
        return
    uses_id=message.from_user.id
    users.add(uses_id)
    logging.info(f'[{uses_id}] {message.from_user.first_name}: {message.text}')
    print({'All Users':len(users)})
    messages_counter[uses_id]=messages_counter.get(uses_id,0)+1
    conversation_id=conversation_ids.get(uses_id,'')
    await bot.send_chat_action(chat_id=message.chat.id,action=ChatAction.TYPING)
    try:
        result=send_message(message.text,uses_id,conversation_id)
        if result['success']:
            conversation_ids[uses_id]=result['conversation_id']
        answer = result["text"]
        await message.answer(f'💬 Сообщение №{messages_counter[uses_id]}\n\n🤖 Ответ AI:\n{answer}')
        logging.info(f'BOT -> [{uses_id}] {answer}')
    except:
        await message.answer('❌ Произошла ошибка.')
async def main():
    dp.include_router(router)
    await dp.start_polling(bot)
if __name__=='__main__':
    asyncio.run(main())