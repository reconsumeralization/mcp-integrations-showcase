from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/info")
async def info():
    return {
        "name": "Test MCP Server",
        "version": "1.0.0"
    }

@app.get("/tools")
async def tools():
    return {
        "tools": [
            {
                "name": "hello",
                "description": "Say hello"
            }
        ]
    }

@app.get("/sse")
async def sse():
    return {"message": "SSE endpoint"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000) 