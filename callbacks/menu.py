from collections import Counter
from pprint import pprint

from aiogram import Router, F
from aiogram.types import CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest

from motor.core import AgnosticBase as MDB

from keyboards.Inline.builders import build_inline
from keyboards.Inline.Inlinekeyboard import back_menu

from States.state_order import OrderState

from Filters.check_menu import CheckButton

from find_mongodb import get_kb_menu, create_from_kb, percent_change


router = Router()


@router.callback_query(F.data == 'menu')
@router.callback_query(F.data.in_(['unsuccesfull_basket', 'no_basket', 'back_basket']))
async def menu_callback(callback: CallbackQuery, db: MDB):
    get_button = await get_kb_menu(db=db)
    
    await callback.message.edit_text(f'Выберите одну из кнопок',
                                     reply_markup=
                                     build_inline(name_button=get_button[0],name_callback=get_button[1],
                                     sizes=[1] * len(get_button[0]) 
                                     ))
    await callback.answer()


@router.callback_query(CheckButton()) # Проверяет: нажал ли юзер на кнопку из коллбека menu_callback
async def button_callback(callback: CallbackQuery, state: FSMContext, db: MDB):
    find_choose = (await db.menu.find_one({'callback_name': callback.data})).get('products')
    get_keys = list(find_choose.keys())
    
    await callback.message.edit_text(
        text='Выберите из списка',
        reply_markup=build_inline(
            name_button=get_keys,
            name_callback=[find_choose[key]['callback_product'] for key in get_keys],
            sizes=[1] * len(get_keys)
        )
    )
    await state.set_state(OrderState.order_name)
    await callback.answer()


@router.callback_query(F.data == 'korzina')
async def korzina_callback(callback: CallbackQuery, db: MDB):
    get_korzina = await db.users.find_one({'_id': callback.from_user.id},)
    basket = get_korzina.get('basket')
    percent = get_korzina.get('promocode_user')
    
    string_result = create_from_kb(basket)
    
    total = sum(int(elem.split(' ')[-1]) for elem in string_result)
    
    inline_kb = build_inline(name_button=['Оплатить', 'Убрать', 'НАЗАД'],name_callback=['pay_basket', 'clear_basket', 'back_basket'])
    
    
    if not string_result:
        await callback.message.edit_text('Ваша корзина пуста.', reply_markup=back_menu)
    else:
        if percent:
            result_product = f'''
            {'\n'.join(string_result)}
Итог: <del>{total}</del> RUB 💵
Со скидкой: <b>{await percent_change(callback, total, db, percent)}</b> 🤑
            '''
            await callback.message.edit_text(result_product, reply_markup=inline_kb)
        else:
            await callback.message.edit_text("\n".join(string_result) + f'\nИтог: {total} RUB 💵',
                                            reply_markup=
                                            build_inline(
                                                name_button=['Оплатить', 'Убрать', 'НАЗАД'],
                                                name_callback=['pay_basket', 'clear_basket', 'back_basket']
                                            ),
                                            parse_mode='HTML')
    await callback.answer()