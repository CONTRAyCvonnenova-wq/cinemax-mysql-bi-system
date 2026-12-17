from fastapi import FastAPI
import mysql.connector

app = FastAPI(title="CineMax Operations & BI API")

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="tu_password",
        database="cinemax_ops"
    )

@app.get("/api/v1/reports/occupancy")
def get_occupancy_report():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT s.showtime_id, m.title, sc.name AS screen,
               COUNT(CASE WHEN t.status = 'Vendido' THEN 1 END) AS sold,
               SUM(CASE WHEN t.status = 'Vendido' THEN s.price_mxn ELSE 0 END) AS revenue_mxn
        FROM showtimes s
        JOIN movies m ON s.movie_id = m.movie_id
        JOIN screens sc ON s.screen_id = sc.screen_id
        LEFT JOIN tickets t ON s.showtime_id = t.showtime_id
        GROUP BY s.showtime_id, m.title, sc.name;
    """
    cursor.execute(query)
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"status": "success", "data": results}
