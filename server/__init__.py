import os
from typing import Any
from ayon_server.addons import BaseServerAddon
from ayon_server.lib.postgres import Postgres

# --- 1. BRAKUJĄCY IMPORT ---
from .server import get_desks_endpoint, reserve_desk_endpoint

class DeskReservationAddon(BaseServerAddon):
    name = "desks"
    title = "desks reservation" 
    version = "2.0.1"
    
    frontend_scopes: dict[str, Any] = {
        "dashboard": {"Presence": "tab"}
    }

    async def setup(self) -> None:
        await self.init_database_schema()
        
        # --- 2. BRAKUJĄCA REJESTRACJA W FASTAPI ---
        self.add_endpoint("/v1/list", get_desks_endpoint, method="GET")
        self.add_endpoint("/v1/reserve", reserve_desk_endpoint, method="POST")

    async def init_database_schema(self) -> None:
        query = """
        CREATE TABLE IF NOT EXISTS public.desks_reservations (
            id SERIAL PRIMARY KEY,
            user_name VARCHAR(255) NOT NULL,
            reservation_date DATE NOT NULL,
            desk_id VARCHAR(50), 
            is_remote BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT unique_user_date UNIQUE (user_name, reservation_date),
            CONSTRAINT unique_desk_date UNIQUE (desk_id, reservation_date),
            CONSTRAINT check_desk_or_remote CHECK (
                (is_remote = TRUE AND desk_id IS NULL) OR 
                (is_remote = FALSE AND desk_id IS NOT NULL)
            ),
            CONSTRAINT fk_ayon_user FOREIGN KEY (user_name) 
                REFERENCES public.users(name) ON DELETE CASCADE
        );
        """
        try:
            await Postgres.execute(query)
            print("[Desks Addon] Tabela obecności/rezerwacji zainicjalizowana pomyślnie.")
        except Exception as e:
            print(f"[Desks Addon] Błąd podczas inicjalizacji bazy danych: {e}")