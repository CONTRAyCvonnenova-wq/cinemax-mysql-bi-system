from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel
from mysql.connector import Error
from app.database import get_db_connection
from app.config import API_KEY
import uuid

app = FastAPI(title="CineMax SaaS Operations & BI", version="2.0.0")

def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

class AutoTicket(BaseModel):
    showtime_id: str
    customer_id: str
    seat: str

class CustomerCreate(BaseModel):
    name: str
    email: str
    phone: str

@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse("frontend/index.html")

@app.get("/api/v1/bootstrap")
def get_bootstrap():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT s.showtime_id, m.title, sc.name AS screen, s.show_date AS show_date, TIME_FORMAT(s.showtime_id, '%H:%i') AS show_time, s.price_mxn FROM showtimes s JOIN movies m ON s.movie_id = m.movie_id JOIN screens sc ON s.screen_id = sc.screen_id")
        showtimes = cursor.fetchall()
        cursor.execute("SELECT customer_id, full_name AS name, email FROM customers ORDER BY customer_id DESC")
        customers = cursor.fetchall()
        cursor.execute("SELECT t.ticket_id, t.showtime_id, m.title AS movie, c.full_name AS customer, t.seat, t.status, s.price_mxn FROM tickets t JOIN showtimes s ON t.showtime_id = s.showtime_id JOIN movies m ON s.movie_id = m.movie_id JOIN customers c ON t.customer_id = c.customer_id ORDER BY t.ticket_id DESC")
        tickets = cursor.fetchall()
        return {"showtimes": showtimes, "customers": customers, "tickets": tickets}
    finally:
        cursor.close()
        conn.close()

@app.post("/api/v1/customers", dependencies=[Depends(verify_api_key)])
def add_customer(cust: CustomerCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cid = "C" + uuid.uuid4().hex[:4].upper()
    try:
        cursor.execute("INSERT INTO customers (customer_id, full_name, email, phone) VALUES (%s, %s, %s, %s)", (cid, cust.name, cust.email, cust.phone))
        conn.commit()
        return {"customer_id": cid, "name": cust.name}
    except Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()

@app.post("/api/v1/tickets/book", dependencies=[Depends(verify_api_key)])
def book_ticket(t: AutoTicket):
    conn = get_db_connection()
    cursor = conn.cursor()
    tid = "B" + uuid.uuid4().hex[:5].upper()
    try:
        cursor.execute("INSERT INTO tickets (ticket_id, showtime_id, customer_id, seat, status) VALUES (%s, %s, %s, %s, 'Vendido')", (tid, t.showtime_id, t.customer_id, t.seat))
        conn.commit()
        return {"ticket_id": tid, "seat": t.seat}
    except Error as e:
        conn.rollback()
        if e.errno == 1062:
            raise HTTPException(status_code=409, detail=f"El asiento {t.seat} ya fue ocupado en esta función.")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()

@app.delete("/api/v1/tickets/{ticket_id}", dependencies=[Depends(verify_api_key)])
def cancel_and_release_ticket(ticket_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM tickets WHERE ticket_id = %s", (ticket_id,))
        conn.commit()
        return {"deleted": ticket_id}
    finally:
        cursor.close()
        conn.close()

@app.get("/api/v1/bi/showtime-performance")
def get_bi():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT s.showtime_id, m.title AS movie, sc.name AS screen, sc.capacity,
            COUNT(CASE WHEN t.status = 'Vendido' THEN 1 END) AS tickets_sold,
            ROUND((COUNT(CASE WHEN t.status = 'Vendido' THEN 1 END) / sc.capacity) * 100, 2) AS occupancy_rate_pct,
            SUM(CASE WHEN t.status = 'Vendido' THEN s.price_mxn ELSE 0 END) AS total_revenue_mxn
            FROM showtimes s JOIN movies m ON s.movie_id = m.movie_id JOIN screens sc ON s.screen_id = sc.screen_id
            LEFT JOIN tickets t ON s.showtime_id = t.showtime_id
            GROUP BY s.showtime_id, m.title, sc.name, sc.capacity;
        """)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
