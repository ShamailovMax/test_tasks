create or replace view public.v_common_info_new as
with bike_parkings as (
	select
		'Велопарковок' as indicator_type,
		count(*) as cnt
	from public.bike_parking_cleaned
),
gyms as (
	select
		'Спортзалов' as indicator_type,
		count(*) as cnt
	from public.cleaned_sport_gyms
	where address ilike '%2%'
),
dog_areas as (
	select
		'Площадок для собак' as indicator_type,
		count(*) as cnt
	from public.cleaned_dog_walking_areas
	where lighting = true
),
adm_areas_population as (
	select
		concat("округ",  ' ', 'популяция') as indicator_type,
		sum("население_2024") as cnt
	from public.moscow_districts
	group by 1
),
full_population as (
	select 
		'Население общее' as indicator_type,
		sum("население_2024") as cnt
	from public.moscow_districts
),
integral_index as (
    with bp as (
        select 
        	count(*) as bike_count 
        from public.bike_parking_cleaned
    ),
    gm as (
        select 
        	count(*) as gym_count 
        from public.cleaned_sport_gyms 
        where address ilike '%2%'
    ),
    dg as (
        select 
        	count(*) as dog_area_count 
        from public.cleaned_dog_walking_areas 
        where lighting = true
    ),
    pop as (
        select 
        	sum("население_2024") as total_population 
        from public.moscow_districts
    )
    select 
        'Интегральный индекс' as indicator_type,
        (bp.bike_count + gm.gym_count + dg.dog_area_count) * 1000 / pop.total_population as cnt
    from bp, gm, dg, pop
)
select * from bike_parkings
union all
select * from gyms
union all
select * from dog_areas
union all
select * from adm_areas_population
union all
select * from full_population
union all
select * from integral_index
;