from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root() :
    return {"messages": "Hello!"}

@app.get("/about")
async def about() :
    return {"messages": "This website summarizes the content you submit into an exam or a self-assessment quiz!"}