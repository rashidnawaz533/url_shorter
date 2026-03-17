from fastapi import FastAPI, Header, HTTPException

app = FastAPI()


@app.get("/users/me")
def get_current_user(
    x_user_id: str = Header(None),
    x_user_role: str = Header(None)
):

    if not x_user_id:
        raise HTTPException(401, "Unauthorized")

    return {
        "user_id": x_user_id,
        "role": x_user_role
    }


@app.get("/users/admin")
def admin_route(
    x_user_id: str = Header(None),
    x_user_role: str = Header(None)
):

    if x_user_role != "admin":
        raise HTTPException(403, "Admin access required")

    return {
        "message": "Welcome Admin",
        "admin_id": x_user_id
    }