from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton
)

back_menu = InlineKeyboardMarkup(inline_keyboard=
    [
        [
            InlineKeyboardButton(text='МЕНЮ', callback_data='menu')
        ]
    ]
)

back_account = InlineKeyboardMarkup(inline_keyboard=
    [
        [
            InlineKeyboardButton(text='НАЗАД', callback_data='back_account')
        ]
    ]
)


menu_inline = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text='Аккаунт💼', callback_data='account'), InlineKeyboardButton(text='Меню😋', callback_data='menu')],
        [InlineKeyboardButton(text='Акции🎁', callback_data='stock'), InlineKeyboardButton(text='О нас🤔', callback_data='about us')],
        [InlineKeyboardButton(text='Промокод', callback_data='promocode_call'),],
    ]
)