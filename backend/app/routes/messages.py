from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Message
from app.schemas import MessageCreate, MessageResponse
from app.services import MessageService, UserService
from app.auth import get_current_user
from app.encryption import get_encryption_service

router = APIRouter(prefix="/api/messages", tags=["messages"])


@router.post("/send", response_model=MessageResponse)
async def send_message(
    message: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a message to another user or group"""
    try:
        # Verify recipient exists if direct message
        if message.receiver_id:
            receiver = UserService.get_user_by_id(db, message.receiver_id)
            if not receiver:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Recipient not found"
                )

        # Send message
        db_message = MessageService.send_message(db, current_user.id, message)
        response = MessageResponse.from_orm(db_message)
        response.sender = current_user
        return response

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/conversation/{other_user_id}", response_model=list[MessageResponse])
async def get_conversation(
    other_user_id: int,
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get conversation with another user"""
    # Verify other user exists
    other_user = UserService.get_user_by_id(db, other_user_id)
    if not other_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    messages = MessageService.get_conversation(
        db, current_user.id, other_user_id, limit, offset
    )
    
    results = []
    for msg in messages:
        response = MessageResponse.from_orm(msg)
        response.sender = UserService.get_user_by_id(db, msg.sender_id)
        results.append(response)
    
    return results


@router.put("/{message_id}/read")
async def mark_as_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark message as read"""
    message = MessageService.get_message(db, message_id)
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )

    # Verify user is the recipient
    if message.receiver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to mark this message as read"
        )

    MessageService.mark_as_read(db, message_id)
    return {"message": "Message marked as read"}


@router.get("/{message_id}")
async def get_message(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific message"""
    message = MessageService.get_message(db, message_id)
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )

    # Verify user is sender or receiver
    if message.sender_id != current_user.id and message.receiver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this message"
        )

    # Decrypt message for response
    encryption_service = get_encryption_service()
    if message.is_encrypted:
        try:
            message.content = encryption_service.decrypt_message(message.content)
        except Exception:
            message.content = "[Decryption Error]"

    response = MessageResponse.from_orm(message)
    response.sender = UserService.get_user_by_id(db, message.sender_id)
    return response
