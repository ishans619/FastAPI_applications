from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
import sqlite3 
from typing import List

app = FastAPI()




#for echo payload
class EchoPayload(BaseModel):
    message: str




#for crud operations
class ItemCreate(BaseModel):
    name : str
    description : str | None = None

class Item(BaseModel):
    id : int
    name : str
    description : str | None = None




#db name
DB_NAME = "items.db"




#setting up db connection
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT
        )
        """
    )

    conn.commit()
    conn.close()

init_db()




#echo and health endpoints
@app.get("/")
def read_root():
    return {"message" : "FastAPI + SQLite items API is running"}

@app.post("/echo")
def echo(payload: EchoPayload):
    return {"echo" : payload.message}




#crud operation endpoints--->>>

#create item
@app.post("/items", response_model = Item)
def create_item(item: ItemCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO items (name, description) VALUES (?, ?)",
        (item.name, item.description),
    )

    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return Item(id = new_id, name = item.name, description = item.description)


#get all items
@app.get("/items", response_model = List[Item])
def list_items():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, description FROM items")
    rows = cursor.fetchall()
    conn.close()

    items = [
        Item(id = row["id"], name = row["name"], description = row["description"])
        for row in rows
    ]

    return items

#get single item
@app.get("/items/{item_id}", response_model = Item)
def get_item(item_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, description FROM items WHERE id = ?",
        (item_id,),
    )

    row = cursor.fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code = 404, detail = "Item not found")
    
    return Item(id = row["id"], name = row["name"], description= row["description"])


#update item
@app.put("/items/{item_id}", response_model = Item)
def update_item(item_id: int, item: ItemCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE items SET name = ?, description = ? WHERE id = ?",
        (item.name, item.description, item_id),
    )

    conn.commit()
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code = 404, detail = "Item not found")
    
    cursor.execute(
        "SELECT id, name, description FROM items WHERE id = ?",
        (item_id,),
    )

    row = cursor.fetchone()
    conn.close()

    return Item(id = row["id"], name = row["name"], description= row["description"])


#delete item
@app.delete("/items/{items_id}", status_code = status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM items WHERE id = ?",
        (item_id,),
    )

    conn.commit()
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code = 404, detail = "Item not found")
    
    conn.close()
    return


