-- Pollster dimension table
-- Combines BPC membership data with any other pollster sources

with bpc_pollsters as (
    select * from {{ ref('stg_bpc_pollsters') }}
),

final as (
    select
        pollster_id,
        pollster_name,
        representative_name as bpc_representative,
        phone as bpc_phone,
        is_current_member as is_bpc_member,
        is_founding_member as is_bpc_founding_member,
        is_mrs_member,

        -- Categorization
        case
            when is_founding_member then 'Founding Member'
            when is_current_member then 'Current Member'
            else 'Former Member'
        end as bpc_membership_status,

        source as data_source
    from bpc_pollsters
)

select * from final
