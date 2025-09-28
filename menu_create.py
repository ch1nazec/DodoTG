import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, date, timedelta

async def main():
    cluster = AsyncIOMotorClient(host='localhost', port=27017)
    db = cluster.tgusers  # 'menu' is your database
    collection = db.stocks  # or specify a collection, e.g., db.menu_collection

    await collection.insert_many([
        {
            '_id': 1,
            'name_stock': 'Скидка 15%',
            'range_date': {
                    '$gte': datetime(2025, 8, 21),
                    '$lte': datetime(2025, 10, 31)
                    },
            'describe': 'Только при промокоде HALLOWEEN до 31 октября! Скидка 15% на общую корзину!! Успей заказать!',
            'path_media': 'video/1.mp4',
            'percent': 15,
            'promocode': 'HALLOWEEN',
        },
        {
            '_id': 2,
            'name_stock': 'Скидка 20%',
            'range_date': {
                    '$gte': datetime(2025, 8, 21),
                    '$lte': datetime(2025, 10, 31)
                    },
            'describe': 'Только при промокоде 1NOV до 1 ноября! Скидка 20% на общую корзину!! Успей заказать!',
            'path_media': 'video/2.mp4',
            'percent': 20,
            'promocode': '1NOV',
        }
    ])


asyncio.run(main())