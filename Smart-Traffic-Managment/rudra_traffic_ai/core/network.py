import networkx as nx


def build_indian_corridor():
    G=nx.DiGraph()
    # A stylized urban network for demonstration; node names are fictional.
    nodes={
        'J1-Market':(0,1),'J2-Circle':(1,1),'J3-Station':(2,1),'J4-Bus Stand':(3,1),'J5-Hospital':(4,1),
        'J2-East':(1,2),'J3-North':(2,2),'J4-East':(3,2)
    }
    G.add_nodes_from(nodes)
    for a,b in [('J1-Market','J2-Circle'),('J2-Circle','J3-Station'),('J3-Station','J4-Bus Stand'),('J4-Bus Stand','J5-Hospital')]:
        G.add_edge(a,b,length_km=1.2,base_speed=30,time=2.4)
        G.add_edge(b,a,length_km=1.2,base_speed=30,time=2.4)
    G.add_edge('J2-Circle','J2-East',length_km=.8,base_speed=25,time=1.9); G.add_edge('J2-East','J3-Station',length_km=1.0,base_speed=24,time=2.5)
    G.add_edge('J3-Station','J3-North',length_km=.7,base_speed=22,time=1.9); G.add_edge('J3-North','J4-Bus Stand',length_km=1.0,base_speed=22,time=2.7)
    G.add_edge('J4-Bus Stand','J4-East',length_km=.8,base_speed=23,time=2.1); G.add_edge('J4-East','J5-Hospital',length_km=1.1,base_speed=25,time=2.6)
    nx.set_node_attributes(G,nodes,'xy')
    return G


def update_dynamic_times(G, traffic_penalty=0.0):
    for u,v,d in G.edges(data=True):
        d['time']=d['length_km']/max(8,d['base_speed']*(1-traffic_penalty)) * 60
    return G


def emergency_route(G, origin, destination):
    return nx.shortest_path(G,origin,destination,weight='time')
