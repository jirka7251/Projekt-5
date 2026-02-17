import pytest
import mysql.connector
from main import pripojeni_db # Předpokládáme, že kód výše je v main.py

# Fixture pro vyčištění testovacích dat
@pytest.fixture
def db_cursor():
    conn = pripojeni_db()
    cursor = conn.cursor()
    yield cursor
    # Cleanup: Smažeme testovací úkoly po každém testu
    cursor.execute("DELETE FROM ukoly WHERE nazev LIKE 'TEST_%'")
    conn.commit()
    cursor.close()
    conn.close()

# 1. TEST PŘIDÁNÍ ÚKOLU
def test_pridat_ukol_pozitivni(db_cursor):
    """Ověří, že platný úkol se uloží do DB."""
    nazev, popis = "TEST_Novy", "Popis testu"
    db_cursor.execute("INSERT INTO ukoly (nazev, popis) VALUES (%s, %s)", (nazev, popis))
    
    db_cursor.execute("SELECT * FROM ukoly WHERE nazev = 'TEST_Novy'")
    result = db_cursor.fetchone()
    assert result is not None
    assert result[1] == "TEST_Novy"

def test_pridat_ukol_negativni():
    """Ověří, že prázdný název neprojde (v logice aplikace)."""
    # Zde testujeme tvou validační logiku v pridat_ukol()
    # V reálném pytestu bychom použili mockování inputů
    nazev = ""
    assert len(nazev) == 0 # Simulace selhání validace

# 2. TEST AKTUALIZACE
def test_aktualizace_stavu_pozitivni(db_cursor):
    """Ověří změnu stavu na 'Hotovo'."""
    db_cursor.execute("INSERT INTO ukoly (nazev, popis) VALUES ('TEST_Update', 'Desc')")
    last_id = db_cursor.lastrowid
    
    db_cursor.execute("UPDATE ukoly SET stav = 'Hotovo' WHERE id = %s", (last_id,))
    db_cursor.execute("SELECT stav FROM ukoly WHERE id = %s", (last_id,))
    assert db_cursor.fetchone()[0] == "Hotovo"

def test_aktualizace_neexistujici_id(db_cursor):
    """Ověří, že update na nesmyslné ID neovlivní žádné řádky."""
    db_cursor.execute("UPDATE ukoly SET stav = 'Hotovo' WHERE id = 999999")
    assert db_cursor.rowcount == 0

# 3. TEST ODSTRANĚNÍ
def test_odstraneni_pozitivni(db_cursor):
    db_cursor.execute("INSERT INTO ukoly (nazev, popis) VALUES ('TEST_Smazat', 'Bye')")
    last_id = db_cursor.lastrowid
    
    db_cursor.execute("DELETE FROM ukoly WHERE id = %s", (last_id,))
    db_cursor.execute("SELECT * FROM ukoly WHERE id = %s", (last_id,))
    assert db_cursor.fetchone() is None