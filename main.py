import uvicorn


if __name__ == "__main__":
    uvicorn.run(
        app="src.app:app",
        #host="127.0.0.1", 
        host="0.0.0.0",
        port=8000,
        reload=True,
        workers=1,
    )

