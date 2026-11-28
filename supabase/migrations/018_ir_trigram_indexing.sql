-- ==============================================================================
-- FitMe Migration 018: Information Retrieval (IR) Trigram Indexing
-- Enables pg_trgm for fast fuzzy food name matching, synonym lookups,
-- and instantaneous candidate retrieval on food_catalog and food_logs.
-- ==============================================================================

-- 1. Enable PostgreSQL Trigram Extension
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- 2. GIN Trigram indexes on food_catalog for sub-millisecond food name queries
CREATE INDEX IF NOT EXISTS idx_food_catalog_canonical_trgm 
    ON public.food_catalog 
    USING gin (canonical_name gin_trgm_ops);

CREATE INDEX IF NOT EXISTS idx_food_catalog_normalized_trgm 
    ON public.food_catalog 
    USING gin (normalized_name gin_trgm_ops);

-- 3. GIN Trigram index on food_logs for fast personalized historical dish lookup
CREATE INDEX IF NOT EXISTS idx_food_logs_food_name_trgm 
    ON public.food_logs 
    USING gin (food_name gin_trgm_ops);

-- 4. RPC Helper: search_food_catalog_ir
-- Rapid fuzzy candidate search returning similarity score for IR ranking
DROP FUNCTION IF EXISTS public.search_food_catalog_ir(text, float, int);
DROP FUNCTION IF EXISTS public.search_food_catalog_ir(text, double precision, integer);

CREATE OR REPLACE FUNCTION public.search_food_catalog_ir (
    p_query TEXT,
    similarity_threshold FLOAT DEFAULT 0.25,
    match_limit INT DEFAULT 10
)
RETURNS TABLE (
    id UUID,
    canonical_name TEXT,
    normalized_name TEXT,
    category TEXT,
    similarity FLOAT
)
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
BEGIN
    RETURN QUERY
    SELECT 
        fc.id,
        fc.canonical_name,
        fc.normalized_name,
        fc.category,
        GREATEST(
            similarity(fc.canonical_name, p_query),
            similarity(fc.normalized_name, p_query)
        )::FLOAT AS similarity
    FROM public.food_catalog fc
    WHERE fc.is_active IS TRUE
      AND (
          fc.canonical_name % p_query 
          OR fc.normalized_name % p_query
          OR similarity(fc.canonical_name, p_query) >= similarity_threshold
          OR similarity(fc.normalized_name, p_query) >= similarity_threshold
      )
    ORDER BY similarity DESC
    LIMIT match_limit;
END;
$$;

-- Grant permissions for authenticated app sessions and service role
GRANT EXECUTE ON FUNCTION public.search_food_catalog_ir TO authenticated;
GRANT EXECUTE ON FUNCTION public.search_food_catalog_ir TO service_role;

