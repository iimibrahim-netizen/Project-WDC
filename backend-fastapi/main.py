from typing import Optional
from fastapi import FastAPI, HTTPException, Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from enum import Enum

app = FastAPI(
    title="Backend Dashboard Pengguna",
    description=(
        "API sederhana untuk mengelola data pengguna, dibangun "
        "untuk latihan Pengembangan Aplikasi Web."
    ),
    version="1.0.0",
)

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


class PeranPengguna(str, Enum):
    admin = "admin"
    pengguna = "pengguna"


class Alamat(BaseModel):
    jalan: str
    kota: str
    kode_pos: str


class UserIn(BaseModel):
    name: str
    username: str
    email: str
    password: str
    peran: PeranPengguna = PeranPengguna.pengguna
    alamat: Optional[Alamat] = None


class UserOut(BaseModel):
    id: int
    name: str
    username: str
    email: str
    peran: PeranPengguna = PeranPengguna.pengguna
    alamat: Optional[Alamat] = None


# Diubah dari user_db menjadi users_db agar cocok dengan fungsi di bawah
users_db = [
    {
        "id": 1,
        "name": "Leanne Graham",
        "username": "Bret",
        "email": "Sincere@april.biz",
        "peran": "pengguna",
        "alamat": {"jalan": "Jl. Kuba 7", "kota": "Jakarta", "kode_pos": "12345"},
    },
    {
        "id": 2,
        "name": "Ervin Howell",
        "username": "Antonette",
        "email": "Shanna@melissa.tv",
        "peran": "pengguna",
        "alamat": {"jalan": "Jl. Merdeka 10", "kota": "Bandung", "kode_pos": "40123"},
    },
    {
        "id": 3,
        "name": "Clementine Bauch",
        "username": "Samantha",
        "email": "Nathan@yesenia.net",
        "peran": "pengguna",
        "alamat": {"jalan": "Jl. Diponegoro 5", "kota": "Semarang", "kode_pos": "50241"},
    },
    {
        "id": 4,
        "name": "Patricia Lebsack",
        "username": "Karianne",
        "email": "Julianne.OConner@kory.org",
        "peran": "admin",
        "alamat": {"jalan": "Jl. Sudirman 88", "kota": "Surabaya", "kode_pos": "60271"},
    },
    {
        "id": 5,
        "name": "Chelsey Dietrich",
        "username": "Kamren",
        "email": "Lucio_Hettinger@annie.ca",
        "peran": "pengguna",
        "alamat": {"jalan": "Jl. Gatot Subroto 3", "kota": "Yogyakarta", "kode_pos": "55111"},
    },
]


@app.get("/", tags=["Root"])
def baca_root():
    return {"pesan": "Backend FastAPI berjalan"}


@app.get(
    "/users",
    tags=["Users"],
    response_model=list[UserOut],
    summary="Ambil daftar pengguna",
    description=(
        "Mengembalikan seluruh data pengguna. Bisa disaring "
        "dengan query parameter q untuk mencari berdasarkan username."
    ),
)
@limiter.limit("3/10seconds")
def baca_semua_pengguna(request: Request, q: Optional[str] = None):
    if q:
        kata_kunci = q.lower()
        hasil = [
            u for u in users_db
            if kata_kunci in u["username"].lower() or kata_kunci in u["name"].lower()
        ]
        return hasil
    return users_db


@app.get(
    "/users/{user_id}",
    tags=["Users"],
    response_model=UserOut,
    summary="Ambil satu pengguna",
    description=(
        "Mengembalikan satu pengguna berdasarkan id. "
        "Mengembalikan 404 kalau id tidak ditemukan."
    ),
)
def baca_satu_pengguna(user_id: int):
    for user in users_db:
        if user["id"] == user_id:
            return user
    raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan")


@app.post(
    "/users",
    status_code=201,
    tags=["Users"],
    response_model=UserOut,
    summary="Tambah pengguna baru",
    description=(
        "Menerima data pengguna baru (termasuk password), dan "
        "mengembalikan data pengguna TANPA password."
    ),
)
def tambah_pengguna(user: UserIn):
    id_baru = max(u["id"] for u in users_db) + 1
    pengguna_baru = {
        "id": id_baru,
        **user.model_dump(),
    }
    users_db.append(pengguna_baru)
    return pengguna_baru