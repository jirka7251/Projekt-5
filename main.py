import mysql.connector
from mysql.connector import Error
from datetime import datetime

# --- DATABÁZOVÁ LOGIKA ---

def pripojeni_db():
    """Vytvoří připojení k MySQL databázi."""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',       # Uprav podle svého nastavení
            password='heslo',  # Uprav podle svého nastavení
            database='task_manager_db'
        )
        return connection
    except Error as e:
        print(f"Chyba při připojování k databázi: {e}")
        return None

def vytvoreni_tabulky():
    """Vytvoří tabulku 'ukoly', pokud neexistuje."""
    conn = pripojeni_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ukoly (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nazev VARCHAR(255) NOT NULL,
                popis TEXT NOT NULL,
                stav ENUM('Nezahájeno', 'Probíhá', 'Hotovo') DEFAULT 'Nezahájeno',
                datum_vytvoreni DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()

# --- FUNKCE PROGRAMU ---

def pridat_ukol():
    nazev = input("Zadejte název úkolu: ").strip()
    popis = input("Zadejte popis úkolu: ").strip()

    if not nazev or not popis:
        print("Chyba: Název i popis jsou povinné údaje!")
        return

    conn = pripojeni_db()
    if conn:
        cursor = conn.cursor()
        query = "INSERT INTO ukoly (nazev, popis) VALUES (%s, %s)"
        cursor.execute(query, (nazev, popis))
        conn.commit()
        print("Úkol byl úspěšně uložen do databáze.")
        cursor.close()
        conn.close()

def zobrazit_ukoly(filtr=True):
    """Zobrazí úkoly. Pokud filtr=True, zobrazí jen Nezahájeno a Probíhá."""
    conn = pripojeni_db()
    if conn:
        cursor = conn.cursor(dictionary=True)
        if filtr:
            query = "SELECT * FROM ukoly WHERE stav IN ('Nezahájeno', 'Probíhá')"
        else:
            query = "SELECT * FROM ukoly"
            
        cursor.execute(query)
        rows = cursor.fetchall()
        
        if not rows:
            print("\nSeznam úkolů je prázdný.")
        else:
            print("\nID | Název | Stav | Popis")
            print("-" * 50)
            for row in rows:
                print(f"{row['id']} | {row['nazev']} | {row['stav']} | {row['popis'][:30]}...")
        
        cursor.close()
        conn.close()
        return rows

def aktualizovat_ukol():
    ukoly = zobrazit_ukoly(filtr=False)
    if not ukoly: return

    try:
        ukol_id = int(input("\nZadejte ID úkolu pro aktualizaci: "))
        existuje = any(u['id'] == ukol_id for u in ukoly)
        
        if not existuje:
            print("Chyba: Úkol s tímto ID neexistuje.")
            return

        print("Vyberte nový stav: 1. Probíhá, 2. Hotovo")
        volba_stavu = input("Vaše volba: ")
        novy_stav = "Probíhá" if volba_stavu == "1" else "Hotovo" if volba_stavu == "2" else None

        if not novy_stav:
            print("Neplatná volba stavu.")
            return

        conn = pripojeni_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE ukoly SET stav = %s WHERE id = %s", (novy_stav, ukol_id))
        conn.commit()
        print(f"Úkol {ukol_id} byl aktualizován na stav: {novy_stav}")
        cursor.close()
        conn.close()
    except ValueError:
        print("Chyba: Musíte zadat číselné ID.")

def odstranit_ukol():
    zobrazit_ukoly(filtr=False)
    try:
        ukol_id = int(input("\nZadejte ID úkolu, který chcete TRVALE smazat: "))
        
        conn = pripojeni_db()
        cursor = conn.cursor()
        # Ověření existence
        cursor.execute("SELECT id FROM ukoly WHERE id = %s", (ukol_id,))
        if not cursor.fetchone():
            print("Chyba: Toto ID neexistuje.")
            return

        potvrzeni = input(f"Opravdu smazat úkol {ukol_id}? (ano/ne): ").lower()
        if potvrzeni == 'ano':
            cursor.execute("DELETE FROM ukoly WHERE id = %s", (ukol_id,))
            conn.commit()
            print("Úkol byl odstraněn.")
        
        cursor.close()
        conn.close()
    except ValueError:
        print("Chyba: Zadejte platné číslo.")

# --- HLAVNÍ MENU ---

def hlavni_menu():
    vytvoreni_tabulky()
    while True:
        print("\n--- DATABASE TASK MANAGER ---")
        print("1. Přidat úkol")
        print("2. Zobrazit úkoly (aktivní)")
        print("3. Aktualizovat stav úkolu")
        print("4. Odstranit úkol")
        print("5. Ukončit program")
        
        volba = input("Vyberte možnost (1-5): ")
        
        if volba == "1": pridat_ukol()
        elif volba == "2": zobrazit_ukoly()
        elif volba == "3": aktualizovat_ukol()
        elif volba == "4": odstranit_ukol()
        elif volba == "5": break
        else: print("Neplatná volba, zkuste to znovu.")

if __name__ == "__main__":
    hlavni_menu()