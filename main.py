from fastapi import FastAPI
from controllers import user_controller, book_controller, loan_controller

app = FastAPI(
    title="Smart Library API",
    version="1.0.0"
)

app.include_router(user_controller.router)
app.include_router(book_controller.router)
app.include_router(loan_controller.router)

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome!"}