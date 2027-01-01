"""Run after water.py and water_map.py. Existing rankings are read-only."""
import calendar
from fetch90 import ROOT, json, sites

PLANETS = {
    'jezero': {
        'context':'Past lake and rock-water interaction. Modern local ice not assessed.',
        'source':'https://www.nasa.gov/missions/mars-2020-perseverance/nasas-perseverance-makes-new-discoveries-in-mars-jezero-crater/',
        'ice_mass_fraction':None},
    'hadley': {
        'context':'Water measured in lunar volcanic glass is sample-scale evidence. No local ice estimate.',
        'source':'https://pmc.ncbi.nlm.nih.gov/articles/PMC4128269/',
        'sample_context':'https://ntrs.nasa.gov/citations/20070025090',
        'ice_mass_fraction':None}}


def summarize(row):
    snow = row.get('snow_depth_cm',[])
    rain = row.get('precip_mm_day',[])
    return dict(positive_snow_months=sum(v>0 for v in snow)
                if len(snow)==12 and None not in snow else None,
                estimated_precip_mm=round(sum(calendar.monthrange(2025,m)[1]*v
                    for m,v in enumerate(rain,1)),2)
                if len(rain)==12 and None not in rain else None)


def build():
    water = json.loads((ROOT/'water.json').read_text())
    maps = json.loads((ROOT/'water_map.json').read_text())
    ranks = json.loads((ROOT/'ranks90.json').read_text())
    rows = {}
    for k,y,x in sites():
        flags = [layer for layer,r in maps.items() if r['intersecting_shape_indices'][k]]
        rows[k] = dict(lat=y,lon=x,map_review=flags,**summarize(water[k]))
    reviews = {site:{step:[[i,k,rows[k]['map_review']] for i,(k,_) in enumerate(order,1)
                           if rows[k]['map_review']] for step,order in grids.items()}
               for site,grids in ranks.items()}
    return dict(paired=False,resource_score=None,planetary=PLANETS,
                scope='2025 grid-point snow and precipitation. Natural Earth map intersections within 12 km are review flags only. No groundwater or buried ice inference.',
                ranked_review=reviews,earth=rows)


if __name__ == '__main__':
    print(json.dumps(build(),allow_nan=False,indent=2))
