from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from ..database import get_db
from ..models import Todo, User
from ..schemas import TodoCreate, TodoUpdate, TodoOut, TodoListOut, SortField, SortOrder
from ..deps import get_current_user

router = APIRouter(prefix="/todos", tags=["todos"])


@router.post("", response_model=TodoOut)
def create_todo(
    payload: TodoCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    todo = Todo(
        title=payload.title,
        description=payload.description,
        owner_id=user.id,
    )
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@router.get("", response_model=TodoListOut)
def list_todos(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    q: str | None = Query(default=None, description="Search in title/description"),
    is_done: bool | None = Query(default=None),
    sort_by: SortField = Query("created_at"),
    sort_order: SortOrder = Query("desc"),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = db.query(Todo).filter(Todo.owner_id == user.id)

    if q:
        query = query.filter(or_(Todo.title.ilike(f"%{q}%"), Todo.description.ilike(f"%{q}%")))

    if is_done is not None:
        query = query.filter(Todo.is_done == is_done)

    total = query.count()

    sort_col = getattr(Todo, sort_by)
    sort_col = sort_col.desc() if sort_order == "desc" else sort_col.asc()
    query = query.order_by(sort_col)

    items = query.offset((page - 1) * limit).limit(limit).all()

    return {"data": items, "page": page, "limit": limit, "total": total}


@router.get("/{todo_id}", response_model=TodoOut)
def get_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    if todo.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return todo


@router.put("/{todo_id}", response_model=TodoOut)
def update_todo(
    todo_id: int,
    payload: TodoUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    if todo.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if payload.title is not None:
        todo.title = payload.title
    if payload.description is not None:
        todo.description = payload.description
    if payload.is_done is not None:
        todo.is_done = payload.is_done

    db.commit()
    db.refresh(todo)
    return todo


@router.delete("/{todo_id}", status_code=204)
def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    if todo.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    db.delete(todo)
    db.commit()
    return None
