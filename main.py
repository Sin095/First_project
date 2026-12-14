from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root() :
    return {"message": "Hello!"}

@app.get("/about")
async def about() :
    return {"message": "Turn your study notes into a self-assessment quiz!"}