from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import FileResponse
from mysql.connector import Error
from app.database import get_db_connection
from app.schemas import TicketCreate
from app.config import API_KEY

app = FastAPI(
    title="CineMax Operations & BI API",
    description="Production-ready REST API backed by normalized MySQL schema with anti-overbooking constraints and real-time BI endpoints.",
    version="1.0.0"
)

def verify_api_key(x_api_key: str = Header(..., description="API Key required for write operations")):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API Key")

@app.get("/", include_in_schema=False)
def root():
    return FileResponse("frontend/index.html")

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "online", "database": "connected"}

@app.get("/api/v1/movies", tags=["Operations"])
def get_movies(rating: str = None):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        if rating:
            cursor.execute("SELECT * FROM movies WHERE rating = %s", (rating,))
        else:
            cursor.execute("SELECT * FROM movies")
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

@app.post("/api/v1/tickets", tags=["Operations"], dependencies=[Depends(verify_api_key)])
def issue_ticket(ticket: TicketCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO tickets (ticket_id, showtime_id, customer_id, seat, status) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(sql, (ticket.ticket_id, ticket.showtime_id, ticket.customer_id, ticket.seat, ticket.status))
        conn.commit()
        return {"status": "created", "ticket_id": ticket.ticket_id, "seat": ticket.seat}
    except Error as e:
        conn.rollback()
        if e.errno == 1062:
            raise HTTPException(status_code=409, detail=f"Overbooking prevented: Seat {ticket.seat} is already taken for showtime {ticket.showtime_id}.")
        if e.errno == 1452:
            raise HTTPException(status_code=400, detail="Referential integrity error: Invalid showtime_id or customer_id.")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()

@app.get("/api/v1/bi/showtime-performance", tags=["Business Intelligence"])
def get_bi_showtime_performance():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        sql = """
            SELECT 
                s.showtime_id,
                m.title AS movie,
                sc.name AS screen,
                sc.capacity,
                COUNT(CASE WHEN t.status = 'Vendido' THEN 1 END) AS tickets_sold,
                ROUND((COUNT(CASE WHEN t.status = 'Vendido' THEN 1 END) / sc.capacity) * 100, 2) AS occupancy_rate_pct,
                SUM(CASE WHEN t.status = 'Vendido' THEN s.price_mxn ELSE 0 END) AS total_revenue_mxn
            FROM showtimes s
            JOIN movies m ON s.movie_id = m.movie_id
            JOIN screens sc ON s.screen_id = sc.screen_id
            LEFT JOIN tickets t ON s.showtime_id = t.showtime_id
            GROUP BY s.showtime_id, m.title, sc.name, sc.capacity;
        """
        cursor.execute(sql)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
