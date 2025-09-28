from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext

from motor.core import AgnosticBase as MDB

from keyboards.Inline.builders import build_inline
from keyboards.Inline.Inlinekeyboard import back_menu
from keyboards.Reply.builders import reply_build
from keyboards.Reply.Replykeyboard import rmk

from States.state_order import DeleteBacketState

from Filters.digit_filter import IsDigit

from find_mongodb import get_balance_basket, create_from_kb, remove_product_async, percent_change


router = Router()

@router.callback_query(F.data == 'pay_basket')
async def pay_basket(callback: CallbackQuery, db: MDB):
    
    get_korzina = await db.users.find_one({'_id': callback.from_user.id},)
    
    percent = get_korzina.get('promocode_user')
    balance = get_korzina.get('balance')
    basket = get_korzina.get('basket')
    
    pay_total = sum(int(v) for elem in basket for v in elem.values())
    pay_total = await percent_change(callback, pay_total, db)
    
    
    if balance >= pay_total:
        await callback.message.answer(f'Ваш баланс: {balance} RUB.\nВы уверены, что хотите оплатить {pay_total} RUB?',
                                      reply_markup=build_inline(
                                          name_button=['Да', 'Нет'],
                                          name_callback=['yes_basket', 'no_basket']
                                      ))
    else:
        await callback.message.edit_text(
            f'У вас баланс {balance}\n'
            f'Корзина стоит {pay_total}\n'
            'Недостаточно средств!',
            reply_markup=build_inline
            (   name_button=['Вернуть в меню'],
                name_callback=['unsuccesfull_basket'])
        )
    await callback.answer()


@router.callback_query(F.data == 'yes_basket')
async def pay_callback(callback: CallbackQuery, db: MDB):
    balance, basket = await get_balance_basket(callback=callback, db=db)
    pay_total = sum(int(v) for elem in basket for v in elem.values())
    pay_total = await percent_change(callback, pay_total, db)
    
    await db.users.update_one(
        {'_id': callback.from_user.id},
        {
            '$inc': {'balance': -pay_total},
            '$set': {'basket': [], 'promocode_user': None},
        },
    )
    await callback.message.edit_text('Ожидайте доставку', reply_markup=back_menu)
    await callback.answer()



@router.callback_query(F.data == 'clear_basket')
async def delete_callback(callback: CallbackQuery, state: FSMContext, db: MDB):
    balance, basket = await get_balance_basket(callback=callback, db=db)
    
    if len(basket) == 1:
        await db.users.update_one(
        {'_id': callback.from_user.id},
        {
            '$set': {'basket': []},},)
        await callback.message.edit_text('Успешно удалено!', reply_markup=build_inline(name_button=['МЕНЮ'], name_callback=['menu']))
    else:
        list_products = [elem.split(': ')[0] for elem in create_from_kb(basket)]
        await callback.message.delete()
        await state.set_state(DeleteBacketState.order_name)
        await callback.message.answer('Выберите продукт ниже поля ввода.', reply_markup=reply_build(reply=list_products))

    await callback.answer()


@router.message(DeleteBacketState.order_name)
async def score_products(message: Message, state: FSMContext, db: MDB):
    message_text = message.text
    try:
        score = int(message_text.split()[-2])
    except:
        await remove_product_async(collection=db.users, user_id=message.from_user.id, product_name=message_text)
        await state.clear()
        await message.answer('Удалено!', reply_markup=build_inline(name_button=['МЕНЮ'], name_callback=['menu']))
        return
        
    await state.update_data(order_name=message_text)
    await state.update_data(order_score=score)
    
    await state.set_state(DeleteBacketState.score)
    
    await message.answer('Сколько нужно убрать?', reply_markup=rmk)


@router.message(DeleteBacketState.score, IsDigit())
async def get_score(message: Message, state: FSMContext, db: MDB):
    try:
        get_basket = (await get_balance_basket(message, db))[-1]
        number = int(message.text)
        
        data_get = await state.get_data()
        product = data_get.get('order_name')[:-6]
        score_product = int(data_get.get('order_name').split()[-2])
        
        await state.clear()
        
        # Проверка диапазона
        if number <= 0 or number > score_product:
            await message.answer('Число выходит за границы разумного.')
            return
        
        # Фильтруем корзину
        update_product = []
        removed_count = 0
        
        for item in get_basket:
            item_name = list(item.keys())[0]
            # Если это нужный товар и еще не удалили достаточно
            if product.lower() == item_name.lower() and removed_count < number:
                removed_count += 1
            else:
                update_product.append(item)
        
        # Обновляем в базе
        await db.users.update_one(
            {'_id': message.from_user.id},
            {'$set': {'basket': update_product}}
        )
        
        await message.answer(f'Удалено {removed_count} порций!', reply_markup=build_inline(name_button=['МЕНЮ'], name_callback=['menu']))
        
    except Exception as e:
        print(f"Ошибка: {e}")
        await message.answer('Произошла ошибка!')