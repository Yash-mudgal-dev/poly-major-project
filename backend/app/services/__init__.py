from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional, List
import os

from app.models import User, Message, Group, Session as SessionModel, contacts
from app.schemas import UserCreate, UserUpdate, MessageCreate, GroupCreate, GroupUpdate
from app.encryption import get_encryption_service

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    """Service for user operations"""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def create_user(db: Session, user_create: UserCreate) -> User:
        """Create a new user"""
        # Check if user exists
        existing_user = db.query(User).filter(
            or_(User.email == user_create.email, User.username == user_create.username)
        ).first()
        
        if existing_user:
            raise ValueError("Email or username already registered")

        # Create user
        hashed_password = UserService.hash_password(user_create.password)
        db_user = User(
            username=user_create.username,
            email=user_create.email,
            password_hash=hashed_password,
            full_name=user_create.full_name
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> Optional[User]:
        """Get user by username"""
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def update_user(db: Session, user_id: int, user_update: UserUpdate) -> User:
        """Update user profile"""
        db_user = UserService.get_user_by_id(db, user_id)
        if not db_user:
            raise ValueError("User not found")

        update_data = user_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)

        db_user.updated_at = datetime.utcnow()
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def search_users(db: Session, query: str, limit: int = 20) -> List[User]:
        """Search users by username or email"""
        return db.query(User).filter(
            or_(
                User.username.ilike(f"%{query}%"),
                User.email.ilike(f"%{query}%"),
                User.full_name.ilike(f"%{query}%")
            )
        ).limit(limit).all()

    @staticmethod
    def add_contact(db: Session, user_id: int, contact_id: int) -> User:
        """Add a user as contact"""
        user = UserService.get_user_by_id(db, user_id)
        contact = UserService.get_user_by_id(db, contact_id)

        if not user or not contact:
            raise ValueError("User or contact not found")

        if contact not in user.contacts_list:
            user.contacts_list.append(contact)
            db.add(user)
            db.commit()
            db.refresh(user)

        return user

    @staticmethod
    def get_contacts(db: Session, user_id: int) -> List[User]:
        """Get user's contacts"""
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            raise ValueError("User not found")
        return user.contacts_list


class MessageService:
    """Service for message operations"""

    @staticmethod
    def send_message(db: Session, user_id: int, message_create: MessageCreate) -> Message:
        """Send a message"""
        # Encrypt message content
        encryption_service = get_encryption_service()
        encrypted_content = encryption_service.encrypt_message(message_create.content)

        # Create message
        db_message = Message(
            sender_id=user_id,
            receiver_id=message_create.receiver_id,
            group_id=message_create.group_id,
            content=encrypted_content,
            is_encrypted=True
        )
        db.add(db_message)
        db.commit()
        db.refresh(db_message)

        # Decrypt for response
        db_message.content = message_create.content  # Override with original content for API response
        return db_message

    @staticmethod
    def get_message(db: Session, message_id: int) -> Optional[Message]:
        """Get message by ID"""
        return db.query(Message).filter(Message.id == message_id).first()

    @staticmethod
    def get_conversation(
        db: Session, user_id: int, other_user_id: int, limit: int = 50, offset: int = 0
    ) -> List[Message]:
        """Get conversation between two users"""
        messages = db.query(Message).filter(
            and_(
                Message.group_id.is_(None),
                or_(
                    and_(Message.sender_id == user_id, Message.receiver_id == other_user_id),
                    and_(Message.sender_id == other_user_id, Message.receiver_id == user_id)
                )
            )
        ).order_by(Message.created_at.desc()).limit(limit).offset(offset).all()

        # Decrypt messages
        encryption_service = get_encryption_service()
        for msg in messages:
            if msg.is_encrypted:
                try:
                    msg.content = encryption_service.decrypt_message(msg.content)
                except Exception as e:
                    msg.content = "[Decryption Error]"

        return list(reversed(messages))  # Return in chronological order

    @staticmethod
    def mark_as_read(db: Session, message_id: int) -> Message:
        """Mark message as read"""
        message = MessageService.get_message(db, message_id)
        if message:
            message.is_read = True
            db.add(message)
            db.commit()
            db.refresh(message)
        return message

    @staticmethod
    def get_group_messages(
        db: Session, group_id: int, limit: int = 50, offset: int = 0
    ) -> List[Message]:
        """Get messages in a group"""
        messages = db.query(Message).filter(Message.group_id == group_id).order_by(
            Message.created_at.desc()
        ).limit(limit).offset(offset).all()

        # Decrypt messages
        encryption_service = get_encryption_service()
        for msg in messages:
            if msg.is_encrypted:
                try:
                    msg.content = encryption_service.decrypt_message(msg.content)
                except Exception as e:
                    msg.content = "[Decryption Error]"

        return list(reversed(messages))


class GroupService:
    """Service for group operations"""

    @staticmethod
    def create_group(db: Session, creator_id: int, group_create: GroupCreate) -> Group:
        """Create a new group"""
        creator = UserService.get_user_by_id(db, creator_id)
        if not creator:
            raise ValueError("Creator not found")

        db_group = Group(
            name=group_create.name,
            description=group_create.description,
            created_by=creator_id
        )
        db_group.members.append(creator)
        db.add(db_group)
        db.commit()
        db.refresh(db_group)
        return db_group

    @staticmethod
    def get_group(db: Session, group_id: int) -> Optional[Group]:
        """Get group by ID"""
        return db.query(Group).filter(Group.id == group_id).first()

    @staticmethod
    def add_member(db: Session, group_id: int, user_id: int) -> Group:
        """Add member to group"""
        group = GroupService.get_group(db, group_id)
        user = UserService.get_user_by_id(db, user_id)

        if not group or not user:
            raise ValueError("Group or user not found")

        if user not in group.members:
            group.members.append(user)
            db.add(group)
            db.commit()
            db.refresh(group)

        return group

    @staticmethod
    def get_user_groups(db: Session, user_id: int) -> List[Group]:
        """Get all groups user is member of"""
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            raise ValueError("User not found")
        return user.group_chats
