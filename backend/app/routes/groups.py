from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import GroupCreate, GroupResponse, GroupDetailResponse, GroupUpdate, MessageResponse
from app.services import GroupService, MessageService, UserService
from app.auth import get_current_user
from app.encryption import get_encryption_service

router = APIRouter(prefix="/api/groups", tags=["groups"])


@router.post("", response_model=GroupResponse)
async def create_group(
    group: GroupCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new group"""
    try:
        new_group = GroupService.create_group(db, current_user.id, group)
        members = [
            {"id": m.id, "username": m.username, "email": m.email, "full_name": m.full_name}
            for m in new_group.members
        ]
        return GroupResponse(
            id=new_group.id,
            name=new_group.name,
            description=new_group.description,
            created_by=new_group.created_by,
            created_at=new_group.created_at,
            members=members
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{group_id}", response_model=GroupDetailResponse)
async def get_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get group details"""
    group = GroupService.get_group(db, group_id)
    
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Check if user is member
    if current_user not in group.members:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this group"
        )

    # Get group messages
    messages = MessageService.get_group_messages(db, group_id, limit=50, offset=0)
    msg_responses = []
    for msg in messages:
        msg_response = MessageResponse.from_orm(msg)
        msg_response.sender = UserService.get_user_by_id(db, msg.sender_id)
        msg_responses.append(msg_response)

    members = [
        {
            "id": m.id,
            "username": m.username,
            "email": m.email,
            "full_name": m.full_name,
            "profile_picture": m.profile_picture,
            "status": m.status
        }
        for m in group.members
    ]

    return GroupDetailResponse(
        id=group.id,
        name=group.name,
        description=group.description,
        created_by=group.created_by,
        group_picture=group.group_picture,
        created_at=group.created_at,
        members=members,
        messages=msg_responses
    )


@router.get("", response_model=list[GroupResponse])
async def get_user_groups(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all groups user is member of"""
    try:
        groups = GroupService.get_user_groups(db, current_user.id)
        results = []
        for group in groups:
            members = [
                {
                    "id": m.id,
                    "username": m.username,
                    "email": m.email,
                    "full_name": m.full_name
                }
                for m in group.members
            ]
            results.append(GroupResponse(
                id=group.id,
                name=group.name,
                description=group.description,
                created_by=group.created_by,
                created_at=group.created_at,
                members=members
            ))
        return results
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{group_id}/members/{user_id}")
async def add_member(
    group_id: int,
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add member to group"""
    try:
        group = GroupService.get_group(db, group_id)
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )

        # Verify current user is member
        if current_user not in group.members:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not a member of this group"
            )

        updated_group = GroupService.add_member(db, group_id, user_id)
        return {"message": "Member added successfully"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
