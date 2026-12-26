"""Emit a blank evidence sheet for the four-field 24-room research schedule. Site details always remain local."""
import sys,csv
header='plan field task_id action landing_floor trip_from trip_to room asset_ref permitted_scope_consent observed_load_date evidence_ref measured_clear_mm open_deg hinge_and_swing approach_depth_mm lateral_mm turn_diameter_mm profile_mm grade_percent yaw_deg heading gap_mm arrival_minus_departure_mm relevel_range_mm uncertainty_mm control_xyz_mm handle_or_button_type force_stroke_time latch_and_closure egress_people_privacy interlock_status safe_retreat_point both_rail_reserves room_capture_quality missing_area reason status release'.split()
out=csv.DictWriter(sys.stdout,header,lineterminator='\n')
out.writeheader()
n=0
def event(label,f,d,room=''):
    global n
    n+=1
    row=dict.fromkeys(header,'UNKNOWN')
    row.update(plan=plan,field=stage,task_id=n,action=label,landing_floor=d if label.endswith("button_and_exit") else f,trip_from=f,trip_to=d,room=room or 'UNASSIGNED',reason='no site evidence',status='UNAVAILABLE',release=0)
    out.writerow(row)
def ride(f,d):
    if f!=d:
        event('ordinary_call_and_board',f,d)
        event('ordinary_floor_button_and_exit',f,d)
for plan in ['mobile staffed','base staffed']:
    origin=1;visited=[]
    for stage,(a,b) in enumerate(((1,7),(8,14),(15,20),(21,24)),1):
        event('staging_and_return_path',origin,origin)
        for j in range(a,b+1):
            f=(j-1)//8+1;room='F%02d/R%02d'%(f,(j-1)%8+1)
            ride(origin,f)
            event('ordinary_door_enter',f,f,room);event('authorized_survey',f,f,room);event('ordinary_door_exit',f,f,room)
            visited.append(room);origin=f
        if stage==4 or plan=='base staffed':
            ride(origin,1);origin=1
        event('retreat_and_isolation',origin,origin)
    assert len(set(visited))==24 and origin==1
    event('authorized_export_only',origin,origin)
assert n==182

