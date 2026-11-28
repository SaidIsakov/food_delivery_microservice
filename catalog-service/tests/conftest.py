from httpx import AsyncClient, ASGITransport
from app.database import get_db
import pytest
from app.main import app
from app.config import settings
from sqlalchemy.ext.asyncio import create_async_engine
from app.models import Base, Product
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture(scope='session')
async def test_engine():
  """
    Создаем connect к db во время теста, а после сразу отключаем
  """
  assert settings.test_database_url is not None
  assert settings.test_database_url != settings.database_url

  engine = create_async_engine(settings.test_database_url)
  async with engine.begin() as database_connection:
    await database_connection.run_sync(Base.metadata.create_all)
  yield engine
  async with engine.begin() as database_connection:
    await database_connection.run_sync(Base.metadata.drop_all)
  await engine.dispose()


@pytest.fixture(scope='function')
async def db_session(test_engine):
  async with test_engine.connect() as connection:
    transaction = await connection.begin()
    session = AsyncSession(bind=connection, expire_on_commit=False, join_transaction_mode="create_savepoint")
    yield session
    await session.close()
    await transaction.rollback()


@pytest.fixture(scope='function')
async def client(db_session):
  async def override_get_db():
    yield db_session
  app.dependency_overrides[get_db] = override_get_db

  async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as cl:
    yield cl

  app.dependency_overrides.clear()

@pytest.fixture(scope='function')
def sample_product():
  return {
        "id": "123e4567-e89b-12d3-a456-426614174000",
        "name": "Test product",
        "category": "Test Category",
        "price": 500.0,
        "stock": 1
      }
