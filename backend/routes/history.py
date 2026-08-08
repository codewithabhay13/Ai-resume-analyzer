from fastapi import APIRouter, HTTPException
from bson import ObjectId
from database import get_history_collection

router = APIRouter(prefix="/api", tags=["History"])

@router.get("/history")
async def get_all_history():
    """Retrieve list of all previous resume analyses."""
    history_col, is_mongo_connected, in_mem_store = get_history_collection()
    results = []

    if is_mongo_connected:
        try:
            cursor = history_col.find().sort("createdAt", -1)
            for doc in cursor:
                doc["id"] = str(doc["_id"])
                del doc["_id"]
                results.append(doc)
            return {"success": True, "data": results}
        except Exception as e:
            print("MongoDB fetch error:", e)

    # Fallback to in-memory store sorted descending
    sorted_mem = sorted(in_mem_store, key=lambda x: x.get("createdAt", ""), reverse=True)
    return {"success": True, "data": sorted_mem}


@router.get("/history/{item_id}")
async def get_history_by_id(item_id: str):
    """Retrieve full detail of a specific analysis record."""
    history_col, is_mongo_connected, in_mem_store = get_history_collection()

    if is_mongo_connected and not item_id.startswith("mem_"):
        try:
            doc = history_col.find_one({"_id": ObjectId(item_id)})
            if doc:
                doc["id"] = str(doc["_id"])
                del doc["_id"]
                return {"success": True, "data": doc}
        except Exception:
            pass

    # Check in-memory store
    for doc in in_mem_store:
        if doc.get("id") == item_id:
            return {"success": True, "data": doc}

    raise HTTPException(status_code=404, detail="Analysis record not found.")


@router.delete("/history/{item_id}")
async def delete_history_item(item_id: str):
    """Delete a specific analysis record."""
    history_col, is_mongo_connected, in_mem_store = get_history_collection()

    if is_mongo_connected and not item_id.startswith("mem_"):
        try:
            res = history_col.delete_one({"_id": ObjectId(item_id)})
            if res.deleted_count > 0:
                return {"success": True, "message": "Record deleted successfully."}
        except Exception:
            pass

    # Check in-memory store
    for i, doc in enumerate(in_mem_store):
        if doc.get("id") == item_id:
            in_mem_store.pop(i)
            return {"success": True, "message": "Record deleted successfully."}

    raise HTTPException(status_code=404, detail="Analysis record not found.")
