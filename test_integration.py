
import pytest
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Order
from service import create_order

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def sample_user(db_session):
    user = User(name="Alice", city="Almaty")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


class TestUserDatabase:

    def test_can_create_user(self, db_session):
        user = User(name="Bob", city="London")
        db_session.add(user)
        db_session.commit()

        fetched = db_session.get(User, user.id)
        assert fetched.name == "Bob"
        assert fetched.city == "London"

    def test_user_gets_an_id(self, db_session):
        user = User(name="Carol", city="Paris")
        db_session.add(user)
        db_session.commit()
        assert user.id is not None


class TestOrderDatabase:

    def test_can_create_order(self, db_session, sample_user):
        order = Order(user_id=sample_user.id, product="umbrella")
        db_session.add(order)
        db_session.commit()

        fetched = db_session.get(Order, order.id)
        assert fetched.product == "umbrella"
        assert fetched.user_id == sample_user.id

    def test_order_has_timestamp(self, db_session, sample_user):
        order = Order(user_id=sample_user.id, product="jacket")
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        assert order.created_at is not None

    def test_order_linked_to_user(self, db_session, sample_user):
        order = Order(user_id=sample_user.id, product="sunglasses")
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        assert order.user.name == "Alice"


class TestCreateOrderIntegration:

    @patch("service.get_weather")
    def test_order_is_saved_to_database(self, mock_weather, db_session, sample_user):
        mock_weather.return_value = {"condition": "rain", "temperature": 10.0}

        order = create_order(user_id=sample_user.id, session=db_session)

        assert order.id is not None
        assert order.product == "umbrella"

        fetched = db_session.get(Order, order.id)
        assert fetched.product == "umbrella"

    @patch("service.get_weather")
    def test_sunny_weather_saves_sunglasses(self, mock_weather, db_session, sample_user):
        mock_weather.return_value = {"condition": "sunny", "temperature": 28.0}

        order = create_order(user_id=sample_user.id, session=db_session)

        assert order.product == "sunglasses"

    @patch("service.get_weather")
    def test_two_orders_saved_for_same_user(self, mock_weather, db_session, sample_user):
        mock_weather.return_value = {"condition": "sunny", "temperature": 20.0}

        order1 = create_order(user_id=sample_user.id, session=db_session)
        order2 = create_order(user_id=sample_user.id, session=db_session)

        assert order1.id != order2.id
        all_orders = db_session.query(Order).filter_by(user_id=sample_user.id).all()
        assert len(all_orders) == 2

    def test_missing_user_raises_error(self, db_session):
        with pytest.raises(ValueError, match="not found"):
            create_order(user_id=9999, session=db_session)
