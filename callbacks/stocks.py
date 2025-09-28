from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, FSInputFile
from aiogram.fsm.context import FSMContext

from motor.core import AgnosticBase as MDB

from keyboards.Inline.Inlinekeyboard import back_account
from keyboards.Reply.builders import reply_build

from States.state_stock import StockState

from find_mongodb import get_kb_menu


router = Router()


@router.callback_query(F.data == 'stock')
async def stock_callback(callback: CallbackQuery, state: FSMContext, db: MDB):
    get_data = await db.stocks.find().to_list(None)
    
    await callback.message.answer('Выберите акцию', reply_markup=reply_build(reply=[f"{elem['_id']}. {elem['name_stock']}" for elem in get_data]))
    await state.set_state(StockState.name_stock)
    
    await callback.answer()


@router.message(StockState.name_stock)
async def stock_message(message: Message, state: FSMContext, db: MDB):
    try:
        id, stock_name = message.text.split('. ')
        stock_db = await db.stocks.find_one({'_id': int(id)})
        
        await message.answer_video(
            video=FSInputFile(stock_db['path_media']),
            caption=(
            f'{stock_name}!\n\n'
            f'{stock_db["describe"]}\n'),
            reply_markup=back_account,
        )
        
        await state.clear()
    except BaseException as err:
        print(err)
        await message.answer('Укажите акцию из клавиатуры!')