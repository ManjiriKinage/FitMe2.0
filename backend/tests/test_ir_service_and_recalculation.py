"""Unit tests for Information Retrieval (IR) Service and Tiered Recalculation."""
import uuid
import pytest
from unittest.mock import MagicMock, AsyncMock, patch

from app.services.ir_service import IRService
from app.services.image_analysis_service import ImageAnalysisService
from app.schemas.meal_scan import DetectedFoodItem


@pytest.fixture(autouse=True)
def mock_estimate_food_calories():
    """Safety guard: prevents any unmocked HTTP calls to Gemini API during tests."""
    with patch("app.services.food_ai.estimate_food_calories", new_callable=AsyncMock) as m:
        m.return_value = MagicMock(
            estimated_calories=200.0,
            protein_g=5.0,
            carbohydrates_g=30.0,
            fat_g=4.0
        )
        yield m


def test_ir_stemming():
    """Verifies stemming handles culinary plurals and endings."""
    assert IRService.stem_word("rotis") == "roti"
    assert IRService.stem_word("chapatis") == "chapati"
    assert IRService.stem_word("curries") == "curry"
    assert IRService.stem_word("samosas") == "samosa"
    assert IRService.stem_word("tomatoes") == "tomato"
    assert IRService.stem_word("potatoes") == "potato"
    assert IRService.stem_word("eggs") == "egg"


def test_ir_synonym_equivalence():
    """Verifies Indian culinary synonym resolution."""
    assert IRService.are_tokens_equivalent("bhindi", "okra")
    assert IRService.are_tokens_equivalent("okra", "bhindi")
    assert IRService.are_tokens_equivalent("bhendi", "okra")
    assert IRService.are_tokens_equivalent("aloo", "potato")
    assert IRService.are_tokens_equivalent("batata", "aloo")
    assert IRService.are_tokens_equivalent("chana", "chole")
    assert IRService.are_tokens_equivalent("dahi", "curd")
    assert IRService.are_tokens_equivalent("roti", "chapati")
    assert not IRService.are_tokens_equivalent("roti", "rice")


def test_ir_similarity_scoring():
    """Verifies F1 similarity calculation with synonyms and variations."""
    # Exact match
    assert IRService.calculate_ir_similarity("steamed rice", "steamed rice") == 1.0

    # Synonym match (bhindi masala vs okra masala)
    score_syn = IRService.calculate_ir_similarity("bhindi masala", "okra masala")
    assert score_syn >= 0.70

    # Plural vs singular with stop words
    score_plural = IRService.calculate_ir_similarity("2 hot rotis", "roti")
    assert score_plural >= 0.65

    # Completely different food
    score_diff = IRService.calculate_ir_similarity("paneer butter masala", "chicken salad")
    assert score_diff < 0.20


def test_find_best_match_in_logs():
    """Verifies matching query to past user meal logs."""
    past_logs = [
        {"food_name": "Yellow Dal Tadka", "quantity": 1.0, "estimated_calories": 180.0},
        {"food_name": "Aloo Methi Sabzi", "quantity": 1.0, "estimated_calories": 140.0},
        {"food_name": "Plain Roti", "quantity": 2.0, "estimated_calories": 160.0},
    ]

    # Query using synonym 'potato' for 'aloo'
    match = IRService.find_best_match_in_logs("Potato Methi", past_logs)
    assert match is not None
    assert match["food_name"] == "Aloo Methi Sabzi"
    assert match["estimated_calories"] == 140.0

    # Query with no match
    no_match = IRService.find_best_match_in_logs("Grilled Salmon", past_logs)
    assert no_match is None


@pytest.mark.asyncio
async def test_recalculate_tier1_user_history():
    """Tier 1: Recalculation uses past user logs with 0 AI tokens."""
    user_id = str(uuid.uuid4())
    mock_client = MagicMock()
    mock_client.table.return_value.select.return_value.eq.return_value.order.return_value.limit.return_value.execute.return_value = MagicMock(
        data=[
            {
                "food_name": "Batata Bhaji",
                "quantity": 1.0,
                "unit": "bowl",
                "estimated_calories": 150.0,
                "protein_g": 3.0,
                "carbohydrates_g": 24.0,
                "fat_g": 5.0,
                "food_id": "food-123",
                "profile_id": "prof-456"
            }
        ]
    )

    # User renames misdetected food to "Aloo Bhaji" and changes quantity to 2
    res = await ImageAnalysisService.recalculate_item_async(
        food_name="Aloo Bhaji",
        quantity=2.0,
        unit="bowl",
        user_id=user_id,
        client=mock_client
    )

    assert res.food_name == "Aloo Bhaji"
    assert res.quantity == 2.0
    assert res.nutrition_source == "user_history_ir"
    assert res.estimated_calories == 300.0  # 150.0 * 2
    assert res.protein_g == 6.0
    assert res.food_id == "food-123"


@pytest.mark.asyncio
async def test_recalculate_tier2_catalog():
    """Tier 2: Recalculation matches against food catalog when not in user history."""
    mock_client = MagicMock()
    # User history returns empty
    mock_client.table.return_value.select.return_value.eq.return_value.order.return_value.limit.return_value.execute.return_value = MagicMock(data=[])

    mock_matched = DetectedFoodItem(
        id="it-1",
        name="Chapati",
        category="flatbread",
        preparation="roasted",
        estimated_weight_g=70.0,
        serving_description="2 chapatis",
        serving_quantity=2.0,
        serving_unit="piece",
        estimated_calories=170.0,
        protein_g=5.5,
        carbohydrates_g=34.0,
        fat_g=1.5,
        confidence="high",
        assumptions=[],
        uncertainty=None,
        nutrition_source="food_catalog",
        food_id="cat-roti-001"
    )

    with patch.object(ImageAnalysisService, "match_and_calculate_item_nutrition", new_callable=AsyncMock, return_value=mock_matched):
        res = await ImageAnalysisService.recalculate_item_async(
            food_name="Chapati",
            quantity=2.0,
            unit="piece",
            user_id=str(uuid.uuid4()),
            client=mock_client
        )

    assert res.food_name == "Chapati"
    assert res.estimated_calories == 170.0
    assert res.nutrition_source == "food_catalog"
    assert res.food_id == "cat-roti-001"
