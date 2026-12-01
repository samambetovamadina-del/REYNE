
from pathlib import Path

from fastapi import FastAPI, Request, Depends
from sqlalchemy.orm import Session
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import engine, Base, get_db

# Импорт моделей для создания таблиц
from app.models import User, Service, Appointment

# Импорт маршрутов
from app.routers import auth, services, appointments, admin
from app.routers.auth import get_current_admin


# Директория приложения
BASE_DIR = Path(__file__).resolve().parent

STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"


# Создание приложения
app = FastAPI(
    title="REYNE Beauty Salon",
    description="Веб-сайт салона красоты REYNE",
    version="1.0.0"
)


# Создание таблиц базы данных
Base.metadata.create_all(bind=engine)


# Подключение статических файлов
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)

# Подключение фотографий
IMAGES_DIR = BASE_DIR.parent / "images"

app.mount(
    "/images",
    StaticFiles(directory=str(IMAGES_DIR)),
    name="images"
)

# Подключение HTML-шаблонов
templates = Jinja2Templates(
    directory=str(TEMPLATES_DIR)
)


# Подключение маршрутов
app.include_router(auth.router)
app.include_router(services.router)
app.include_router(appointments.router)
app.include_router(admin.router)

# Страница входа администратора
@app.get("/admin-login")
async def admin_login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin_login.html",
        context={}
    )

# Административная панель
@app.get("/admin-panel")
async def admin_panel(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={}
    )

# Главная страница
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# Страница услуг
@app.get("/services")
async def services_page(
    request: Request,
    db: Session = Depends(get_db)
):
    services_list = db.query(Service).filter(
        Service.is_active.is_(True)
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="services.html",
        context={
            "services": services_list
        }
    )


# Страница контактов
@app.get("/contacts")
async def contacts_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="contacts.html",
        context={}
    )


# Проверка сервера
@app.get("/health")
async def health():
    return {
        "status": "OK",
        "message": "REYNE is running"
    }
