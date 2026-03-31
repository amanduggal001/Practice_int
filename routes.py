from fastapi import APIRouter

router = APIRouter(prefix="/api/v1", tags=["items"])

# In-memory store for demo
items_db: list[dict] = []


@router.get("/items")
def get_items():
    return {"items": items_db, "count": len(items_db)}


@router.post("/items")
def create_item(name: str, description: str = ""):
    item = {"id": len(items_db) + 1, "name": name, "description": description}
    items_db.append(item)
    return {"message": "Item created", "item": item}


@router.get("/items/{item_id}")
def get_item(item_id: int):
    for item in items_db:
        if item["id"] == item_id:
            return item
    return {"error": "Item not found"}, 404
