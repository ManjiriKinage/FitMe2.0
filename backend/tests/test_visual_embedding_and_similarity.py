"""Unit tests for Visual Feature Embedding and Cross-Photo Food Similarity Search.

Verifies:
1. VisualEmbeddingService extracts a 128-dim L2-normalized vector.
2. Similar food photos (e.g. two photos of Chapati) produce >= 85% cosine similarity.
3. Completely different food photos (e.g. Chapati vs Green Salad) produce low similarity (< 75%).
4. check_similar_image_cache identifies matching food records from user history.
5. process_meal_image_scan reuses previous meal analysis on visual similarity match.
"""
import io
import math
import uuid
import base64
import pytest
from unittest.mock import MagicMock
from PIL import Image

from app.services.visual_embedding_service import VisualEmbeddingService, SIMILARITY_MATCH_THRESHOLD
from app.services.image_analysis_service import ImageAnalysisService
from app.schemas.meal_scan import DetectedFoodItem


def create_colored_image_bytes(r: int, g: int, b: int, width: int = 200, height: int = 200) -> bytes:
    """Helper to create a solid/patterned image in memory."""
    img = Image.new("RGB", (width, height), color=(r, g, b))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def test_visual_embedding_extraction_and_normalization():
    """Embedding should be exactly 128-dimensional and L2-normalized."""
    img_bytes = create_colored_image_bytes(190, 140, 90)  # Wheat/Chapati hue
    embedding = VisualEmbeddingService.extract_embedding(img_bytes, dims=128)

    assert len(embedding) == 128
    l2_norm = math.sqrt(sum(x * x for x in embedding))
    assert abs(l2_norm - 1.0) < 1e-3, f"Expected unit norm 1.0, got {l2_norm}"


def test_similar_food_high_cosine_similarity():
    """Two different photos of chapati (different dimensions & lighting) should have >= 85% similarity."""
    # Chapati Photo 1: standard golden wheat color (300x300)
    chapati_1 = create_colored_image_bytes(195, 145, 95, 300, 300)
    vec1 = VisualEmbeddingService.extract_embedding(chapati_1)

    # Chapati Photo 2: slightly darker crust / warmer lighting (450x450)
    chapati_2 = create_colored_image_bytes(185, 138, 90, 450, 450)
    vec2 = VisualEmbeddingService.extract_embedding(chapati_2)

    sim = VisualEmbeddingService.cosine_similarity(vec1, vec2)
    assert sim >= SIMILARITY_MATCH_THRESHOLD, f"Expected similarity >= {SIMILARITY_MATCH_THRESHOLD}, got {sim}"


def test_different_foods_low_cosine_similarity():
    """Chapati vs Green Salad should have significantly lower similarity (< 75%)."""
    chapati = create_colored_image_bytes(195, 145, 95)
    salad = create_colored_image_bytes(40, 160, 40)  # Green vegetable color

    vec_chapati = VisualEmbeddingService.extract_embedding(chapati)
    vec_salad = VisualEmbeddingService.extract_embedding(salad)

    sim = VisualEmbeddingService.cosine_similarity(vec_chapati, vec_salad)
    assert sim < 0.75, f"Expected similarity < 0.75 for different foods, got {sim}"


def test_check_similar_image_cache_direct():
    """
    Directly tests check_similar_image_cache:
    Verifies that when Supabase returns a similar meal (>= 85%), it extracts and returns the match.
    """
    user_id = str(uuid.uuid4())
    stored_embedding = [0.1] * 128
    query_embedding = [0.1] * 128

    mock_client = MagicMock()
    mock_client.rpc.return_value.execute.return_value = MagicMock(
        data=[
            {
                "id": str(uuid.uuid4()),
                "user_id": user_id,
                "label": "Lunch Plate Scan - Chapati",
                "image_embedding": stored_embedding,
                "detected_labels": ["chapati", "roti"],
                "detected_foods_json": [
                    {
                        "id": "it-1",
                        "name": "Chapati",
                        "serving_quantity": 2.0,
                        "serving_unit": "roti",
                        "estimated_weight_g": 80.0,
                        "estimated_calories": 208.0,
                        "protein_g": 6.0,
                        "carbohydrates_g": 40.0,
                        "fat_g": 2.5
                    }
                ],
                "similarity": 0.942
            }
        ]
    )

    match = ImageAnalysisService.check_similar_image_cache(
        client=mock_client,
        user_id=user_id,
        visual_embedding=query_embedding,
        threshold=0.85
    )

    assert match is not None
    assert match["similarity"] == 0.942
    assert "Chapati" in match["label"]


@pytest.mark.asyncio
async def test_process_meal_image_scan_single_item_similarity_cache_hit():
    """Single-item food scan reuses cache when visual similarity >= 0.92, saving vision tokens."""
    user_id = str(uuid.uuid4())
    img_bytes = create_colored_image_bytes(190, 140, 90)
    b64_str = base64.b64encode(img_bytes).decode("utf-8")

    mock_client = MagicMock()
    mock_client.storage.from_.return_value.create_signed_url.return_value = {"signedURL": "https://signed.url/chapati.jpg"}

    # Visual similarity RPC returns single-item Chapati match
    mock_client.rpc.return_value.execute.return_value = MagicMock(
        data=[
            {
                "id": str(uuid.uuid4()),
                "user_id": user_id,
                "label": "Lunch Plate Scan - Chapati",
                "storage_path": "photos/user/chapati.jpg",
                "detected_labels": ["Chapati"],
                "is_single_item": True,
                "items_count": 1,
                "detected_foods_json": [
                    {
                        "id": "it-1",
                        "name": "Chapati",
                        "serving_quantity": 2.0,
                        "serving_unit": "piece",
                        "estimated_weight_g": 70.0,
                        "estimated_calories": 160.0,
                        "protein_g": 5.0,
                        "carbohydrates_g": 32.0,
                        "fat_g": 1.5,
                        "confidence": "high"
                    }
                ],
                "similarity": 0.945
            }
        ]
    )

    from unittest.mock import patch
    with patch.object(ImageAnalysisService, "check_duplicate_image_cache", return_value=None):
        result = await ImageAnalysisService.process_meal_image_scan(
            client=mock_client,
            user_id=user_id,
            image_base64=b64_str,
            mime_type="image/jpeg",
            meal_type="lunch"
        )

    assert result.is_cached_analysis is True
    assert result.visual_similarity_score == 0.945
    assert len(result.foods) == 1
    assert result.foods[0].name == "Chapati"
    assert "visual vector similarity" in result.cache_hit_savings


@pytest.mark.asyncio
async def test_process_meal_image_scan_multi_item_plate_bypasses_similarity():
    """Multi-item plate never reuses visual similarity cache; it always routes to vision decomposition."""
    user_id = str(uuid.uuid4())
    img_bytes = create_colored_image_bytes(190, 140, 90)
    b64_str = base64.b64encode(img_bytes).decode("utf-8")

    mock_client = MagicMock()
    mock_client.table.return_value.insert.return_value.execute.return_value = MagicMock(data=[])

    # Visual similarity RPC returns a multi-item plate (e.g. 2 Roti + Bhindi Masala)
    # The gated routing must reject this and route to fresh analysis.
    mock_client.rpc.return_value.execute.return_value = MagicMock(
        data=[
            {
                "id": str(uuid.uuid4()),
                "user_id": user_id,
                "label": "Lunch Plate Scan - Roti and Bhindi",
                "storage_path": "photos/user/multi.jpg",
                "detected_labels": ["Roti", "Bhindi Masala"],
                "is_single_item": False,
                "items_count": 2,
                "detected_foods_json": [
                    {
                        "id": "it-1",
                        "name": "Roti",
                        "serving_quantity": 2.0,
                        "serving_unit": "piece",
                        "estimated_weight_g": 70.0,
                        "estimated_calories": 160.0
                    },
                    {
                        "id": "it-2",
                        "name": "Bhindi Masala",
                        "serving_quantity": 1.0,
                        "serving_unit": "bowl",
                        "estimated_weight_g": 150.0,
                        "estimated_calories": 140.0
                    }
                ],
                "similarity": 0.93
            }
        ]
    )

    from unittest.mock import patch, AsyncMock
    mock_detected = [
        DetectedFoodItem(
            id="it-1",
            name="Roti",
            category="flatbread",
            preparation="roasted",
            estimated_weight_g=70.0,
            serving_description="2 rotis",
            serving_quantity=2.0,
            serving_unit="piece",
            estimated_calories=160.0,
            protein_g=5.0,
            carbohydrates_g=32.0,
            fat_g=1.5,
            confidence="high",
            assumptions=["Home cooked"],
            uncertainty=None
        )
    ]

    with patch.object(ImageAnalysisService, "check_duplicate_image_cache", return_value=None), \
         patch.object(ImageAnalysisService, "upload_image_to_storage", return_value=("photos/test.jpg", "https://signed.url")), \
         patch.object(ImageAnalysisService, "analyze_plate_image", new_callable=AsyncMock, return_value=([], None, {"prompt_tokens": 100, "completion_tokens": 50})), \
         patch.object(ImageAnalysisService, "match_and_calculate_item_nutrition", new_callable=AsyncMock, return_value=mock_detected[0]):

        result = await ImageAnalysisService.process_meal_image_scan(
            client=mock_client,
            user_id=user_id,
            image_base64=b64_str,
            mime_type="image/jpeg",
            meal_type="lunch"
        )

    # Must NOT be marked as cached analysis from similarity hit
    assert result.is_cached_analysis is False

