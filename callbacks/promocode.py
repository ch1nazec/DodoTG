from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, FSInputFile
from aiogram.fsm.context import FSMContext

from motor.core import AgnosticBase as MDB

from keyboards.Inline.builders import build_inline
from keyboards.Inline.Inlinekeyboard import back_account

from States.state_stock import PromocodeState


router = Router()


@router.callback_query(F.data == 'promocode_call')
async def promocode_callback(callback: CallbackQuery, state: FSMContext, db: MDB):
    get_user = await db.users.find_one({'_id': callback.from_user.id})
    
    if get_user.get('promocode_user'):
        await callback.message.edit_text('У вас уже есть промокод!', reply_markup=build_inline(name_button=['Назад', 'Сменить',], name_callback=['back_account', 'change_promocode']))
    else:
        await state.set_state(PromocodeState.promocode)
        await callback.message.edit_text('Введите промокод.')


@router.callback_query(F.data == 'change_promocode')
async def promocode_change_callback(callback: CallbackQuery, state: FSMContext, db: MDB):
    await callback.message.edit_text('Введите промокод.')
    
    await state.set_state(PromocodeState.promocode)


@router.message(PromocodeState.promocode)
async def promocode_input(message: Message, state: FSMContext, db: MDB):
    check_promocode = await db.stocks.find_one({'promocode': message.text})
    percent = check_promocode.get('percent')
    
    if percent:
        await db.users.update_one(
            {'_id': message.from_user.id},
            {'$set': {'promocode_user': percent}}
        )
        await message.answer(f'Ваш промокод {message.text} Успешно применён.', reply_markup=back_account)
    else:
        await message.answer('Промокод неверный.', reply_markup=back_account)
    await state.clear()
