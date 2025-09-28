from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from motor.core import AgnosticBase as MDB

from keyboards.Inline.Inlinekeyboard import menu_inline


router = Router()


@router.message(Command('start'))
@router.callback_query(F.data == 'back_account')
async def start_mess(mess: Message | CallbackQuery, db: MDB):
    find_users = await db.users.find_one({'_id': mess.from_user.id})
    
    if not find_users:
        await db.users.insert_one(
            {
                '_id': mess.from_user.id,
                'balance': 0,
                'birth_date': None,
                'basket': [],
                'promocode_user': None,
            }
        )
    
    
    if isinstance(mess, Message):
        await mess.answer(f'<b>{mess.from_user.first_name}</b>, выбери кнопку', reply_markup=menu_inline)
    if isinstance(mess, CallbackQuery):
        if mess.message.video:
            await mess.message.delete()
            await mess.message.answer(f'<b>{mess.from_user.first_name}</b>, выбери кнопку', reply_markup=menu_inline)
        else:
            await mess.message.edit_text(f'<b>{mess.from_user.first_name}</b>, выбери кнопку', reply_markup=menu_inline)