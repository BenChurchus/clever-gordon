-- Staged UK Parliament active parties
-- Source: members-api.parliament.uk

with source as (
    select * from {{ ref('raw_active_parties') }}
),

staged as (
    select
        party_id,
        party_name,
        abbreviation,
        house,
        case house
            when 1 then 'Commons'
            when 2 then 'Lords'
        end as house_name,
        background_colour,
        foreground_colour,
        is_lords_main_party,
        is_independent_party
    from source
)

select * from staged
