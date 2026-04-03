import os
import shutil

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

import data

app = FastAPI()

UPLOAD_DIR = "users_images"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.add_middleware(SessionMiddleware, secret_key="Kioplkioplkioplkiopl")
templates = Jinja2Templates(directory="templates")

app.mount("/users_images", StaticFiles(directory=UPLOAD_DIR), name="users_images")

# Создание таблиц
data.init_db()
data.create_tables()

# Авторизация и сессии
def current_user(request: Request):
    return request.session.get("user")

# Главная страница
@app.get("/", response_class=HTMLResponse)
async def read_form(request: Request):
    if current_user(request):
        return RedirectResponse(url="/success", status_code=303)
    return templates.TemplateResponse("dash.html", {"request": request})

# Регистрация 
@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Вход в систему
@app.get("/logins", response_class=HTMLResponse)
async def login_page(request: Request, error: str = None):
    return templates.TemplateResponse("vhod.html", {"request": request, "error": error})

# Добавление пользователя
@app.post("/add_user")
async def create_user(request: Request, name: str = Form(...), age: str = Form(...)):
    data.add_user(name, age)
    request.session["user"] = name
    return RedirectResponse(url="/success", status_code=303)

# Проверка пользователя 
@app.post("/login")
async def prover(request: Request, name: str = Form(...), age: str = Form(...)):
    if data.prover(name, age):
        request.session["user"] = name
        return RedirectResponse(url="/success", status_code=303)
    return RedirectResponse(url="/logins?error=1", status_code=303)

# Личная страница пользователя
@app.get("/success", response_class=HTMLResponse)
async def success_page(request: Request):
    user = current_user(request)
    if not user:
        return RedirectResponse(url="/logins", status_code=303)

    user_folder = os.path.join(UPLOAD_DIR, user)
    photos = []

    if os.path.exists(user_folder):
        photos = [f"/users_images/{user}/{f}" for f in os.listdir(user_folder)]

    return templates.TemplateResponse(
        "success.html",
        {
            "request": request,
            "user": user,
            "photos": photos,
        },
    )

# Загрузка фото
@app.post("/upload_photo")
async def upload_photo(request: Request, file: UploadFile = File(...)):
    user = current_user(request)
    if not user:
        return RedirectResponse(url="/logins", status_code=303)

    if not file.filename:
        return RedirectResponse(url="/success", status_code=303)

    user_folder = os.path.join(UPLOAD_DIR, user)
    os.makedirs(user_folder, exist_ok=True)

    safe_filename = os.path.basename(file.filename)
    file_path = os.path.join(user_folder, safe_filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    data.add_photo(user, file_path)
    return RedirectResponse(url="/success", status_code=303)

# Удаление фото
@app.post("/delete_photo")
async def delete_photo(request: Request, photo: str = Form(...)):
    user = current_user(request)
    if not user:
        return RedirectResponse(url="/logins", status_code=303)

    target_file = photo.lstrip("/")

    expected_prefix = os.path.join(UPLOAD_DIR, user) + os.sep
    if not target_file.startswith(expected_prefix):
        return HTMLResponse(content="Ошибка доступа", status_code=403)

    if hasattr(data, "delete_photo"):
        data.delete_photo(target_file)

    if os.path.exists(target_file):
        os.remove(target_file)

    return RedirectResponse(url="/success", status_code=303)

# Выход из системы
@app.get("/logout")
async def logout(request: Request):
    request.session.pop("user", None)
    return RedirectResponse(url="/", status_code=303)

# Страница сообщений
@app.get("/message", response_class=HTMLResponse)
async def messages_page(request: Request, recipient: str = None):
    me = current_user(request)
    if not me:
        return RedirectResponse(url="/logins", status_code=303)

    history = []
    if recipient:
        history = data.get_chat_history(me, recipient)

    dialogs = data.get_user_dialogs(me)

    return templates.TemplateResponse(
        "messege.html",
        {
            "request": request,
            "user": me,
            "recipient": recipient or "",
            "history": history,
            "dialogs": dialogs,
        },
    )

# Отправка сообщения пользователю
@app.post("/send_message")
async def send_msg(request: Request, text: str = Form(...), recipient: str = Form(...)):
    me = current_user(request)
    if not me:
        return RedirectResponse(url="/logins", status_code=303)

    recipient = recipient.strip()
    text = text.strip()

    if not recipient:
        return HTMLResponse("Выберите собеседника.", status_code=400)

    if not text:
        return HTMLResponse("Сообщение не может быть пустым.", status_code=400)

    data.send_private_message(me, recipient, text)
    data.create_dialog(me, recipient)

    return RedirectResponse(url=f"/message?recipient={recipient}", status_code=303)

# Создание чата с пользователем
@app.post("/start_chat")
async def start_chat(request: Request, contact_name: str = Form(...)):
    me = current_user(request)
    if not me:
        return RedirectResponse(url="/logins", status_code=303)

    contact_name = contact_name.strip()

    if not contact_name:
        return HTMLResponse(content="Введите имя пользователя!", status_code=400)

    if contact_name == me:
        return HTMLResponse(content="Нельзя создать чат с самим собой!", status_code=400)

    if data.check_user_exists(contact_name):
        data.create_dialog(me, contact_name)
        return RedirectResponse(url=f"/message?recipient={contact_name}", status_code=303)

    return HTMLResponse(content=f"Пользователь {contact_name} не найден в базе данных!", status_code=404)

