def validate_task_data(nazev: str, popis: str):
    """Ověří, zda nejsou vstupy prázdné. Vyhazuje výjimku pro testování."""
    if not nazev.strip() or not popis.strip():
        raise ValueError("Název i popis jsou povinné údaje!")
    return True

def get_tasks_logic(conn, only_active=True):
    """Vrátí seznam úkolů z DB. Filtrování probíhá zde."""
    cursor = conn.cursor(dictionary=True)
    if only_active:
        cursor.execute("SELECT * FROM ukoly WHERE stav IN ('Nezahájeno', 'Probíhá')")
    else:
        cursor.execute("SELECT * FROM ukoly")
    return cursor.fetchall()

def update_status_logic(conn, task_id: int, new_status: str):
    """Aktualizuje stav a vrací True, pokud úkol existoval."""
    cursor = conn.cursor()
    cursor.execute("UPDATE ukoly SET stav = %s WHERE id = %s", (new_status, task_id))
    conn.commit()
    return cursor.rowcount > 0

def delete_task_logic(conn, task_id: int):
    """Smaže úkol a vrací True/False pro UI a testy."""
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ukoly WHERE id = %s", (task_id,))
    conn.commit()
    return cursor.rowcount > 0