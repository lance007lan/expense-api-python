import os

from pynamodb.attributes import UnicodeAttribute
from pynamodb.models import Model


class CategoryModel(Model):
    class Meta:
        table_name = os.environ.get("TABLE_NAME", "expense-api-table")
        region = os.environ.get("AWS_REGION", "us-east-1")
        billing_mode = "PAY_PER_REQUEST"

    pk = UnicodeAttribute(hash_key=True)
    sk = UnicodeAttribute(range_key=True)
    name = UnicodeAttribute()

    @classmethod
    def pk_for(cls, email: str) -> str:
        return f"ACCOUNT#{email}"

    @classmethod
    def sk_for(cls, name: str) -> str:
        return f"CATEGORY#{name}"
