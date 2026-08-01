import os
from functools import lru_cache

import boto3


@lru_cache(maxsize=1)
def get_table():
    return boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
