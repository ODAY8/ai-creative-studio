
import sqlite3


def init_db():
    connection = sqlite3.connect("ai_studio.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS generation_jobs (
            job_id TEXT PRIMARY KEY,
            prompt TEXT NOT NULL,
            width INTEGER NOT NULL,
            height INTEGER NOT NULL,
            status TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_job(job_id, prompt, width, height, status):
    connection = sqlite3.connect("ai_studio.db")
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO generation_jobs
        (job_id, prompt, width, height, status)
        VALUES (?, ?, ?, ?, ?)
    """, (job_id, prompt, width, height, status))

    connection.commit()
    connection.close()


def get_all_jobs():
    connection = sqlite3.connect("ai_studio.db")


    connection.row_factory = sqlite3.Row


    cursor = connection.cursor()

    cursor.execute("SELECT * FROM generation_jobs")
    rows = cursor.fetchall()
    jobs = [dict(row) for row in rows]
   

    connection.close()
    return jobs

def get_job_by_id(job_id):
    connection = sqlite3.connect("ai_studio.db")
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM generation_jobs WHERE job_id = ?",
        (job_id,)
    )

    row = cursor.fetchone()

    connection.close()
    return dict(row) if row else None
def update_job_status(job_id, status):
    connection = sqlite3.connect("ai_studio.db")
    cursor = connection.cursor()
    cursor.execute(
    "UPDATE generation_jobs SET status = ? WHERE job_id = ?",
    (status, job_id)
    )
    connection.commit()
    connection.close()



# Test our database
if __name__ == "__main__":
    init_db()

    save_job(
        "job_0015",
        "A futuristic city",
        1024,
        1024,
        "pending"
    )

    print(get_all_jobs())
