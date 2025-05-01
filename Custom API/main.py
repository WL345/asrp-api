from fastapi import FastAPI, Form, Query
from fastapi.responses import JSONResponse
import json
import os

app = FastAPI()
DATA_FILE = "logs.txt"

@app.get("/")
def default():
    return JSONResponse(content={"message": "Success!"})
    
@app.get("/log-data")
def view_file():
    file_path = "logs.txt"

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    try:
        with open(file_path, "r") as f:
            data = json.load(f)
        return data
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="File is not valid JSON")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

@app.get("/ia-logs")
def get_data(USERNAME: str = Query(...), TYPE: str = Query(...)):
    results = []
    with open(DATA_FILE, "r") as f:
        for line in f:
            try:
                entry = json.loads(line)
                if entry["USERNAME"] == USERNAME and entry["TYPE"] == TYPE:
                    results.append(entry)
            except json.JSONDecodeError:
                print("json.JSONDecodeError")
                continue

    return JSONResponse(content={"results": results})


@app.post("/ia_logs")
def post_data(
    USERNAME: str = Form(...),
    TYPE: str = Form(...),
    CREATION_DATE: str = Form(...),
    END_DATE: str = Form(...),
    REASON: str = Form(...),
    CREATED_BY: str = Form(...)
    ):
    entry = {
        "USERNAME": USERNAME,
        "TYPE": TYPE,
        "CREATION_DATE": CREATION_DATE,
        "END_DATE": END_DATE,
        "REASON": REASON,
        "CREATED_BY": CREATED_BY
    }

    with open(DATA_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")

    return JSONResponse(content={"message": "Data added successfully", "data": entry})
