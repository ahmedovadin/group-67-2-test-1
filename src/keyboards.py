from aiogram.types import (InlineKeyboardMarkup,
                           InlineKeyboardButton
                           )

keyboard_sign_up_inline = InlineKeyboardMarkup(
    inline_keyboard = [
            [InlineKeyboardButton(text='Зарегистрироваться', callback_data='sign_up')],
    ]
)

keyboard_sign_up_end_options = InlineKeyboardMarkup(
    inline_keyboard = [
        [InlineKeyboardButton(text='Подтвердить', callback_data='confirm_sign_up')],
        [InlineKeyboardButton(text='Начать заново', callback_data='restart_sign_up')],
    ]
)