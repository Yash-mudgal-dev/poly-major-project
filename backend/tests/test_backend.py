import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.models import Base, User
from app.services import UserService
from app.schemas import UserCreate
from app.encryption import EncryptionService

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


@pytest.fixture
def db():
    """Create a test database session"""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


class TestUserService:
    """Test UserService"""

    def test_create_user(self, db: Session):
        """Test user creation"""
        user_data = UserCreate(
            username="testuser",
            email="test@example.com",
            ******,
            full_name="Test User"
        )

        user = UserService.create_user(db, user_data)

        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.full_name == "Test User"

    def test_create_duplicate_user(self, db: Session):
        """Test creating duplicate user raises error"""
        user_data = UserCreate(
            username="testuser",
            email="test@example.com",
            ******
        )

        UserService.create_user(db, user_data)

        with pytest.raises(ValueError):
            UserService.create_user(db, user_data)

    def test_get_user_by_email(self, db: Session):
        """Test get user by email"""
        user_data = UserCreate(
            username="testuser",
            email="test@example.com",
            ******
        )

        created_user = UserService.create_user(db, user_data)
        found_user = UserService.get_user_by_email(db, "test@example.com")

        assert found_user.id == created_user.id

    def test_verify_password(self):
        """Test password verification"""
        password = "testpassword"
        hashed = UserService.hash_password(password)

        assert UserService.verify_password(password, hashed)
        assert not UserService.verify_password("wrongpassword", hashed)


class TestEncryption:
    """Test encryption service"""

    def test_encrypt_decrypt(self):
        """Test message encryption and decryption"""
        service = EncryptionService("test-key")

        message = "Hello, World!"
        encrypted = service.encrypt_message(message)
        decrypted = service.decrypt_message(encrypted)

        assert decrypted == message

    def test_encrypt_decrypt_empty_string(self):
        """Test encryption of empty string"""
        service = EncryptionService("test-key")

        message = ""
        encrypted = service.encrypt_message(message)
        decrypted = service.decrypt_message(encrypted)

        assert decrypted == message

    def test_encrypt_long_message(self):
        """Test encryption of long message"""
        service = EncryptionService("test-key")

        message = "A" * 10000
        encrypted = service.encrypt_message(message)
        decrypted = service.decrypt_message(encrypted)

        assert decrypted == message

    def test_decrypt_invalid_data(self):
        """Test decryption with invalid data"""
        service = EncryptionService("test-key")

        with pytest.raises(Exception):
            service.decrypt_message("invalid-data")
