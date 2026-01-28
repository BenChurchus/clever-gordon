-- Fact table for polling data
-- Grain: poll_id / party_code / subgroup
-- Unpivots wide poll data into normalized party-level observations

with polls as (
    select * from {{ ref('stg_wikipedia_polls') }}
),

-- Unpivot party percentages into rows
unpivoted as (
    select
        poll_id,
        date_conducted,
        pollster,
        client,
        area,
        sample_size,
        source,
        'LAB' as party_code,
        'all_adults' as subgroup,
        lab_pct as vote_share_pct
    from polls
    where lab_pct is not null

    union all

    select
        poll_id,
        date_conducted,
        pollster,
        client,
        area,
        sample_size,
        source,
        'CON' as party_code,
        'all_adults' as subgroup,
        con_pct as vote_share_pct
    from polls
    where con_pct is not null

    union all

    select
        poll_id,
        date_conducted,
        pollster,
        client,
        area,
        sample_size,
        source,
        'REF' as party_code,
        'all_adults' as subgroup,
        ref_pct as vote_share_pct
    from polls
    where ref_pct is not null

    union all

    select
        poll_id,
        date_conducted,
        pollster,
        client,
        area,
        sample_size,
        source,
        'LD' as party_code,
        'all_adults' as subgroup,
        ld_pct as vote_share_pct
    from polls
    where ld_pct is not null

    union all

    select
        poll_id,
        date_conducted,
        pollster,
        client,
        area,
        sample_size,
        source,
        'GRN' as party_code,
        'all_adults' as subgroup,
        grn_pct as vote_share_pct
    from polls
    where grn_pct is not null

    union all

    select
        poll_id,
        date_conducted,
        pollster,
        client,
        area,
        sample_size,
        source,
        'SNP' as party_code,
        'all_adults' as subgroup,
        snp_pct as vote_share_pct
    from polls
    where snp_pct is not null

    union all

    select
        poll_id,
        date_conducted,
        pollster,
        client,
        area,
        sample_size,
        source,
        'PC' as party_code,
        'all_adults' as subgroup,
        pc_pct as vote_share_pct
    from polls
    where pc_pct is not null

    union all

    select
        poll_id,
        date_conducted,
        pollster,
        client,
        area,
        sample_size,
        source,
        'OTH' as party_code,
        'all_adults' as subgroup,
        others_pct as vote_share_pct
    from polls
    where others_pct is not null
),

final as (
    select
        -- Composite key
        {{ dbt_utils.generate_surrogate_key(['poll_id', 'party_code', 'subgroup']) }} as fact_poll_key,

        -- Foreign keys
        poll_id,
        party_code,
        subgroup,

        -- Poll context
        date_conducted,
        pollster,
        client,
        area,
        sample_size,

        -- Measure
        vote_share_pct,

        -- Metadata
        source
    from unpivoted
)

select * from final
