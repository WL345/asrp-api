from fastapi import FastAPI, Form, Query, HTTPException
from fastapi.responses import JSONResponse, FileResponse
import json, sqlite3

app = FastAPI()
DATA_FILE = "data.db"
CORRECT_API_KEY = "SecurePassword"

@app.get("/")
def default():
    return JSONResponse(content={"message": "Success!"})

@app.post("/")
def default_(USERNAME: str = Query(...)):
    return JSONResponse(content={"message": "Posted!", "input": USERNAME})

@app.get("/ia-logs")
def get_data(USERNAME: str = Query(...), TYPE: str = Query(...)):
    try:
        conn = sqlite3.connect(DATA_FILE)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT * FROM entries WHERE USERNAME = ? AND TYPE = ?
        ''', (USERNAME, TYPE))

        rows = cursor.fetchall()
        conn.close()

        if rows:
            return rows, {"message": "Success!"}, {"Length": len(rows)}
        else:
            return JSONResponse(content={"message": "No matching entries found"}, status_code=404)

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.post("/ia-logs")
def post_data(
        USERNAME: str = Form(...),
        TYPE: str = Form(...),
        CREATION_DATE: str = Form(...),
        END_DATE: str = Form(...),
        REASON: str = Form(...),
        CREATED_BY: str = Form(...),
        STRIKE_NUM: str = Form(...)
):
    try:
        conn = sqlite3.connect(DATA_FILE)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO entries (USERNAME, TYPE, CREATION_DATE, END_DATE, REASON, CREATED_BY, STRIKE_NUM)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (USERNAME, TYPE, CREATION_DATE, END_DATE, REASON, CREATED_BY, STRIKE_NUM))

        conn.commit()
        conn.close()

        return JSONResponse(content={"message": "Data added successfully"})

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


########## ************ ########## ************ ########## ************ ########## ************ ########## ************ ########## ************
#                                                          API KEY REQUIRED                                                                   #
########## ************ ########## ************ ########## ************ ########## ************ ########## ************ ########## ************


@app.get("/delete-all")
def delete_all_data(api_key: str = Query(...)):
    if api_key != "qwe1234":
        raise HTTPException(status_code=403, detail="Invalid API key")

    try:
        conn = sqlite3.connect("data.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM entries")
        conn.commit()
        conn.close()
        return {"message": "All entries deleted successfully."}
    except Exception as e:
        return {"error": str(e)}


@app.get("/download")
def download(api_key: str = Query(...)):

    if api_key != CORRECT_API_KEY:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid API Key")

    return FileResponse(
        path="data.db",
        media_type='application/octet-stream',
        filename="data.db"
    )


@app.get("/view-all")
def view_all_entries(api_key: str = Query(...)):
    if api_key != CORRECT_API_KEY:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid API Key")

    try:
        # Connect to the database
        conn = sqlite3.connect(DATA_FILE)
        cursor = conn.cursor()

        # Execute a query to retrieve all rows
        cursor.execute('SELECT * FROM entries')
        rows = cursor.fetchall()
        conn.close()

        # If there are entries, return them; otherwise, return a message
        if rows:
            return JSONResponse(content={"entries": rows})
        else:
            return JSONResponse(content={"message": "No entries found"}, status_code=404)

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.get("/setup")
def setup(api_key: str = Query(...)):
    if api_key != CORRECT_API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")

    conn = sqlite3.connect(DATA_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS entries (
            USERNAME TEXT,
            TYPE TEXT,
            CREATION_DATE TEXT,
            END_DATE TEXT,
            REASON TEXT,
            CREATED_BY TEXT,
            STRIKE_NUM TEXT
        )
    ''')
    conn.commit()


    try:
        with open("saved_logs.txt", "r") as f:
            data = json.load(f)

        for row in data.get("entries", []):
            if len(row) == 7:
                cursor.execute('''
                    INSERT INTO entries (USERNAME, TYPE, CREATION_DATE, END_DATE, REASON, CREATED_BY, STRIKE_NUM)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', tuple(row))


        conn.commit()
        conn.close()
        return JSONResponse(content={"message": "Database initialized and data imported.", "data": data})
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=f"Error loading data: {str(e)}")
