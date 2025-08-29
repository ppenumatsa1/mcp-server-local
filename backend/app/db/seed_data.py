from backend.app.db.models import Customer, Order, get_session


def seed_initial_data():
    """Seed initial customers and orders for testing."""
    with get_session() as s:
        # Add new customers with all fields
        alice = Customer(
            name="Alice",
            email="alice@example.com",
            phone="1234567890",
            address="123 Main St",
            dob="1990-01-01",
            is_active=True,
        )
        bob = Customer(
            name="Bob",
            email="bob@example.com",
            phone="2345678901",
            address="456 Elm St",
            dob="1985-05-15",
            is_active=True,
        )
        carol = Customer(
            name="Carol",
            email="carol@example.com",
            phone="3456789012",
            address="789 Oak St",
            dob="1992-09-30",
            is_active=False,
        )
        dave = Customer(
            name="Dave",
            email="dave@example.com",
            phone="4567890123",
            address="321 Pine St",
            dob="1988-12-12",
            is_active=True,
        )
        eve = Customer(
            name="Eve",
            email="eve@example.com",
            phone="5678901234",
            address="654 Maple St",
            dob="1995-07-07",
            is_active=True,
        )
        s.add_all([alice, bob, carol, dave, eve])
        s.commit()
        s.refresh(alice)
        s.refresh(bob)
        s.refresh(carol)
        s.refresh(dave)
        s.refresh(eve)

        # create some orders with new fields
        orders = [
            Order(
                customer_id=alice.id,
                item="Laptop",
                amount=120.0,
                status="shipped",
                created_at="2025-08-01T10:00:00",
            ),
            Order(
                customer_id=bob.id,
                item="Book",
                amount=55.5,
                status="processing",
                created_at="2025-08-02T11:30:00",
            ),
            Order(
                customer_id=alice.id,
                item="Mouse",
                amount=30.25,
                status="delivered",
                created_at="2025-08-03T09:15:00",
            ),
            Order(
                customer_id=dave.id,
                item="Keyboard",
                amount=45.0,
                status="pending",
                created_at="2025-08-04T14:20:00",
            ),
            Order(
                customer_id=eve.id,
                item="Monitor",
                amount=200.0,
                status="shipped",
                created_at="2025-08-05T16:45:00",
            ),
            Order(
                customer_id=carol.id,
                item="Desk",
                amount=150.0,
                status="delivered",
                created_at="2025-08-06T12:00:00",
            ),
        ]
        s.add_all(orders)
        s.commit()
