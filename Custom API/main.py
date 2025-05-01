from fastapi import FastAPI, Form, Query
from fastapi.responses import JSONResponse
import json

app = FastAPI()
DATA_FILE = "logs.txt"


@app.get("/file-data")
def file_data():
    try:
        with open("data.json", "r") as f:
            content = f.read()
        print("File read successfully")
        return PlainTextResponse(content)
    except FileNotFoundError:
        print("File not found")
        return PlainTextResponse("File not found.", status_code=404)
    except Exception as e:
        print(f"Unhandled error: {str(e)}")
        return PlainTextResponse(f"Error: {str(e)}", status_code=500)


@app.get("/")
def default():
    return JSONResponse(content={"message": "Update .2a"})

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
