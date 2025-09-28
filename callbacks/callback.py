from aiogram import Router, F
from aiogram.types import CallbackQuery

from motor.core import AgnosticBase as MDB
from keyboards.Inline.builders import build_inline

router = Router()

@router.callback_query(F.data == 'account')
async def menu_callback(mess: CallbackQuery, db: MDB):
    users = await db.users.find_one(dict(_id=mess.from_user.id))
    
    await mess.message.edit_text(
        text=f"💪<b>Личный кабинет</b>💪\n"
             f"<b>Баланс</b> 💸: {users.get('balance')}\n"
             f'<b>День рождения</b> 🎂: {users.get('birth_date')}\n',
        reply_markup=build_inline(
            name_button=['Пополнить баланс💳', 'Back ➡'],
            name_callback=['top_balance', 'back_account']
        )
    )
    await mess.answer()