from fastapi import FastAPI, Form, Query
from fastapi.responses import JSONResponse
import json

app = FastAPI()
DATA_FILE = "logs.txt"


@app.get("/file-json")
def file_json():
    try:
        with open("logs.txt", "r") as f:
            data = json.load(f)
            return JSONResponse(content=data)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.get("/")
def default():
    return JSONResponse(content={"message": "Success!"})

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

@app.post("/ia-logs")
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
