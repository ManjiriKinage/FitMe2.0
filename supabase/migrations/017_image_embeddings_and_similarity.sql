-- ==============================================================================
-- FitMe Migration 017: Gated Visual Vector Embeddings & Similarity Search
-- Enables pgvector, adds 128-dim visual embedding & single-item tracking columns,
-- and creates similarity search RPC function for cross-photo single food recognition.
-- ==============================================================================

-- 1. Enable pgvector extension (supported natively on Supabase Cloud)
CREATE EXTENSION IF NOT EXISTS vector;

-- 2. Add visual embedding vector and single-item classification columns to food_images
ALTER TABLE public.food_images 
    ADD COLUMN IF NOT EXISTS image_embedding vector(128),
    ADD COLUMN IF NOT EXISTS is_single_item BOOLEAN DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS items_count INTEGER DEFAULT 1;

-- 3. Create index for fast cosine similarity vector search
DO $$
BEGIN
    CREATE INDEX IF NOT EXISTS idx_food_images_embedding 
        ON public.food_images 
        USING ivfflat (image_embedding vector_cosine_ops)
        WITH (lists = 100);
EXCEPTION
    WHEN OTHERS THEN
        NULL;
END $$;

-- 4. RPC Function: match_similar_food_images
-- Drop existing signature first so return type alterations apply cleanly
DROP FUNCTION IF EXISTS public.match_similar_food_images(uuid, vector, double precision, integer);
DROP FUNCTION IF EXISTS public.match_similar_food_images(uuid, vector, float, int);
DROP FUNCTION IF EXISTS public.match_similar_food_images(uuid, vector);

-- Gated matching: Only matches against verified SINGLE-ITEM dishes with high similarity (>= 0.92)
CREATE OR REPLACE FUNCTION public.match_similar_food_images (
    p_user_id UUID,
    query_embedding vector(128),
    match_threshold FLOAT DEFAULT 0.92,
    match_count INT DEFAULT 1
)
RETURNS TABLE (
    id UUID,
    storage_path TEXT,
    label TEXT,
    detected_labels JSONB,
    detected_foods_json JSONB,
    original_ai_prediction_json JSONB,
    metadata JSONB,
    model_provider TEXT,
    model_version TEXT,
    analysis_version TEXT,
    is_single_item BOOLEAN,
    items_count INTEGER,
    similarity FLOAT
)
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
BEGIN
    RETURN QUERY
    SELECT
        fi.id,
        fi.storage_path,
        fi.label,
        fi.detected_labels,
        fi.detected_foods_json,
        fi.original_ai_prediction_json,
        fi.metadata,
        fi.model_provider,
        fi.model_version,
        fi.analysis_version,
        fi.is_single_item,
        fi.items_count,
        (1 - (fi.image_embedding <=> query_embedding))::FLOAT AS similarity
    FROM public.food_images fi
    WHERE fi.user_id = p_user_id
      AND fi.image_embedding IS NOT NULL
      AND fi.analysis_status = 'completed'
      AND (fi.is_single_item IS TRUE OR fi.items_count = 1)
      AND (1 - (fi.image_embedding <=> query_embedding)) >= match_threshold
    ORDER BY fi.image_embedding <=> query_embedding ASC
    LIMIT match_count;
END;
$$;

-- Grant execution permissions on the RPC function
GRANT EXECUTE ON FUNCTION public.match_similar_food_images TO authenticated;
GRANT EXECUTE ON FUNCTION public.match_similar_food_images TO service_role;
