import os
from os.path import exists
from loguru import logger

if not exists('../logs'):
    os.mkdir('../logs')

logger.add("logs/app.log",
           rotation="1 day",
           retention="7 days",
           compression="zip",
           level="DEBUG",
           format="{time} | {level} | {message}")
