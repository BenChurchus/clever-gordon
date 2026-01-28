-- Staged Wikipedia polling data
-- Source: en.wikipedia.org/wiki/Opinion_polling_for_the_next_United_Kingdom_general_election

with source as (
    select * from {{ ref('raw_wikipedia_polls') }}
),

staged as (
    select
        poll_id,
        date_conducted,
        pollster,
        client,
        coalesce(area, 'GB') as area,
        sample_size::int as sample_size,

        -- Party vote shares
        lab_pct,
        con_pct,
        ref_pct,
        ld_pct,
        grn_pct,
        snp_pct,
        pc_pct,
        -- Clean others_pct - some MRP seat projections leak in as large numbers
        case when others_pct <= 100 then others_pct else null end as others_pct,

        -- Derived (handle 'Tie' as 0)
        case
            when lead = 'Tie' then 0
            when lead is null or lead = '' then null
            else try_cast(lead as int)
        end as lead,

        -- Metadata
        source_url,
        'wikipedia' as source
    from source
    where pollster is not null
      and pollster != ''
),

-- Deduplicate by poll_id (same poll can appear in multiple Wikipedia tables)
deduplicated as (
    select * from staged
    qualify row_number() over (partition by poll_id order by sample_size desc nulls last) = 1
)

select * from deduplicated
