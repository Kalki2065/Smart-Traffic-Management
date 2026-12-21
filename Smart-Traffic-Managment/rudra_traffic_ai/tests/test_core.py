from config import GREEN_BANDS
from core.optimizer import congestion_label, optimize
from core.network import build_indian_corridor, emergency_route

def test_bands_match_pdf():
    assert GREEN_BANDS['Low']==(10,15)
    assert GREEN_BANDS['Very High']==(45,60)

def test_optimizer_bounds():
    states=[{'junction':'J1-Market','approach':'North','vehicle_count':90,'queue_length':100,'avg_speed':8,'density':.8,'arrival_rate':100,'waiting_time':150,'gap_seconds':2.1},
            {'junction':'J1-Market','approach':'East','vehicle_count':10,'queue_length':4,'avg_speed':40,'density':.1,'arrival_rate':8,'waiting_time':5,'gap_seconds':3.5}]
    plan,_,_=optimize(states,{},None)
    assert all(10 <= x <= 60 for x in plan.values())

def test_route():
    G=build_indian_corridor(); r=emergency_route(G,'J1-Market','J5-Hospital')
    assert r[0]=='J1-Market' and r[-1]=='J5-Hospital'
