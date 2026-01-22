-- Staged UK Parliament government and opposition posts
-- Source: members-api.parliament.uk

with source as (
    select * from {{ ref('raw_posts') }}
),

staged as (
    select
        post_id,
        post_name,
        post_type,
        hansard_name,
        cabinet_rank,
        department_id,
        holder_member_id,
        holder_name,
        holder_party,
        start_date::date as start_date
    from source
    where holder_member_id is not null  -- Only posts with current holders
)

select * from staged
