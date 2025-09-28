import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, PreCheckoutQuery
from aiogram.client.default import DefaultBotProperties

from motor.motor_asyncio import AsyncIOMotorClient
from motor.core import AgnosticBase as MDB

from handlerss import handlers
from callbacks import (callback,menu,
                       order_pizza,order_potato,
                       order_sous, basket,
                       stocks, promocode)

from States import balance_state
from middleware.check_birthday import BirthdayMiddleware


bot = Bot('8235584580:AAEgyG1hCmdn7j55kHD2o4kffe8UQ6FuKjc', default=DefaultBotProperties(parse_mode='HTML'))
dp = Dispatcher()

@dp.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)


@dp.message(F.successful_payment)
async def success_payment(message: Message, db: MDB):
    total_amount = int(message.successful_payment.total_amount / 100)
    
    await db.users.update_one(
        {'_id': message.from_user.id},
        {'$inc': {'balance': total_amount}},
        upsert=True  # если нужно создать документ, если его нет
    )
    
    await message.answer(f'Баланс пополнился на {total_amount} RUB.')


async def main():
    
    cluster = AsyncIOMotorClient(host='localhost', port=27017)
    db = cluster.tgusers
    
    dp.update.middleware(BirthdayMiddleware())
    
    routers = [
        callback,menu,
        order_pizza,order_potato,
        order_sous, basket,
        stocks, promocode
    ]
    
    for router in routers:
        router.router.message.middleware(BirthdayMiddleware())
    
    dp.include_routers(
        handlers.router,
        callback.router,
        balance_state.router,
        menu.router,
        order_pizza.router,
        order_potato.router,
        order_sous.router,
        basket.router,
        stocks.router,
        promocode.router,
    )
    
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot, db=db)


asyncio.run(main())