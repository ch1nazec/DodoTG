from aiogram import Router, F
from aiogram.types import CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest

from motor.core import AgnosticBase as MDB
from keyboards.Inline.builders import build_inline

from States.state_order import OrderState

from Filters.check_menu import CheckButton

from find_mongodb import get_kb_menu


router = Router()


@router.callback_query(OrderState.order_name, F.data.startswith('potato_'))
async def potato_callback(callback: CallbackQuery, state: FSMContext, db: MDB):
    get_button = await get_kb_menu(db=db)
    zakiski = (await db.menu.find_one({'callback_name': 'zakuski'})).get('products')
    key = None
    
    for k, v in zakiski.items():
        if v.get('callback_product') == callback.data:
            key = k
            break
    
    if not key:
        await callback.answer('Неизвестная ошибка')
        return
    
    price = zakiski.get(key).get('price')
    
    await state.update_data(order_name=key)
    await state.update_data(price=price)
    
    get_data = await state.get_data()
    await state.clear()
    
    await db.users.update_one(
        {'_id': callback.from_user.id},
        {'$push': {'basket': {f'{get_data.get("order_name")}': get_data.get('price')}}}
    )
    
    await callback.message.delete()
    
    # 4. Отправляем ОДНО новое сообщение
    await callback.message.answer(
        'Товар добавлен в корзину.\nВыберите действие:',
        reply_markup=build_inline(
            name_button=get_button[0],
            name_callback=get_button[1],
            sizes=[1] * len(get_button[0])
        )
    )
    
    # 5. Подтверждаем callback и очищаем состояние
    await callback.answer('Товар успешно добавлен', show_alert=True)
    