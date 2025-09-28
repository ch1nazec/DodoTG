from aiogram.fsm.state import State, StatesGroup


class PaymentBalance(StatesGroup):
    summa = State()