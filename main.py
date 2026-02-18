import service
from database import get_connection, initialize_db

def ui_pridat_ukol(conn):
    nazev = input("Zadejte název: ").strip()
    popis = input("Zadejte popis: ").strip()
    try:
        service.validate_task_data(nazev, popis)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO ukoly (nazev, popis) VALUES (%s, %s)", (nazev, popis))
        conn.commit()
        print("Úkol byl úspěšně přidán.")
    except ValueError as e:
        print(f"Chyba validace: {e}")

def ui_zobrazit_ukoly(conn, filtr=True):
    tasks = service.get_tasks_logic(conn, only_active=filtr)
    if not tasks:
        print("\nSeznam úkolů je prázdný.")
    else:
        print("\nID | NÁZEV | STAV")
        print("-" * 30)
        for t in tasks:
            print(f"{t['id']} | {t['nazev']} | {t['stav']}")
    return tasks

def ui_aktualizovat_ukol(conn):
    ui_zobrazit_ukoly(conn, filtr=False)
    try:
        tid = int(input("\nZadejte ID úkolu k aktualizaci: "))
        print("Nový stav: 1. Probíhá, 2. Hotovo")
        s = "Probíhá" if input("Volba: ") == "1" else "Hotovo"
        if service.update_status_logic(conn, tid, s):
            print("Stav úkolu byl aktualizován.")
        else:
            print("Chyba: Úkol s tímto ID neexistuje.")
    except ValueError:
        print("Chyba: Zadejte platné číslo ID.")

def ui_odstranit_ukol(conn):
    ui_zobrazit_ukoly(conn, filtr=False)
    try:
        tid = int(input("\nZadejte ID úkolu ke smazání: "))
        if service.delete_task_logic(conn, tid):
            print("Úkol byl trvale odstraněn.")
        else:
            print("Chyba: Úkol s tímto ID neexistuje.")
    except ValueError:
        print("Chyba: Neplatný formát ID.")

def hlavni_menu():
    try:
        conn = get_connection()
        initialize_db(conn)
        while True:
            print("\n--- MENU ---")
            print("1. Přidat | 2. Zobrazit | 3. Aktualizovat | 4. Smazat | 5. Konec")
            v = input("Vyberte (1-5): ")
            if v == "1": ui_pridat_ukol(conn)
            elif v == "2": ui_zobrazit_ukoly(conn)
            elif v == "3": ui_aktualizovat_ukol(conn)
            elif v == "4": ui_odstranit_ukol(conn)
            elif v == "5": break
        conn.close()
    except Exception as e:
        print(f"Kritická chyba aplikace: {e}")

if __name__ == "__main__":
    hlavni_menu()