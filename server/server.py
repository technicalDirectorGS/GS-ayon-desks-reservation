from fastapi import APIRouter, HTTPException
# USUNIĘTO Depends - nie będzie nam już psuć krwi
from pydantic import BaseModel, validator, root_validator
from datetime import date

# Importujemy TYLKO CurrentUser
from ayon_server.api.dependencies import CurrentUser
from ayon_server.lib.postgres import Postgres  

class ReserveRequest(BaseModel):
    desk_id: str | None = None
    is_remote: bool = True
    reservation_date: date

    @validator("reservation_date")
    def validate_reservation_date(cls, v):
        if v < date.today():
            raise ValueError("Reservation date cannot be in the past.")
        return v

    @root_validator
    def check_logic(cls, values):
        is_remote = values.get("is_remote")
        desk_id = values.get("desk_id")
        
        if is_remote and desk_id is not None:
            raise ValueError("Remote reservation cannot have a desk assigned.")
        if not is_remote and desk_id is None:
            raise ValueError("In-office reservation must have a desk assigned.")
        return values

# ==========================================
# ENDPOINTY
# ==========================================

async def get_desks_endpoint():
    query = """SELECT id, desk_id, user_name, reservation_date, is_remote
     FROM public.desks_reservations
     WHERE reservation_date >= CURRENT_DATE"""
    records = await Postgres.fetch(query)
    return [
        {
            "id": record["id"],
            "desk_id": record["desk_id"],
            "user_name": record["user_name"],
            "date": record["reservation_date"],
            "is_remote": record["is_remote"]
        }
        for record in records
    ]

# TUTAJ JEST TA MAGIA:
async def reserve_desk_endpoint(
    request: ReserveRequest,
    user: CurrentUser  # <--- TYLKO TYLE. Czysty, nowoczesny Python.
):
    """Zapisuje lub aktualizuje status pracownika na dany dzień."""
    
    query = """
        INSERT INTO public.desks_reservations (user_name, reservation_date, desk_id, is_remote)
        VALUES ($1, $2, $3, $4)
        ON CONFLICT (user_name, reservation_date) 
        DO UPDATE SET 
            desk_id = EXCLUDED.desk_id,
            is_remote = EXCLUDED.is_remote
    """
    
    try:
        await Postgres.execute(
            query, 
            user.name, 
            request.reservation_date, 
            request.desk_id, 
            request.is_remote
        )
        
        status_msg = "pracę zdalną" if request.is_remote else f"biurko {request.desk_id}"
        return {
            "status": "success", 
            "message": f"Zapisano {status_msg} na dzień {request.reservation_date}."
        }
        
    except Exception as e:
        error_str = str(e).lower()
        
        if "unique_desk_date" in error_str:
            raise HTTPException(
                status_code=400, 
                detail="To biurko jest już zajęte w tym dniu przez kogoś innego."
            )
            
        print(f"[Desks Addon] Błąd bazy: {e}")
        raise HTTPException(status_code=500, detail="Wewnętrzny błąd serwera.")