-- Staged UK Parliament departments
-- Source: members-api.parliament.uk

with source as (
    select * from {{ ref('raw_departments') }}
),

staged as (
    select
        -- Composite key since same department can exist in Government and Opposition
        department_id || '_' || department_type as department_key,
        department_id,
        department_name,
        department_type,
        url
    from source
)

select * from staged
