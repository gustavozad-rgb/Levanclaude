"""Tests for DataNormalizer."""
from datetime import datetime

import pytest

from src.models.enums import AuctionStatus, PropertyType
from src.scrapers.parsers.data_normalizer import DataNormalizer


class TestPriceNormalization:
    """Test price normalization."""

    def test_normalize_price_standard_format(self):
        """Test standard R$ format."""
        assert DataNormalizer.normalize_price("R$ 100.000,00") == 100000.0
        assert DataNormalizer.normalize_price("R$ 1.500.000,50") == 1500000.5

    def test_normalize_price_simple(self):
        """Test simple number format."""
        assert DataNormalizer.normalize_price("100000") == 100000.0
        assert DataNormalizer.normalize_price("50000.5") == 50000.5

    def test_normalize_price_thousand_suffix(self):
        """Test thousand suffix."""
        assert DataNormalizer.normalize_price("100 mil") == 100000.0
        assert DataNormalizer.normalize_price("1,5 mil") == 1500.0

    def test_normalize_price_million_suffix(self):
        """Test million suffix."""
        assert DataNormalizer.normalize_price("1 milhão") == 1000000.0
        assert DataNormalizer.normalize_price("2,5 milhões") == 2500000.0

    def test_normalize_price_none(self):
        """Test None and empty values."""
        assert DataNormalizer.normalize_price(None) is None
        assert DataNormalizer.normalize_price("") is None
        assert DataNormalizer.normalize_price("invalid") is None


class TestAddressNormalization:
    """Test address normalization."""

    def test_normalize_address_full(self):
        """Test full address with all components."""
        result = DataNormalizer.normalize_address(
            "Rua A, 123, São Paulo, SP 01310-100"
        )
        assert result["address"] == "Rua A, 123, São Paulo"
        assert result["city"] == "São Paulo"
        assert result["state"] == "SP"
        assert result["zipcode"] == "01310-100"

    def test_normalize_address_partial(self):
        """Test partial address."""
        result = DataNormalizer.normalize_address("Rua B, 456, Rio de Janeiro, RJ")
        assert result["city"] == "Rio de Janeiro"
        assert result["state"] == "RJ"
        assert result["zipcode"] is None

    def test_normalize_address_empty(self):
        """Test empty address."""
        result = DataNormalizer.normalize_address("")
        assert result["address"] is None
        assert result["city"] is None


class TestDateNormalization:
    """Test date normalization."""

    def test_normalize_date_portuguese_format(self):
        """Test Portuguese date format."""
        result = DataNormalizer.normalize_date("15 de julho de 2024")
        assert result == datetime(2024, 7, 15)

    def test_normalize_date_slash_format(self):
        """Test slash format."""
        result = DataNormalizer.normalize_date("15/07/2024")
        assert result == datetime(2024, 7, 15)

    def test_normalize_date_iso_format(self):
        """Test ISO format."""
        result = DataNormalizer.normalize_date("2024-07-15")
        assert result == datetime(2024, 7, 15)

    def test_normalize_date_invalid(self):
        """Test invalid date."""
        assert DataNormalizer.normalize_date("invalid") is None
        assert DataNormalizer.normalize_date("") is None


class TestStatusNormalization:
    """Test status normalization."""

    def test_normalize_status_active(self):
        """Test active status variations."""
        assert DataNormalizer.normalize_status("Ativo") == AuctionStatus.ACTIVE
        assert DataNormalizer.normalize_status("em andamento") == AuctionStatus.ACTIVE
        assert (
            DataNormalizer.normalize_status("Licitação Aberta")
            == AuctionStatus.ACTIVE
        )

    def test_normalize_status_finished(self):
        """Test finished status variations."""
        assert DataNormalizer.normalize_status("Finalizado") == AuctionStatus.FINISHED
        assert DataNormalizer.normalize_status("Encerrado") == AuctionStatus.FINISHED

    def test_normalize_status_cancelled(self):
        """Test cancelled status."""
        assert DataNormalizer.normalize_status("Cancelado") == AuctionStatus.CANCELLED

    def test_normalize_status_unknown(self):
        """Test unknown status defaults to scheduled."""
        assert (
            DataNormalizer.normalize_status("unknown status")
            == AuctionStatus.SCHEDULED
        )


class TestPropertyTypeNormalization:
    """Test property type normalization."""

    def test_normalize_property_type_residential(self):
        """Test residential property types."""
        assert (
            DataNormalizer.normalize_property_type("Casa")
            == PropertyType.RESIDENTIAL
        )
        assert (
            DataNormalizer.normalize_property_type("Apartamento")
            == PropertyType.RESIDENTIAL
        )
        assert (
            DataNormalizer.normalize_property_type("Sobrado")
            == PropertyType.RESIDENTIAL
        )

    def test_normalize_property_type_commercial(self):
        """Test commercial property types."""
        assert (
            DataNormalizer.normalize_property_type("Loja")
            == PropertyType.COMMERCIAL
        )
        assert (
            DataNormalizer.normalize_property_type("Sala comercial")
            == PropertyType.COMMERCIAL
        )

    def test_normalize_property_type_land(self):
        """Test land property types."""
        assert (
            DataNormalizer.normalize_property_type("Terreno")
            == PropertyType.LAND
        )
        assert (
            DataNormalizer.normalize_property_type("Lote") == PropertyType.LAND
        )

    def test_normalize_property_type_unknown(self):
        """Test unknown property type."""
        assert DataNormalizer.normalize_property_type("Unknown") is None


class TestAreaExtraction:
    """Test area extraction."""

    def test_extract_area_m2_standard(self):
        """Test standard area extraction."""
        assert DataNormalizer.extract_area_m2("65 m²") == 65.0
        assert DataNormalizer.extract_area_m2("120m2") == 120.0
        assert DataNormalizer.extract_area_m2("150,50 m²") == 150.5

    def test_extract_area_m2_invalid(self):
        """Test invalid area."""
        assert DataNormalizer.extract_area_m2("sem área") is None
        assert DataNormalizer.extract_area_m2("") is None


class TestNumberExtraction:
    """Test number extraction."""

    def test_extract_number_quartos(self):
        """Test bedroom extraction."""
        assert DataNormalizer.extract_number("2 quartos", "quartos") == 2
        assert DataNormalizer.extract_number("3 quartos", "quartos") == 3

    def test_extract_number_banheiros(self):
        """Test bathroom extraction."""
        assert DataNormalizer.extract_number("2 banheiros", "banheiros") == 2

    def test_extract_number_invalid(self):
        """Test invalid number extraction."""
        assert DataNormalizer.extract_number("sem quartos", "quartos") is None
        assert DataNormalizer.extract_number("", "quartos") is None


class TestTextCleaning:
    """Test text cleaning."""

    def test_clean_text_whitespace(self):
        """Test whitespace cleaning."""
        assert DataNormalizer.clean_text("  texto  com   espaços  ") == "texto com espaços"

    def test_clean_text_html_entities(self):
        """Test HTML entity cleaning."""
        assert DataNormalizer.clean_text("texto&nbsp;aqui") == "texto aqui"
        assert (
            DataNormalizer.clean_text("Caf&eacute;") == "Caf&eacute;"
        )  # Non-standard entity

    def test_clean_text_empty(self):
        """Test empty text cleaning."""
        assert DataNormalizer.clean_text("") == ""
        assert DataNormalizer.clean_text(None) == ""
