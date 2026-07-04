from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup

from src.keyboards import keyboard_sign_up_inline, keyboard_sign_up_end_options
from src.questions import QUESTIONS

router = Router()

users_data = {}

class SignUp(StatesGroup):
    waiting_answer = State()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f'Привет {message.from_user.first_name}! Я твой бот.\n'
        'Зарегистрируйтесь',
        reply_markup=keyboard_sign_up_inline
    )
    print(f"Пользователь {message.from_user.full_name} отправил {message.text} в {message.date}")

@router.message(Command('help'))
async def cmd_help(message: Message):
    await message.answer(
        '/start - приветствие\n'
        '/profile - ваши данные\n'
        '/help - список команд'
    )

@router.message(Command('profile'))
async def cmd_profile(message: Message, state: FSMContext):
    user_external_id = message.from_user.id
    if user_external_id not in users_data:
        await message.answer(f"Вы не зарегистрированы, пройдите регистрацию", reply_markup=keyboard_sign_up_inline)
    else:

        user = users_data[user_external_id]
        await message.answer(f"Ваши данные: Имя - {user['name']} Возраст - {user['age']}")

@router.callback_query(F.data == "sign_up")
async def sign_up(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(index=0, user_external_id=callback.from_user.id, user_name='', user_age='')
    await state.set_state(SignUp.waiting_answer)
    await callback.message.answer(QUESTIONS[0]['q'])

@router.message(SignUp.waiting_answer)
async def handle_answer(message: Message, state: FSMContext):
    data = await state.get_data()
    index = data["index"]

    value = message.text
    if QUESTIONS[index]['format'] == 'int':
        try:
            value = int(message.text)
        except ValueError:
            await message.answer(f"Введите заново, {QUESTIONS[index]['q']}")
            return

    key = QUESTIONS[index]['key']
    index += 1

    await state.update_data(index=index, **{key: value})
    if index < len(QUESTIONS):
        await message.answer(QUESTIONS[index]['q'])
    else:
        data = await state.get_data()
        user_name = data["user_name"]
        user_age = data["user_age"]

        await message.answer(f"Ваши данные: Имя - {user_name} Возраст - {user_age}",
                             reply_markup=keyboard_sign_up_end_options)


@router.callback_query(F.data == "confirm_sign_up")
async def confirm_sign_up(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    user_external_id = data["user_external_id"]
    user_name = data["user_name"]
    user_age = data["user_age"]

    users_data[user_external_id] = { 'name': user_name, 'age': user_age }

    await state.clear()
    await callback.message.answer('Регистрация завершена')

@router.callback_query(F.data == "restart_sign_up")
async def restart_sign_up(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(index=0, user_external_id=callback.from_user.id, user_name='', user_age='')
    await state.set_state(SignUp.waiting_answer)
    await callback.message.answer(f"Начинаем регистрацию заново, {QUESTIONS[0]['q']}")