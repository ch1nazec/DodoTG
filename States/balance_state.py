from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, LabeledPrice
from aiogram import Router, F

from apitoken import PAYMENT_TOKEN

from States.state_classes import PaymentBalance

from Filters.digit_filter import IsDigit

router = Router()


@router.callback_query(F.data == 'top_balance')
async def balance_callback(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text('Введите нужную сумму')
    await callback.answer()
    
    await state.set_state(PaymentBalance.summa)


@router.message(PaymentBalance.summa, IsDigit())
async def state_balance(mess: Message, state: FSMContext):
    await state.update_data(summa=int(mess.text))
    balance_sum = await state.get_data()
    balance_sum = balance_sum.get('summa')
    
    await state.clear()
    
    prices = [LabeledPrice(label='RUB', amount=balance_sum * 100)] # считает в копейках, поэтому умножаем на 100 для понятной читаемости.
    await mess.answer_invoice(
        title='Пополнение баланса',
        description=f'Пополнить на аккаунт {mess.from_user.first_name} сумму {balance_sum} руб.',
        payload='order_payload',
        provider_token=PAYMENT_TOKEN,
        currency='RUB',
        prices=prices,
        start_parameter='pay_order'
    )


@router.message(PaymentBalance.summa, ~IsDigit())
async def state_incorrect(mess: Message, state: FSMContext):
    await mess.answer(f'Неккоректное число. Введи ещё раз.')