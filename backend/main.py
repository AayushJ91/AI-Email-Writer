from fastapi import FastAPI

app = FastAPI(title="AI-Email-Writer")

@app.get("/")
def normal_funtion():
    return {"message" : "Hello World" }