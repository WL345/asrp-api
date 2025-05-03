from fastapi import FastAPI, Form, Query, Body, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional
import json, sqlite3

app = FastAPI()
IA_DATA_FILE = "ia_data.db"
TRAINING_DATA_FILE = "training_data.db"
CORRECT_API_KEY = "SecurePassword"

@app.get("/")
def default():
    return JSONResponse(content={"message": "Success!"})

### *** ### *** ### *** ### ***

@app.get("/ia-logs")
def get_ia_data(USERNAME: str = Query(...), TYPE: str = Query(...)):
    try:
        conn = sqlite3.connect(IA_DATA_FILE)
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
def post_ia_data(
        USERNAME: str = Body(...),
        TYPE: str = Body(...),
        CREATION_DATE: str = Body(...),
        END_DATE: str = Body(...),
        REASON: str = Body(...),
        CREATED_BY: str = Body(...),
        STRIKE_NUM: int = Body(...)
):
    try:
        conn = sqlite3.connect(IA_DATA_FILE)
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

### *** ### *** ### *** ### ***

@app.get("/training-logs")
def get_tm_data(USERNAME: str = Query(...)):
    try:
        conn = sqlite3.connect(TRAINING_DATA_FILE)
        cursor = conn.cursor()

        cursor.execute('''
                SELECT * FROM entries WHERE USERNAME = ?
            ''', (USERNAME,))
        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                "USERNAME": row[0],
                "HAS_TICKET_TM": row[1],
                "HAS_FAILED_TM": row[2],
                "HAS_TICKET_TDM": row[3],
                "HAS_FAILED_TDM": row[4]
            }
        else:
            return {
                "USERNAME": USERNAME,
                "HAS_TICKET_TM": False,
                "HAS_FAILED_TM": False,
                "HAS_TICKET_TDM": False,
                "HAS_FAILED_TDM": False
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@app.post("/training-logs")
def post_training_data(
        USERNAME: str = Body(...),
        HAS_TICKET_TM: Optional[str] = Body(None),
        HAS_FAILED_TM: Optional[str] = Body(None),
        HAS_TICKET_TDM: Optional[str] = Body(None),
        HAS_FAILED_TDM: Optional[str] = Body(None)
):

    try:
        conn = sqlite3.connect(TRAINING_DATA_FILE)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO entries (USERNAME, HAS_TICKET_TM, HAS_FAILED_TM, HAS_TICKET_TDM, HAS_FAILED_TDM)
            VALUES (?, ?, ?, ?, ?)
        ''', (USERNAME, HAS_TICKET_TM, HAS_FAILED_TM, HAS_TICKET_TDM, HAS_FAILED_TDM))

        conn.commit()
        conn.close()

        return JSONResponse(content={"message": "Data added successfully"})

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)

########## ************ ########## ************ ########## ************ ########## ************ ########## ************ ########## ************
####                                                       API KEY REQUIRED                                                                ####
########## ************ ########## ************ ########## ************ ########## ************ ########## ************ ########## ************


@app.get("/setup-ia")
def setup_ia(api_key: str = Query(...)):
    if api_key != CORRECT_API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")

    conn = sqlite3.connect(IA_DATA_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS entries (
            USERNAME TEXT,
            TYPE TEXT,
            CREATION_DATE TEXT,
            END_DATE TEXT,
            REASON TEXT,
            CREATED_BY TEXT,
            STRIKE_NUM INTEGER
        )
    ''')
    conn.commit()


    try:
        with open("saved_ia_logs.txt", "r") as f:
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


@app.get("/download-ia")
def download_ia(api_key: str = Query(...)):

    if api_key != CORRECT_API_KEY:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid API Key")

    return FileResponse(
        path=IA_DATA_FILE,
        media_type='application/octet-stream',
        filename=IA_DATA_FILE
    )


@app.get("/view-all-ia")
def view_all_ia(api_key: str = Query(...)):
    if api_key != CORRECT_API_KEY:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid API Key")

    try:
        # Connect to the database
        conn = sqlite3.connect(IA_DATA_FILE)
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


@app.get("/delete-all-ia")
def delete_all_ia_data(api_key: str = Query(...)):
    if api_key != "qwe1234":
        raise HTTPException(status_code=403, detail="Invalid API key")

    try:
        conn = sqlite3.connect(IA_DATA_FILE)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM entries")
        conn.commit()
        conn.close()
        return {"message": "All entries deleted successfully."}
    except Exception as e:
        return {"error": str(e)}



########## ************ ########## ************ ########## ************ ########## ************ ########## ************ ########## ************


@app.get("/setup-training")
def setup_training(api_key: str = Query(...)):
    if api_key != CORRECT_API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")

    conn = sqlite3.connect(TRAINING_DATA_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS entries (
            USERNAME TEXT,
            HAS_TICKET_TM TEXT,
            HAS_FAILED_TM TEXT,
            HAS_TICKET_TDM TEXT,
            HAS_FAILED_TDM TEXT
            
        )
    ''')
    conn.commit()


    try:
        with open("saved_training_logs.txt", "r") as f:
            data = json.load(f)

        for row in data.get("entries", []):
            if len(row) == 5:
                cursor.execute('''
                    INSERT INTO entries (USERNAME, HAS_TICKET_TM, HAS_FAILED_TM, HAS_TICKET_TDM, HAS_FAILED_TDM)
                    VALUES (?, ?, ?, ?, ?)
                ''', tuple(row))

        conn.commit()
        conn.close()

        return JSONResponse(content={"message": "Database initialized and data imported.", "data": data})
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=f"Error loading data: {str(e)}")


@app.get("/download-training")
def download_training(api_key: str = Query(...)):

    if api_key != CORRECT_API_KEY:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid API Key")

    return FileResponse(
        path=TRAINING_DATA_FILE,
        media_type='application/octet-stream',
        filename=TRAINING_DATA_FILE
    )


@app.get("/view-all-training")
def view_all_training(api_key: str = Query(...)):
    if api_key != CORRECT_API_KEY:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid API Key")

    try:
        # Connect to the database
        conn = sqlite3.connect(TRAINING_DATA_FILE)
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


@app.get("/delete-all-training")
def delete_all_ia_data(api_key: str = Query(...)):
    if api_key != "qwe1234":
        raise HTTPException(status_code=403, detail="Invalid API key")

    try:
        conn = sqlite3.connect(TRAINING_DATA_FILE)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM entries")
        conn.commit()
        conn.close()
        return {"message": "All entries deleted successfully."}
    except Exception as e:
        return {"error": str(e)}
