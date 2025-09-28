from aiogram import Router, F
from aiogram.types import CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext

from motor.core import AgnosticBase as MDB
from keyboards.Inline.builders import build_inline

from States.state_order import OrderState


from find_mongodb import get_kb_menu, unique_dict


router = Router()

@router.callback_query(OrderState.order_name, F.data.startswith('pizza_'))
async def pizza_callback(callback: CallbackQuery, state: FSMContext, db: MDB):
    pizza_sizes = (await db.menu.find_one({'callback_name': 'pizza'})).get('products')
    key = None
    
    for k, v in pizza_sizes.items():
        if v.get('callback_product') == callback.data:
            key = k
            break
        
    if not key:
        await callback.answer('Неизвестная ошибка')
        return
        
    await state.update_data(order_name=key)
    await state.set_state(OrderState.price)
    
    sizes_list = [str(elem) for elem in pizza_sizes.get(key).get('sizes')]
    sizes_with_word = [f'S.{sizes_list[0]}', f'M.{sizes_list[1]}', f'L.{sizes_list[2]}']
    
    await callback.message.answer_photo(photo=FSInputFile(pizza_sizes.get(key)['path'].replace('\\', '/')), reply_markup=
                                        build_inline(
                                            name_button=sizes_list,
                                            name_callback=sizes_with_word,
                                            sizes=3,
                                        ))
    await callback.answer()
    

@router.callback_query(OrderState.price, F.data.startswith(('S.', 'M.', 'L.')))
async def sizes_callback(callback: CallbackQuery, state: FSMContext, db: MDB):
    get_button = await get_kb_menu(db=db)
    
    size_type, size_value = callback.data.split('.')
    await state.update_data(price=int(size_value))
    
    get_data = await state.get_data()
    await state.clear()
    await db.users.update_one(
        {'_id': callback.from_user.id},
        {'$push': {'basket': {f'{get_data.get("order_name")} {size_type}': int(size_value)}}}
    )
    
    await callback.answer(text='Успешно добавлено в корзину!', show_alert=True)
    
    await callback.message.delete()
    
    # 4. Отправляем ОДНО новое сообщение
    await callback.message.answer(
        'Товар добавлен в корзину.\nВыберите действие:',
        reply_markup=build_inline(
            name_button=get_button[0],
            name_callback=get_button[1],
            sizes=[1] * len(get_button[0]),
        )
    )
    
    # 5. Подтверждаем callback и очищаем состояние
    await callback.answer()
    await state.clear()