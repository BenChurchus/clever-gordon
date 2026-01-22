-- Staged UK Parliament constituencies
-- Source: members-api.parliament.uk

with source as (
    select * from {{ ref('raw_constituencies') }}
),

staged as (
    select
        constituency_id,
        constituency_name,
        constituency_start_date::date as constituency_start_date,
        null::date as constituency_end_date,  -- All current constituencies have null end dates
        member_id,
        member_name,
        member_full_title,
        member_gender,
        party_id,
        party_name,
        party_abbreviation,
        true as is_current_constituency  -- All 650 are current constituencies
    from source
)

select * from staged
