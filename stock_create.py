import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def main():
    cluster = AsyncIOMotorClient(host='localhost', port=27017)
    db = cluster.stock  # 'menu' is your database
    collection = db.menu  # or specify a collection, e.g., db.menu_collection

    await collection.insert_many()
    await db.products.create_index("callback_product", unique=True)


asyncio.run(main())