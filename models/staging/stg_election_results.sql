-- Staged UK Parliament election results
-- Source: members-api.parliament.uk

with source as (
    select * from {{ ref('raw_election_results') }}
),

staged as (
    select
        constituency_id,
        constituency_name,
        election_id,
        election_date::date as election_date,
        election_title,
        electorate,
        turnout,
        round((turnout::numeric / nullif(electorate, 0) * 100)::numeric, 1) as turnout_pct,
        majority,
        result_type,
        is_notional,
        winner_name,
        winner_votes,
        round((winner_vote_share * 100)::numeric, 1) as winner_vote_share_pct,
        winner_party_id,
        winner_party_name
    from source
)

select * from staged
