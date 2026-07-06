from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import APIException
from app.routes.auth import router as auth_router
from app.routes.ticket import router as ticket_router
from app.settings import settings

app = FastAPI(title=settings.PROJECT_NAME)


@app.exception_handler(APIException)
async def api_exception_handler(request: Request, exc: APIException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error_code": exc.error_code, "message": exc.message},
    )


app.include_router(auth_router)
app.include_router(ticket_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": settings.PROJECT_NAME}
