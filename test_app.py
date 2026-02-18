import pytest
from unittest.mock import MagicMock, patch
import service
import main

# POZITIVNÍ A NEGATIVNÍ TEST VALIDACE
def test_validace_vstupu():
    # Pozitivní
    assert service.validate_task_data("Test", "Popis") is True
    # Negativní (prázdný název)
    with pytest.raises(ValueError):
        service.validate_task_data("", "Popis")

# TEST SMAZÁNÍ NEEXISTUJÍCÍHO ID
def test_smazani_neexistujiciho_id_logic():
    mock_conn = MagicMock()
    mock_cursor = mock_conn.cursor.return_value
    mock_cursor.rowcount = 0  # Simulujeme, že DB nic nesmazala
    
    result = service.delete_task_logic(mock_conn, 8888)
    assert result is False

# TEST CELÉHO TOKU PŘIDÁNÍ ÚKOLU PŘES UI
def test_ui_pridat_ukol_flow():
    mock_conn = MagicMock()
    # Mockujeme inputy uživatele
    with patch('builtins.input', side_effect=["Nový úkol", "Detailní popis"]):
        main.ui_pridat_ukol(mock_conn)
        # Ověříme, že UI vyvolalo commit v databázi
        assert mock_conn.commit.called