from fastapi import FastAPI, HTTPException, status, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# 1. Cấu hình kết nối CSDL MySQL
DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Định nghĩa Cấu trúc bảng MySQL qua Model
class InventoryModel(Base):
    __tablename__ = "inventories"
    id = Column(Integer, primary_key=True, index=True)
    warehouse_code = Column(String(50), unique=True, nullable=False)
    location = Column(String(100), nullable=False)

# 3. Định nghĩa Pydantic Model đầu vào
class InventoryCreate(BaseModel):
    warehouse_code: str
    location: str

app = FastAPI()

# 4. Hàm Dependency Injection quản lý vòng đời Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 5. Endpoint API khởi tạo phiếu kho vận
@app.post("/inventories", status_code=status.HTTP_201_CREATED)
def create_inventory(payload: InventoryCreate, db: Session = Depends(get_db)):
    existing_inventory = db.query(InventoryModel).filter(
        InventoryModel.warehouse_code == payload.warehouse_code
    ).first()
    
    if existing_inventory:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã kho vận đã tồn tại trên hệ thống, không thể tạo trùng"
        )

    new_inventory = InventoryModel(
        warehouse_code=payload.warehouse_code,
        location=payload.location
    )
    db.add(new_inventory)
    db.commit()
    db.refresh(new_inventory)
    
    return {
        "message": "Khởi tạo phiếu kho vận thành công",
        "data": {
            "id": new_inventory.id,
            "warehouse_code": new_inventory.warehouse_code,
            "location": new_inventory.location
        }
    }