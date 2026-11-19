import hashlib, json, logging, os, secrets, urllib.error, urllib.request, uuid
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from dotenv import load_dotenv
from fastapi import HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

load_dotenv()
from backend.app.main import app
from backend.app.database import SessionLocal
from backend.app.auth_models import User, AuthToken, RefreshSession
from backend.app.tenancy import set_owner, reset_owner

JWT_SECRET = os.getenv("JWT_SECRET_KEY", "")
ISSUER = "agent-reliability-lab"
ACCESS_MINUTES = 30
REFRESH_DAYS = 7
hasher = PasswordHasher()
logger = logging.getLogger("agent_reliability_lab.auth")

class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=80, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=12, max_length=128)

class ResendVerificationRequest(BaseModel):
    email: EmailStr

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenRequest(BaseModel):
    token: str

class RefreshRequest(BaseModel):
    refresh_token: str

class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=12, max_length=128)


def config_ok():
    if len(JWT_SECRET) < 32:
        raise HTTPException(503, "Authentication is not configured. Set a JWT secret of at least 32 characters.")


def token_hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


def send_verification_email(email, token):
    """Send verification email through Resend's HTTPS API.

    Render's free instances cannot make outbound SMTP connections, so email
    delivery intentionally uses HTTPS on port 443 instead of SMTP.
    """
    api_key = os.getenv("RESEND_API_KEY", "").strip()
    sender = os.getenv("EMAIL_FROM", "").strip()
    if not api_key or not sender:
        raise RuntimeError("Email delivery is not configured. Set RESEND_API_KEY and EMAIL_FROM.")

    app_url = os.getenv("PUBLIC_APP_URL", "http://localhost:5173").rstrip("/")
    verification_url = f"{app_url}/verify-email?token={token}"
    payload = {
        "from": sender,
        "to": [email],
        "subject": "Verify your Agent Reliability Lab account",
        "text": (
            "Verify your email address using this link (expires in 30 minutes):\n"
            f"{verification_url}\n\n"
            "If you did not create this account, ignore this message."
        ),
    }
    request = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Agent-Reliability-Lab/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            if not 200 <= response.status < 300:
                raise RuntimeError(f"Email provider returned HTTP {response.status}.")
    except urllib.error.HTTPError as exc:
        # Do not log provider response bodies or credentials; they can contain
        # account/provider details that should not be exposed to application logs.
        raise RuntimeError(f"Email provider rejected the request (HTTP {exc.code}).") from None
    except urllib.error.URLError as exc:
        reason = getattr(exc, "reason", None)
        logger.warning("Email provider connection failed (%s)", type(reason).__name__ if reason else "network error")
        raise RuntimeError("Email provider is temporarily unreachable.") from None


def issue_access(user):
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user.id), "iss": ISSUER, "iat": now, "exp": now + timedelta(minutes=ACCESS_MINUTES), "token_use": "access"}, JWT_SECRET, algorithm="HS256")


def issue_refresh(db, user):
    now = datetime.now(timezone.utc); jti = str(uuid.uuid4())
    token = jwt.encode({"sub": str(user.id), "iss": ISSUER, "iat": now, "exp": now + timedelta(days=REFRESH_DAYS), "token_use": "refresh", "jti": jti}, JWT_SECRET, algorithm="HS256")
    db.add(RefreshSession(user_id=user.id, jti=jti, expires_at=now.replace(tzinfo=None) + timedelta(days=REFRESH_DAYS)))
    return token


def decode(token, use):
    config_ok()
    data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"], issuer=ISSUER, options={"require": ["sub", "iss", "iat", "exp", "token_use"]})
    if data.get("token_use") != use: raise jwt.InvalidTokenError("Wrong token type")
    return data


@app.post("/api/auth/register", status_code=202)
async def register(payload: RegisterRequest):
    config_ok(); db=SessionLocal()
    try:
        email=payload.email.lower().strip(); username=payload.username.strip()
        if db.query(User).filter((User.email==email)|(User.username==username)).first():
            return {"message":"If the address is eligible, a verification email will be sent."}
        user=User(email=email, username=username, password_hash=hasher.hash(payload.password), is_verified=False)
        db.add(user); db.flush()
        raw=secrets.token_urlsafe(32)
        db.add(AuthToken(user_id=user.id, token_hash=token_hash(raw), purpose="verify_email", expires_at=datetime.utcnow()+timedelta(minutes=30)))
        db.commit()
        try:
            send_verification_email(email, raw)
        except Exception:
            # Keep the account so the user can request another verification link.
            # Consume the unsent token; only its hash is stored in the database.
            db.query(AuthToken).filter_by(
                user_id=user.id, purpose="verify_email", token_hash=token_hash(raw)
            ).update({"consumed_at": datetime.utcnow()})
            db.commit()
            logger.exception("Verification email delivery failed during registration (user_id=%s)", user.id)
            raise HTTPException(503, "We created your account, but couldn't send the verification email. Use Resend verification email to try again.")
        return {"message":"If the address is eligible, a verification email will be sent."}
    finally: db.close()

@app.post("/api/auth/resend-verification", status_code=202)
async def resend_verification(payload: ResendVerificationRequest):
    """Resend a fresh verification link without revealing whether an email exists."""
    config_ok()
    db = SessionLocal()
    generic = {"message": "If the address is eligible, a verification email will be sent."}
    try:
        email = payload.email.lower().strip()
        user = db.query(User).filter_by(email=email, is_active=True, is_verified=False).first()
        if not user:
            return generic

        now = datetime.utcnow()
        recent = db.query(AuthToken).filter(
            AuthToken.user_id == user.id,
            AuthToken.purpose == "verify_email",
            AuthToken.created_at >= now - timedelta(hours=1),
        ).count()
        latest = db.query(AuthToken).filter_by(
            user_id=user.id, purpose="verify_email"
        ).order_by(AuthToken.created_at.desc()).first()
        if recent >= 3 or (latest and latest.created_at >= now - timedelta(seconds=60)):
            return generic

        raw = secrets.token_urlsafe(32)
        db.query(AuthToken).filter_by(
            user_id=user.id, purpose="verify_email", consumed_at=None
        ).update({"consumed_at": now})
        token_row = AuthToken(
            user_id=user.id,
            token_hash=token_hash(raw),
            purpose="verify_email",
            expires_at=now + timedelta(minutes=30),
        )
        db.add(token_row)
        db.commit()

        try:
            send_verification_email(email, raw)
        except Exception:
            token_row.consumed_at = datetime.utcnow()
            db.commit()
            logger.exception("Verification email resend failed (user_id=%s)", user.id)
            raise HTTPException(503, "Email delivery is temporarily unavailable. Please try again later.")
        return generic
    finally:
        db.close()

@app.post("/api/auth/verify-email")
async def verify_email(payload: TokenRequest):
    db=SessionLocal()
    try:
        row=db.query(AuthToken).filter_by(token_hash=token_hash(payload.token), purpose="verify_email", consumed_at=None).first()
        if not row or row.expires_at < datetime.utcnow(): raise HTTPException(400, "Verification link is invalid or expired.")
        user=db.query(User).filter_by(id=row.user_id).first()
        if not user: raise HTTPException(400, "Verification link is invalid or expired.")
        user.is_verified=True; row.consumed_at=datetime.utcnow(); db.commit()
        return {"message":"Email verified. You can now sign in."}
    finally: db.close()

@app.post("/api/auth/login")
async def login(payload: LoginRequest):
    config_ok(); db=SessionLocal()
    try:
        identity=payload.username.strip().lower()
        user=db.query(User).filter((User.email==identity)|(User.username==identity)).first()
        valid=False
        if user:
            try: valid=hasher.verify(user.password_hash, payload.password)
            except (VerifyMismatchError, VerificationError): pass
        if not valid or not user or not user.is_active: raise HTTPException(401, "Invalid username or password.")
        if not user.is_verified: raise HTTPException(403, "Verify your email before signing in.")
        refresh=issue_refresh(db,user); db.commit()
        return {"access_token":issue_access(user), "refresh_token":refresh, "token_type":"bearer", "expires_in":ACCESS_MINUTES*60, "refresh_expires_in":REFRESH_DAYS*86400, "username":user.username, "email":user.email, "role":user.role}
    finally: db.close()

@app.post("/api/auth/refresh")
async def refresh_access(payload: RefreshRequest):
    db=SessionLocal()
    try:
        data=decode(payload.refresh_token,"refresh")
        session=db.query(RefreshSession).filter_by(jti=data.get("jti"), revoked_at=None).first()
        user=db.query(User).filter_by(id=int(data["sub"]), is_active=True, is_verified=True).first()
        if not session or not user or session.expires_at < datetime.utcnow(): raise HTTPException(401,"Refresh session expired or invalid. Please sign in again.")
        session.revoked_at=datetime.utcnow(); new_refresh=issue_refresh(db,user); db.commit()
        return {"access_token":issue_access(user),"refresh_token":new_refresh,"token_type":"bearer","expires_in":ACCESS_MINUTES*60}
    except (jwt.InvalidTokenError, ValueError, KeyError): raise HTTPException(401,"Refresh session expired or invalid. Please sign in again.")
    finally: db.close()

@app.post("/api/auth/logout")
async def logout(request: Request):
    db=SessionLocal()
    try:
        refresh=request.headers.get("X-Refresh-Token","")
        if refresh:
            try:
                data=decode(refresh,"refresh"); row=db.query(RefreshSession).filter_by(jti=data.get("jti"),revoked_at=None).first()
                if row: row.revoked_at=datetime.utcnow(); db.commit()
            except Exception: pass
        return {"message":"Signed out."}
    finally: db.close()

@app.get("/api/auth/me")
async def me(request: Request):
    user=request.state.user
    return {"authenticated":True,"id":user.id,"username":user.username,"email":user.email,"role":user.role,"is_verified":user.is_verified}

@app.post("/api/auth/change-password")
async def change_password(payload: PasswordChangeRequest, request: Request):
    db=SessionLocal()
    try:
        user=db.query(User).filter_by(id=request.state.user.id).first()
        try: hasher.verify(user.password_hash,payload.current_password)
        except (VerifyMismatchError,VerificationError): raise HTTPException(400,"Current password is incorrect.")
        user.password_hash=hasher.hash(payload.new_password)
        db.query(RefreshSession).filter_by(user_id=user.id,revoked_at=None).update({"revoked_at":datetime.utcnow()})
        db.commit(); return {"message":"Password updated. Sign in again on your other devices."}
    finally: db.close()

class WorkspaceAuthenticationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path=request.url.path
        public=path in {"/","/api/health","/api/auth/login","/api/auth/register","/api/auth/verify-email","/api/auth/resend-verification","/api/auth/refresh"}
        if not path.startswith("/api/") or public: return await call_next(request)
        auth=request.headers.get("Authorization","").split(" ",1)
        if len(auth)!=2 or auth[0].lower()!="bearer": return JSONResponse({"detail":"Authentication required."}, status_code=401)
        db=SessionLocal()
        try:
            data=decode(auth[1],"access"); user=db.query(User).filter_by(id=int(data["sub"]),is_active=True,is_verified=True).first()
            if not user: return JSONResponse({"detail":"Session expired or account unavailable."}, status_code=401)
            request.state.user=user
            owner_token=set_owner(user.id)
            try: return await call_next(request)
            finally: reset_owner(owner_token)
        except HTTPException as exc:
            return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)
        except (jwt.InvalidTokenError,ValueError,KeyError):
            return JSONResponse({"detail":"Session expired or invalid. Please sign in again."}, status_code=401)
        finally: db.close()

# Register authentication first. Starlette places subsequently added
# middleware outside earlier middleware, so CORS will handle preflight requests
# and attach CORS headers to authentication error responses.
app.add_middleware(WorkspaceAuthenticationMiddleware)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "https://agent-reliability-lab-plum.vercel.app,"
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:4173,http://127.0.0.1:4173",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)