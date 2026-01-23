-- Staged British Polling Council pollsters
-- Source: britishpollingcouncil.org

with source as (
    select * from {{ ref('raw_bpc_pollsters') }}
),

staged as (
    select
        pollster_id,
        pollster_name,
        representative_name,
        phone,
        is_current_member,
        is_founding_member,
        is_mrs_member,
        source
    from source
)

select * from staged
