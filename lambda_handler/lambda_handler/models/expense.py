import os

from pynamodb.attributes import UnicodeAttribute
from pynamodb.models import Model


class ExpenseModel(Model):
    class Meta:
        table_name = os.environ.get("TABLE_NAME", "expense-api-table")
        region = os.environ.get("AWS_REGION", "us-east-1")
        billing_mode = "PAY_PER_REQUEST"

    pk = UnicodeAttribute(hash_key=True)
    sk = UnicodeAttribute(range_key=True)
    # Stored as a string (not NumberAttribute) to preserve exact decimal
    # precision for money - PynamoDB's NumberAttribute round-trips through
    # float/JSON and can't serialize Decimal directly.
    amount = UnicodeAttribute()
    date = UnicodeAttribute()
    category = UnicodeAttribute()
    description = UnicodeAttribute(null=True)

    @classmethod
    def pk_for(cls, email: str) -> str:
        return f"ACCOUNT#{email}"

    @classmethod
    def sk_for(cls, expense_id: str) -> str:
        return f"EXPENSE#{expense_id}"
