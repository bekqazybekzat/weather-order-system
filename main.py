from models import User, get_session
from service import create_order

session = get_session()

existing_user = session.query(User).filter_by(name="Bekzat").first()
if not existing_user:
    new_user = User(name="Bekzat", city="Almaty")
    session.add(new_user)
    session.commit()
    user_id = new_user.id
    print(f"Created user: {new_user.name} with ID: {user_id}")
else:
    user_id = existing_user.id
    print(f"Using existing user: {existing_user.name}")

try:
    print(f"Fetching weather and creating order for user ID {user_id}...")
    order = create_order(user_id, session=session)
    print(f"Order created: {order.product} at {order.created_at}")
except Exception as e:
    print(f"Error: {e}")