from aiogram.filters import BaseFilter, CommandObject
from aiogram.types import Message

from decimal import Decimal


class IsDigit(BaseFilter):
    
    async def __call__(self, message: Message) -> bool:
        arg = message.text
        
        try:
            int(arg)
            return True
        except:
            return False