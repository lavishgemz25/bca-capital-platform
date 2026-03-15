from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from sqlmodel import Field, SQLModel, Session, create_engine, select

DATABASE_URL = "sqlite:///./bca_one_dashboard.db"
app = FastAPI(title="BCA One Dashboard Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = create_engine(DATABASE_URL, echo=False)

class DealSubmission(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    property_address: str
    city: str
    asset_type: str | None = None
    estimated_purchase_price: str | None = None
    estimated_rehab: str | None = None
    notes: str | None = None

class InvestorInquiry(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    name: str | None = None
    email: EmailStr
    investor_type: str | None = None
    accredited: str | None = None
    indicative_capital: str | None = None
    focus: str | None = None

class ContactMessage(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    name: str
    email: EmailStr
    subject: str | None = None
    message: str

class DealCreate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    property_address: str
    city: str
    asset_type: str | None = None
    estimated_purchase_price: str | None = None
    estimated_rehab: str | None = None
    notes: str | None = None

class InvestorCreate(BaseModel):
    name: str | None = None
    email: EmailStr
    investor_type: str | None = None
    accredited: str | None = None
    indicative_capital: str | None = None
    focus: str | None = None

class ContactCreate(BaseModel):
    name: str
    email: EmailStr
    subject: str | None = None
    message: str

@app.on_event("startup")
def startup():
    SQLModel.metadata.create_all(engine)

@app.get("/")
def root():
    return {"status": "ok", "service": "BCA One Dashboard Backend"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/submit-deal")
def submit_deal(payload: DealCreate):
    with Session(engine) as session:
        row = DealSubmission(**payload.model_dump())
        session.add(row)
        session.commit()
        session.refresh(row)
        return {"received": True, "id": row.id, "type": "deal"}

@app.post("/investor-inquiry")
def investor_inquiry(payload: InvestorCreate):
    with Session(engine) as session:
        row = InvestorInquiry(**payload.model_dump())
        session.add(row)
        session.commit()
        session.refresh(row)
        return {"received": True, "id": row.id, "type": "investor"}

@app.post("/contact")
def contact(payload: ContactCreate):
    with Session(engine) as session:
        row = ContactMessage(**payload.model_dump())
        session.add(row)
        session.commit()
        session.refresh(row)
        return {"received": True, "id": row.id, "type": "contact"}

@app.get("/deals")
def deals():
    with Session(engine) as session:
        return session.exec(select(DealSubmission).order_by(DealSubmission.created_at.desc())).all()

@app.get("/investors")
def investors():
    with Session(engine) as session:
        return session.exec(select(InvestorInquiry).order_by(InvestorInquiry.created_at.desc())).all()

@app.get("/contacts")
def contacts():
    with Session(engine) as session:
        return session.exec(select(ContactMessage).order_by(ContactMessage.created_at.desc())).all()