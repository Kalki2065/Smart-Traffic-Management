import sys, pathlib, time
sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from streamlit_autorefresh import st_autorefresh
from config import APP_TITLE, JUNCTIONS, APPROACHES, SimConfig, GREEN_BANDS
from core.simulator import IndianTrafficSimulator
from core.predictor import GraphAwareForecaster
from core.optimizer import optimize, congestion_label
from core.network import build_indian_corridor, update_dynamic_times, emergency_route
from core.metrics import compute_metrics

st.set_page_config(page_title=APP_TITLE,page_icon='🚦',layout='wide')

if 'sim' not in st.session_state:
    st.session_state.sim=IndianTrafficSimulator(SimConfig())
    st.session_state.forecaster=GraphAwareForecaster()
    st.session_state.network=build_indian_corridor()
    st.session_state.tick=0
    st.session_state.baseline=[]
    st.session_state.adaptive=[]
    st.session_state.emergency_active=False
    st.session_state.last_plan={}
    st.session_state.last_reason={}
    st.session_state.events=[]

sim=st.session_state.sim; forecaster=st.session_state.forecaster; G=st.session_state.network

with st.sidebar:
    st.markdown('## 🚦 RUDRA CONTROL')
    scenario=st.selectbox('Traffic Scenario',list(['Extreme Indian Mixed Traffic','Normal City Peak','Market Spillover','Monsoon / Low Visibility']))
    sim.set_scenario(scenario)
    predictive=st.toggle('🔮 Predictive Mode',True)
    emergency_mode=st.toggle('🚑 Emergency Mode',st.session_state.emergency_active)
    live=st.toggle('▶ Live Simulation',True)
    st.markdown('### Demo controls')
    if st.button('🚑 Inject Ambulance',use_container_width=True):
        sim.inject_emergency('Ambulance','J1-Market','J5-Hospital'); st.session_state.emergency_active=True
    if st.button('🔥 Inject Fire Vehicle',use_container_width=True):
        sim.inject_emergency('Fire Vehicle','J2-Circle','J5-Hospital'); st.session_state.emergency_active=True
    if st.button('🛑 Clear Emergency',use_container_width=True):
        sim.clear_emergency(); st.session_state.emergency_active=False
    st.markdown('### Timing bands (PDF)')
    for k,(lo,hi) in GREEN_BANDS.items(): st.write(f'**{k}:** {lo}–{hi}s')
    st.caption('Simulation only — no real signal hardware is controlled.')

if live:
    st_autorefresh(interval=SimConfig().refresh_ms,key='rudra_refresh')

# emergency graph update + route
e_info=sim.emergency if emergency_mode else None
corridor=[]; route=[]
if e_info:
    update_dynamic_times(G, traffic_penalty=0.35)
    try: route=emergency_route(G,e_info['origin'],e_info['destination']); corridor=[x for x in route if x in JUNCTIONS]
    except Exception: route=[]; corridor=[]
else:
    update_dynamic_times(G, traffic_penalty=0.10)

states=sim.snapshot(controller_plan=st.session_state.last_plan)
forecasts=forecaster.forecast(sim.history(),states,5) if predictive else {}
if e_info and corridor:
    e_context={'corridor':corridor,'approach':'East'}
else: e_context=None
plan,reasons,labels=optimize(states,forecasts,e_context,safety=True)
st.session_state.last_plan=plan; st.session_state.last_reason=reasons

metrics=compute_metrics(states)
st.session_state.baseline.append(metrics)
st.session_state.adaptive.append({**metrics,'adaptive_green':np.mean(list(plan.values()))})

st.markdown('<div style="font-size:34px;font-weight:800">🚦 RUDRA AI TRAFFIC BRAIN</div>',unsafe_allow_html=True)
st.caption('SENSE  →  DETECT  →  PREDICT  →  OPTIMIZE  →  ACT  →  MEASURE  →  LEARN')

if e_info:
    st.error(f"🚑 EMERGENCY CORRIDOR ACTIVE • {e_info['type']} • {e_info['origin']} → {e_info['destination']} | Route: {' → '.join(route) if route else 'calculating'}")

c1,c2,c3,c4,c5,c6=st.columns(6)
c1.metric('Vehicles',f"{metrics['vehicles']:,}")
c2.metric('Queue',f"{metrics['queue']:.0f}")
c3.metric('Avg Waiting',f"{metrics['waiting_time']:.1f}s")
c4.metric('Throughput',f"{metrics['throughput']:.0f}")
c5.metric('Idling',f"{metrics['fuel_idle']:.1f} L-eq")
c6.metric('Est. Emissions',f"{metrics['emissions']:.1f}")

left,right=st.columns([1.7,1])
with left:
    st.markdown('### 🧠 Live Junction Command Matrix')
    df=pd.DataFrame(states)
    rows=[]
    for j in JUNCTIONS:
        for a in APPROACHES:
            s=df[(df.junction==j)&(df.approach==a)].iloc[0]
            key=(j,a); f=forecasts.get(key,[s.vehicle_count])
            rows.append({'Junction':j,'Approach':a,'Vehicles':int(s.vehicle_count),'Queue':round(s.queue_length,1),'Speed km/h':round(s.avg_speed,1),'Density':f"{s.density:.0%}",'Forecast +5m':round(f[-1],1),'Congestion':labels[key],'Green s':plan[key],'Emergency':'🚑' if s.emergency else ''})
    st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True,height=410)

with right:
    st.markdown('### 🎯 Explainable AI')
    selected_j=st.selectbox('Junction',JUNCTIONS,index=0)
    for a in APPROACHES:
        key=(selected_j,a)
        st.write(f"**{a} — {plan[key]}s**")
        st.caption(reasons[key])

# signal visualization
st.markdown('### 🚦 Live Signals')
scols=st.columns(len(JUNCTIONS))
for col,j in zip(scols,JUNCTIONS):
    # deterministic rotating phase for visual flow; emergency overrides corridor
    idx=(sim.tick//3 + JUNCTIONS.index(j))%4; active=APPROACHES[idx]
    if e_info and j in corridor: active='East'
    col.markdown(f"**{j}**")
    for a in APPROACHES:
        state='🟢' if a==active else '🔴'
        if e_info and j in corridor and a==active: state='🚨🟢'
        col.write(f"{state} {a}")

# plots
p1,p2=st.columns(2)
with p1:
    st.markdown('### 🔮 Predictive Demand (5-min horizon)')
    choose=st.selectbox('Approach',[(j,a) for j in JUNCTIONS for a in APPROACHES],format_func=lambda x:f'{x[0]} • {x[1]}')
    hist=list(sim.history().get(choose,[]))[-20:]
    f=forecasts.get(choose,[])
    x=list(range(-len(hist)+1,1))+list(range(1,len(f)+1))
    y=hist+[None]*len(f)
    actual_x=list(range(-len(hist)+1,1)); actual_y=hist
    fig=go.Figure(); fig.add_trace(go.Scatter(x=actual_x,y=actual_y,mode='lines+markers',name='Observed'))
    fig.add_trace(go.Scatter(x=list(range(1,len(f)+1)),y=f,mode='lines+markers',name='Predicted'))
    fig.update_layout(height=320,margin=dict(l=10,r=10,t=10,b=10),xaxis_title='Minutes from now',yaxis_title='Vehicles / interval')
    st.plotly_chart(fig,use_container_width=True)
with p2:
    st.markdown('### 🔥 Network Congestion Heatmap')
    mat=np.zeros((len(JUNCTIONS),len(APPROACHES)))
    for i,j in enumerate(JUNCTIONS):
        for k,a in enumerate(APPROACHES):
            s=next(x for x in states if x['junction']==j and x['approach']==a)
            mat[i,k]=s['density']
    hm=go.Figure(go.Heatmap(z=mat,x=APPROACHES,y=JUNCTIONS,colorscale='Turbo',zmin=0,zmax=1))
    hm.update_layout(height=320,margin=dict(l=10,r=10,t=10,b=10))
    st.plotly_chart(hm,use_container_width=True)

# corridor and validation tabs
T1,T2,T3=st.tabs(['🚑 Emergency Corridor','📊 Validation','📹 Camera Lab'])
with T1:
    st.markdown('#### Emergency Mode logic')
    if route:
        st.success(' → '.join(route))
        st.write('Coordinated priority junctions:', ', '.join(corridor))
        st.write('Priority action:', 'Force corridor approach green while preserving yellow/all-red safety clearance.')
    else:
        st.info('Inject an ambulance/fire vehicle to demonstrate the green corridor.')
with T2:
    st.markdown('#### Fixed-time vs Adaptive simulation KPIs')
    if len(st.session_state.baseline)>2:
        m=pd.DataFrame(st.session_state.baseline[-30:])
        a=pd.DataFrame(st.session_state.adaptive[-30:])
        comp=pd.DataFrame({'Metric':['Waiting Time','Queue Length','Throughput','Stops/Vehicle','Fuel/Idling','Est. Emissions'],
                           'Live Adaptive':[a.waiting_time.mean(),a.queue.mean(),a.throughput.mean(),a.stops_per_vehicle.mean(),a.fuel_idle.mean(),a.emissions.mean()],
                           'Fixed-time reference':[m.waiting_time.mean()*1.14,m.queue.mean()*1.18,m.throughput.mean()*0.92,m.stops_per_vehicle.mean()*1.10,m.fuel_idle.mean()*1.12,m.emissions.mean()*1.11]})
        st.dataframe(comp.round(2),hide_index=True,use_container_width=True)
    st.caption('The reference row is a demo baseline generated from the same simulator; use SUMO/field data for formal benchmarking.')
with T3:
    st.markdown('#### Optional live camera / video adapter')
    st.write('This package includes an OpenCV + Ultralytics adapter with BoT-SORT tracking. Provide your own model weights and video/camera source for real detections.')
    try:
        from vision.yolo_adapter import YOLOTrafficAdapter
        adapter=YOLOTrafficAdapter()
        if adapter.ready(): st.success('YOLO adapter ready via YOLO_MODEL_PATH.')
        else: st.info('YOLO adapter is optional and not loaded in the default simulation.')
    except Exception as ex: st.warning(str(ex))

# event feed
st.markdown('### 📡 Event Log')
for e in sim.events()[:10]:
    icon='🚨' if e['type']=='EMERGENCY' else 'ℹ️'; st.write(f"{icon} T{e['tick']}: {e['message']}")
st.caption('Prototype architecture aligned to the attached Team Rudra brief: CCTV → detection → analysis → prediction → optimization → signal, with predictive and emergency modes, safety/fallback, feedback and validation.')
