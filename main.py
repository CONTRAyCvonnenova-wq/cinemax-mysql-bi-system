from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel
from mysql.connector import Error
from app.database import get_db_connection
from app.config import API_KEY

app = FastAPI(title="CineMax SaaS Operations & BI", version="4.0.0")

def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

class AutoTicket(BaseModel):
    showtime_id: str
    customer_id: str
    seat: str
    status: str = "Vendido"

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
        cursor.execute("""
            SELECT s.showtime_id, m.title AS title, sc.name AS screen,
                   sc.capacity AS capacity, CAST(s.price_mxn AS FLOAT) AS price_mxn
            FROM showtimes s
            JOIN movies m ON s.movie_id = m.movie_id
            JOIN screens sc ON s.screen_id = sc.screen_id
            ORDER BY s.showtime_id ASC
        """)
        showtimes = cursor.fetchall()
        cursor.execute("SELECT customer_id, full_name AS name, email AS email, phone AS phone FROM customers ORDER BY customer_id ASC")
        customers = cursor.fetchall()
        cursor.execute("""
            SELECT t.ticket_id, t.showtime_id, t.customer_id, m.title AS movie, c.full_name AS customer,
                   t.seat, t.status, CAST(s.price_mxn AS FLOAT) AS price_mxn
            FROM tickets t
            JOIN showtimes s ON t.showtime_id = s.showtime_id
            JOIN movies m ON s.movie_id = m.movie_id
            JOIN customers c ON t.customer_id = c.customer_id
            ORDER BY t.ticket_id DESC
        """)
        tickets = cursor.fetchall()
        return {"showtimes": showtimes, "customers": customers, "tickets": tickets}
    finally:
        cursor.close()
        conn.close()

@app.post("/api/v1/customers", dependencies=[Depends(verify_api_key)])
def add_customer(cust: CustomerCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM customers")
        n = cursor.fetchone()[0] + 1
        cid = f"C{n:02d}"
        while True:
            cursor.execute("SELECT 1 FROM customers WHERE customer_id = %s", (cid,))
            if not cursor.fetchone():
                break
            n += 1
            cid = f"C{n:02d}"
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
    try:
        cursor.execute("SELECT COUNT(*) FROM tickets")
        n = cursor.fetchone()[0] + 1
        tid = f"B{n:02d}"
        while True:
            cursor.execute("SELECT 1 FROM tickets WHERE ticket_id = %s", (tid,))
            if not cursor.fetchone():
                break
            n += 1
            tid = f"B{n:02d}"
        cursor.execute("INSERT INTO tickets (ticket_id, showtime_id, customer_id, seat, status) VALUES (%s, %s, %s, %s, %s)", (tid, t.showtime_id, t.customer_id, t.seat, t.status))
        conn.commit()
        return {"ticket_id": tid, "seat": t.seat, "status": t.status}
    except Error as e:
        conn.rollback()
        if e.errno == 1062:
            raise HTTPException(status_code=409, detail=f"El asiento {t.seat} ya está ocupado en esta función.")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()

@app.put("/api/v1/tickets/{ticket_id}/confirm", dependencies=[Depends(verify_api_key)])
def confirm_ticket(ticket_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE tickets SET status = 'Vendido' WHERE ticket_id = %s", (ticket_id,))
        conn.commit()
        return {"confirmed": ticket_id}
    finally:
        cursor.close()
        conn.close()

@app.delete("/api/v1/tickets/{ticket_id}", dependencies=[Depends(verify_api_key)])
def cancel_ticket(ticket_id: str):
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
            SELECT s.showtime_id, m.title AS movie, sc.name AS screen,
                   sc.capacity AS capacity, CAST(s.price_mxn AS FLOAT) AS price_mxn,
                   COUNT(CASE WHEN t.status = 'Vendido' THEN 1 END) AS tickets_sold,
                   ROUND((COUNT(CASE WHEN t.status = 'Vendido' THEN 1 END) / sc.capacity) * 100, 2) AS occupancy_rate_pct,
                   CAST(SUM(CASE WHEN t.status = 'Vendido' THEN s.price_mxn ELSE 0 END) AS FLOAT) AS total_revenue_mxn
            FROM showtimes s
            JOIN movies m ON s.movie_id = m.movie_id
            JOIN screens sc ON s.screen_id = sc.screen_id
            LEFT JOIN tickets t ON s.showtime_id = t.showtime_id
            GROUP BY s.showtime_id, m.title, sc.name, sc.capacity, s.price_mxn
            ORDER BY s.showtime_id ASC;
        """)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
