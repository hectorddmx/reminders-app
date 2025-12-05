from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..database import get_db
from ..models import Node
from ..schemas import NodeCreate, NodeResponse, NodeTreeResponse, NodeUpdate

router = APIRouter(prefix="/nodes", tags=["nodes"])


@router.post("/", response_model=NodeResponse, status_code=status.HTTP_201_CREATED)
async def create_node(node: NodeCreate, db: AsyncSession = Depends(get_db)):
    db_node = Node(**node.model_dump())
    db.add(db_node)
    await db.commit()
    await db.refresh(db_node)
    return db_node


@router.get("/", response_model=list[NodeResponse])
async def get_nodes(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Node))
    return result.scalars().all()


@router.get("/tree", response_model=list[NodeTreeResponse])
async def get_nodes_tree(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Node)
        .where(Node.parent_id.is_(None))
        .options(selectinload(Node.children, recursion_depth=10))
    )
    return result.scalars().all()


@router.get("/{node_id}", response_model=NodeResponse)
async def get_node(node_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    return node


@router.patch("/{node_id}", response_model=NodeResponse)
async def update_node(
    node_id: UUID, node_update: NodeUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")

    update_data = node_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(node, field, value)

    await db.commit()
    await db.refresh(node)
    return node


@router.delete("/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_node(node_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")

    await db.delete(node)
    await db.commit()
