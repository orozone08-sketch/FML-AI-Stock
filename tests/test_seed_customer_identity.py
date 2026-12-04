from app.extensions import db
from app.models import Customer
from app.services.seed import seed_customers


def test_customer_seed_preserves_existing_normalized_names(app):
    customers = [
        Customer.query.filter_by(code=code).one() for code in ("CASH012", "BILL001")
    ]
    original_ids = [customer.id for customer in customers]
    for index, customer in enumerate(customers):
        customer.code = f"LIVE-{index}"
        customer.name = f"  {customer.name.upper()}  "
        customer.active = False
    db.session.commit()
    total = Customer.query.count()

    for _ in range(2):
        seed_customers()
        db.session.commit()

    assert Customer.query.count() == total
    for index, customer_id in enumerate(original_ids):
        customer = db.session.get(Customer, customer_id)
        assert customer.code == f"LIVE-{index}"
        assert customer.active is False
