-- Staged UK Parliament members (MPs and Lords)
-- Source: members-api.parliament.uk

with source as (
    select * from {{ ref('raw_members') }}
),

staged as (
    select
        member_id,
        name_list_as,
        name_display,
        name_full_title,
        name_address_as,
        gender,
        party_id,
        party_name,
        house,
        case house
            when 1 then 'Commons'
            when 2 then 'Lords'
        end as house_name,
        membership_from,
        membership_from_id,
        membership_start_date::date as membership_start_date,
        thumbnail_url
    from source
)

select * from staged
