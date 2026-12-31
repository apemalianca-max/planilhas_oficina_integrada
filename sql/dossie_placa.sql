CREATE OR REPLACE FUNCTION public.normalizar_placa(p_placa text)
RETURNS text
LANGUAGE sql
IMMUTABLE
PARALLEL SAFE
SECURITY INVOKER
SET search_path = pg_catalog
AS $$
    SELECT regexp_replace(upper(COALESCE(p_placa, '')), '[^A-Z0-9]', '', 'g')
$$;

CREATE OR REPLACE FUNCTION public.dossie_data_segura(p_valor text)
RETURNS date
LANGUAGE plpgsql
IMMUTABLE
PARALLEL SAFE
SECURITY INVOKER
SET search_path = pg_catalog
AS $$
DECLARE
    valor text := NULLIF(BTRIM(p_valor), '');
BEGIN
    IF valor IS NULL THEN
        RETURN NULL;
    ELSIF valor ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}' THEN
        RETURN SUBSTRING(valor FROM 1 FOR 10)::date;
    ELSIF valor ~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}' THEN
        RETURN make_date(
            SUBSTRING(valor FROM 7 FOR 4)::integer,
            SUBSTRING(valor FROM 4 FOR 2)::integer,
            SUBSTRING(valor FROM 1 FOR 2)::integer
        );
    END IF;
    RETURN NULL;
EXCEPTION
    WHEN invalid_datetime_format OR datetime_field_overflow THEN
        RETURN NULL;
END;
$$;

CREATE OR REPLACE VIEW public.dossie_placa_historico
WITH (security_invoker = true)
AS
WITH linhas AS (
    SELECT
        id_os,
        NULLIF(
            public.normalizar_placa(
                COALESCE(
                    NULLIF(BTRIM(placa::text), ''),
                    NULLIF(BTRIM(placa_veiculo::text), '')
                )
            ),
            ''
        ) AS placa_normalizada,
        COALESCE(
            NULLIF(BTRIM(placa::text), ''),
            NULLIF(BTRIM(placa_veiculo::text), '')
        ) AS placa,
        NULLIF(BTRIM(nome_cliente::text), '') AS nome_cliente,
        NULLIF(
            BTRIM(
                COALESCE(NULLIF(BTRIM(marca::text), ''), '')
                || ' '
                || COALESCE(NULLIF(BTRIM(modelo::text), ''), '')
            ),
            ''
        ) AS veiculo,
        public.dossie_data_segura(data_entrada::text) AS data_os,
        CASE
            WHEN BTRIM(COALESCE(km::text, '')) ~ '^[0-9]+([.,][0-9]+)?$'
            THEN REPLACE(BTRIM(km::text), ',', '.')::numeric
        END AS km_linha,
        CASE
            WHEN BTRIM(COALESCE(valor_total::text, '')) ~ '^[+-]?[0-9]+([.,][0-9]+)?$'
            THEN REPLACE(BTRIM(valor_total::text), ',', '.')::numeric
            ELSE 0::numeric
        END AS valor_linha,
        NULLIF(BTRIM(descricao::text), '') AS descricao
    FROM public.oficina_os
),
por_os AS (
    SELECT
        id_os,
        placa_normalizada,
        MAX(placa) AS placa,
        MAX(nome_cliente) AS nome_cliente,
        MAX(veiculo) AS veiculo,
        MAX(data_os) AS data_os,
        MAX(km_linha) AS km_atual,
        COALESCE(SUM(valor_linha), 0::numeric) AS valor_os,
        STRING_AGG(DISTINCT descricao, ' | ') AS servicos
    FROM linhas
    WHERE placa_normalizada IS NOT NULL
    GROUP BY id_os, placa_normalizada
),
com_anterior AS (
    SELECT
        por_os.*,
        ROW_NUMBER() OVER ordem_cronologica AS numero_passagem,
        LAG(data_os) OVER ordem_cronologica AS data_anterior,
        LAG(km_atual) OVER ordem_cronologica AS km_anterior
    FROM por_os
    WINDOW ordem_cronologica AS (
        PARTITION BY placa_normalizada
        ORDER BY data_os NULLS FIRST, id_os
    )
),
com_delta AS (
    SELECT
        com_anterior.*,
        km_atual - km_anterior AS delta_km
    FROM com_anterior
)
SELECT
    id_os,
    placa_normalizada,
    placa,
    nome_cliente,
    veiculo,
    data_os,
    data_anterior,
    km_anterior,
    km_atual,
    delta_km,
    data_os - data_anterior AS dias_desde_anterior,
    valor_os,
    SUM(valor_os) OVER (
        PARTITION BY placa_normalizada
        ORDER BY data_os NULLS FIRST, id_os
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS valor_acumulado,
    servicos,
    CASE
        WHEN km_atual IS NULL THEN 'KM ausente'
        WHEN numero_passagem = 1 THEN 'Primeira passagem'
        WHEN km_anterior IS NULL THEN 'KM ausente'
        WHEN delta_km < 0 THEN 'Regressão do hodômetro'
        ELSE 'OK'
    END AS alerta_km
FROM com_delta;
