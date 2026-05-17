# Biology Project API (Simple CRUD)

Backend FastAPI đơn giản, có sẵn Auth + CRUD `items` để QC test API.

## 1) Run local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open Swagger:
- http://127.0.0.1:8000/docs

## 2) Endpoints CRUD

Base URL: `/api/v1/items`

- `POST /api/v1/items`
- `GET /api/v1/items`
- `GET /api/v1/items/{item_id}`
- `PUT /api/v1/items/{item_id}`
- `DELETE /api/v1/items/{item_id}`

Example create payload:

```json
{
  "name": "Microscope",
  "description": "Lab equipment"
}
```

## 3) Deploy bằng Docker

```bash
docker build -t biology-api .
docker run -p 8000:8000 biology-api
```

Swagger sau deploy:
- http://<server-ip>:8000/docs

## 4) Ghi chú

- DB mặc định dùng SQLite file local: `biology.db` (auto tạo khi app start).
- Nếu cần đổi sang PostgreSQL/SQL Server, set `SQLALCHEMY_DATABASE_URI` bằng biến môi trường trước khi chạy.
