#!/usr/bin/env python3
"""Import financial data from CSV file."""
import csv
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.app.config import get_settings
from src.models.database import FinancialMovement
from src.models.enums import MovementType, Responsible

settings = get_settings()


def parse_movement_type(movement_str: str) -> MovementType:
    """Parse movement type from string."""
    if "APORTE" in movement_str:
        return MovementType.APORTE
    elif "PAGAMENTO LEVAN" in movement_str:
        return MovementType.PAGAMENTO_LEVAN
    else:
        return MovementType.PAGAMENTO_CLIENTE


def parse_responsible(responsible_str: str) -> Responsible:
    """Parse responsible from string."""
    if responsible_str.lower() == "thales":
        return Responsible.THALES
    else:
        return Responsible.EMPRESA


def import_csv(csv_file: str):
    """Import financial data from CSV file."""
    engine = create_engine(settings.database_url)
    Session = sessionmaker(bind=engine)
    db = Session()

    try:
        with open(csv_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                try:
                    date = datetime.strptime(row["Data"], "%d/%m/%Y")
                    balance = float(row["Saldo LEVAN-THALES"].replace(",", "."))
                    value = float(row["Valor R$"].replace(",", "."))

                    movement = FinancialMovement(
                        date=date,
                        asset=row["Ativo"],
                        movement_type=parse_movement_type(row["Tipo de Movimento"]),
                        description=row["Descrição"],
                        responsible=parse_responsible(row["Responsável"]),
                        value=value,
                        balance=balance,
                        notes=None,
                        extra_data=None,
                    )
                    db.add(movement)
                    count += 1
                except Exception as e:
                    print(f"⚠️  Error importing row: {row}")
                    print(f"   Error: {e}")
                    continue

            db.commit()
            print(f"✅ Successfully imported {count} financial movements!")

    except FileNotFoundError:
        print(f"❌ File not found: {csv_file}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python import_financial_data.py <csv_file>")
        sys.exit(1)

    csv_file = sys.argv[1]
    import_csv(csv_file)
