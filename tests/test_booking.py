import pytest
from booking import (
    calculate_total_price,
    apply_seasonal_discount,
    calculate_tax,
    calculate_final_price,
    get_price_category,
    format_booking_summary,
)


def test_calculate_total_price_returns_correct_value():
    """100 USD/night * 5 nights * 2 guests = 1000.0"""
    result = calculate_total_price(base_price=100.0, nights=5, guests=2)
    assert result == 1000.0


def test_apply_seasonal_discount_reduces_price_in_low_season():
    """January has a 15% discount: 1000 * (1 - 0.15) = 850.0"""
    result = apply_seasonal_discount(price=1000.0, month=1)
    assert result == 850.0


def test_apply_seasonal_discount_leaves_price_unchanged_in_peak_season():
    """July has no discount: 1000 * (1 - 0.0) = 1000.0"""
    result = apply_seasonal_discount(price=1000.0, month=7)
    assert result == 1000.0


def test_calculate_tax_returns_correct_amount_for_france():
    """France has a 20% tax rate: 500 * 0.20 = 100.0"""
    result = calculate_tax(price=500.0, country="france")
    assert result == 100.0


def test_calculate_tax_returns_correct_amount_for_japan():
    """Japan has a 10% tax rate: 200 * 0.10 = 20.0"""
    result = calculate_tax(price=200.0, country="japan")
    assert result == 20.0


def test_get_price_category_returns_budget_for_low_price():
    """$300 is under $500, so the category is 'budget'"""
    result = get_price_category(total_price=300.0)
    assert result == "budget"


def test_get_price_category_returns_mid_range_for_medium_price():
    """$1200 is between $500 and $2000, so the category is 'mid-range'"""
    result = get_price_category(total_price=1200.0)
    assert result == "mid-range"


def test_get_price_category_returns_luxury_for_high_price():
    """$3500 is over $2000, so the category is 'luxury'"""
    result = get_price_category(total_price=3500.0)
    assert result == "luxury"


# --- Edge case / error tests ---

def test_calculate_total_price_raises_value_error_when_nights_is_zero():
    """nights=0 is an invalid booking and should raise ValueError"""
    with pytest.raises(ValueError):
        calculate_total_price(base_price=100.0, nights=0, guests=2)


def test_calculate_total_price_raises_value_error_when_guests_is_zero():
    """guests=0 is an invalid booking and should raise ValueError"""
    with pytest.raises(ValueError):
        calculate_total_price(base_price=100.0, nights=5, guests=0)


def test_apply_seasonal_discount_raises_value_error_when_month_is_zero():
    """month=0 is out of range and should raise ValueError"""
    with pytest.raises(ValueError):
        apply_seasonal_discount(price=1000.0, month=0)


def test_apply_seasonal_discount_raises_value_error_when_month_is_thirteen():
    """month=13 is out of range and should raise ValueError"""
    with pytest.raises(ValueError):
        apply_seasonal_discount(price=1000.0, month=13)


def test_get_price_category_raises_value_error_for_negative_price():
    """A negative total price is invalid and should raise ValueError"""
    with pytest.raises(ValueError):
        get_price_category(total_price=-100.0)


def test_calculate_tax_raises_value_error_for_unknown_country():
    """An unrecognised country like 'mars' should raise ValueError, not return 0"""
    with pytest.raises(ValueError):
        calculate_tax(price=500.0, country="mars")


def test_format_booking_summary_returns_correctly_formatted_string():
    """Summary should include trip name, destination, total price, guests, and price per person"""
    result = format_booking_summary(
        trip_name="Paris Getaway",
        destination="France",
        total_price=1200.0,
        guests=2,
    )
    assert "Paris Getaway" in result
    assert "France" in result
    assert "$1200.00" in result
    assert "2" in result
    assert "$600.00" in result


# --- calculate_final_price ---

def test_calculate_final_price_returns_correct_value():
    """100 * 2 nights * 2 guests = 400; July has no discount; Japan tax 10% -> 440.0"""
    result = calculate_final_price(
        base_price=100.0, nights=2, guests=2, month=7, country="japan"
    )
    assert result == 440.0


def test_calculate_final_price_applies_discount_before_tax():
    """1000 total; January 15% off -> 850; France tax 20% = 170 -> 1020.0"""
    result = calculate_final_price(
        base_price=100.0, nights=5, guests=2, month=1, country="france"
    )
    assert result == 1020.0


def test_calculate_final_price_accepts_mixed_case_country():
    """Country lookup is case-insensitive, matching calculate_tax"""
    result = calculate_final_price(
        base_price=100.0, nights=2, guests=2, month=7, country="Japan"
    )
    assert result == 440.0


def test_calculate_final_price_matches_chained_function_calls():
    """The combined result equals calling the three functions separately"""
    total = calculate_total_price(base_price=120.0, nights=3, guests=4)
    discounted = apply_seasonal_discount(price=total, month=11)
    expected = round(discounted + calculate_tax(price=discounted, country="usa"), 2)
    result = calculate_final_price(
        base_price=120.0, nights=3, guests=4, month=11, country="usa"
    )
    assert result == expected


def test_calculate_final_price_raises_value_error_when_nights_is_zero():
    """nights=0 should raise ValueError"""
    with pytest.raises(ValueError):
        calculate_final_price(
            base_price=100.0, nights=0, guests=2, month=7, country="japan"
        )


def test_calculate_final_price_raises_value_error_when_guests_is_zero():
    """guests=0 should raise ValueError"""
    with pytest.raises(ValueError):
        calculate_final_price(
            base_price=100.0, nights=2, guests=0, month=7, country="japan"
        )


def test_calculate_final_price_raises_value_error_when_month_is_thirteen():
    """month=13 is out of range and should raise ValueError"""
    with pytest.raises(ValueError):
        calculate_final_price(
            base_price=100.0, nights=2, guests=2, month=13, country="japan"
        )


def test_calculate_final_price_raises_value_error_for_unknown_country():
    """An unrecognised country should raise ValueError"""
    with pytest.raises(ValueError):
        calculate_final_price(
            base_price=100.0, nights=2, guests=2, month=7, country="mars"
        )
