-- Staged UK Parliament departments
-- Source: members-api.parliament.uk

with source as (
    select * from {{ ref('raw_departments') }}
),

staged as (
    select
        department_id,
        department_name,
        department_type,
        url
    from source
)

select * from staged
