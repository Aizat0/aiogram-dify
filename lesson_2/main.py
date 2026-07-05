from aiogram import Bot,Dispatcher,Router,F
from aiogram.enums.chat_action import ChatAction
from aiogram.filters import Command
from aiogram.types import Message
from dify import send_message
from storage import load_data, save_data
from lesson_2.config import token
import asyncio
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
bot=Bot(token=token)
router=Router()
dp=Dispatcher()
data = load_data()
def get_user(user_id):
    user_id = str(user_id)
    if user_id not in data:
        data[user_id] = {
            'conversation_id': '',
            'history': []
        }
    return data[user_id]
@router.message(Command('start'))
async def start_command(message: Message):
    name = message.from_user.first_name
    user_id = message.from_user.id
    user_data = get_user(user_id)
    user_data['conversation_id'] = ''
    user_data['history'] = []
    await message.answer(f'👋 Добро пожаловать, {name}!\n\nЯ AI помощник.\nМожете задавать любые вопросы.\n\nДоступные команды\n/start -- запуск\n/help -- помощь\n/clear -- очистка истории\n/history -- история\n/stats - статистика\n/delete_last - удаление последних двух сообщений')
@router.message(Command('help'))
async def help_command(message:Message):
    await message.answer('Доступные команды\n/start -- запуск\n/help -- помощь\n/clear -- очистка истории\n/history -- история\n/stats - статистика\n/delete_last - удаление последних двух сообщений')
@router.message(Command('history'))
async def history_command(message:Message):
    user_id=message.from_user.id
    user_data=get_user(user_id)
    history=user_data['history']
    if not history:
        await message.answer('История пока пустая')
        return
    text='📚 История диалога\n\n'
    for i in range(0,len(history),2):
        user_msg=history[i]
        bot_msg=history[i+1] if i+1<len(history) else None
        time=user_msg.get('time','')
        if time:
            text+=f'🕒 {time}\n\n'
        text += f'👤 {user_msg["text"]}\n\n'
        if bot_msg:
            text+=f'🤖 {bot_msg["text"]}\n\n'
        text+='----------------------------\n\n'
    await message.answer(text)
@router.message(Command('clear'))
async def clear_command(message: Message):
    user_id = message.from_user.id
    user_data = get_user(user_id)
    user_data['conversation_id'] = ''
    user_data['history'] = []
    save_data(data)
    await message.answer('✅ История успешно очищена')
@router.message(Command('delete_last'))
async def delete_last(message:Message):
    user_id=message.from_user.id
    user_data=get_user(user_id)
    history=user_data['history']
    if len(history)<2:
        await message.answer('История пустая')
        return
    history.pop()
    history.pop()
    save_data(data)
    await message.answer('✅ Последний диалог удалён.')
@router.message(Command('stats'))
async def stats_command(message:Message):
    user_id=message.from_user.id
    user_data=get_user(user_id)
    history=user_data['history']
    name=message.from_user.first_name
    messages=0
    for i in history:
        if i['role']=='user':
            messages+=1
    await message.answer(f'📊 Статистика\n\n👤 Имя: {name}\n💬 Всего сообщений: {messages}\n📚 Всего сохранённых сообщений: {len(history)}\n🧠 История активна')
@router.message(F.text)
async def chat(message: Message):
    if not message.text.strip():
        await message.answer('Введите сообщение')
        return
    user_id = message.from_user.id
    user_data = get_user(user_id)
    question = message.text
    conversation_id = user_data['conversation_id']
    await bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
    result = send_message(question, user_id, conversation_id)
    if not result['success']:
        await message.answer(result['text'])
        return
    user_data['history'].append({
        'role':'user',
        'text':question,
        'time':datetime.now().strftime("%d.%m.%Y %H:%M")
    })
    user_data['history'].append({
        'role':'assistant',
        'text':result['text'],
        'time':datetime.now().strftime("%d.%m.%Y %H:%M")
    })
    if result['success']:
        user_data['conversation_id'] = result.get('conversation_id')
    save_data(data)
    await message.answer(result['text'])
async def main():
    dp.include_router(router)
    await dp.start_polling(bot)
if __name__=='__main__':
    asyncio.run(main())