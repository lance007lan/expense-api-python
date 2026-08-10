import uuid

from lambda_handler.models.expense import ExpenseModel


class ExpenseRepository:
    @staticmethod
    def create(email: str, amount: str, date: str, category: str, description: str | None) -> None:
        expense_id = str(uuid.uuid4())
        ExpenseModel(
            pk=ExpenseModel.pk_for(email),
            sk=ExpenseModel.sk_for(expense_id),
            amount=amount,
            date=date,
            category=category,
            description=description,
        ).save()
