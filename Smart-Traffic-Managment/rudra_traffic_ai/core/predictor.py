import numpy as np
from sklearn.ensemble import GradientBoostingRegressor

class GraphAwareForecaster:
    """Fast demo forecaster.

    It learns next-step vehicle demand from lagged demand, time-of-day and
    neighbor pressure. This is intentionally lightweight so the entire demo
    can run on a normal student laptop. It is a prototype analogue of the
    PDF's advanced spatio-temporal forecasting direction, not a claim of a
    production ST-GNN model.
    """
    def __init__(self, seed=42):
        self.model=GradientBoostingRegressor(random_state=seed,n_estimators=120,max_depth=3,learning_rate=0.05,loss='huber')
        self.ready=False
        self._train_demo_model(seed)

    def _train_demo_model(self, seed):
        rng=np.random.default_rng(seed); X=[]; y=[]
        for _ in range(7000):
            lag=rng.uniform(5,150); lag2=max(1,lag+rng.normal(0,14)); lag5=max(1,lag+rng.normal(0,28))
            neighbor=rng.uniform(0,160); speed=rng.uniform(5,45); minute=rng.uniform(0,1439)
            phase=np.sin(2*np.pi*minute/1440); rush=np.exp(-((minute-540)/130)**2)+np.exp(-((minute-1080)/150)**2)
            target=max(2,0.48*lag+0.22*lag2+0.08*lag5+0.11*neighbor+18*rush-0.33*speed+4*phase+rng.normal(0,5))
            X.append([lag,lag2,lag5,neighbor,speed,minute, rush]); y.append(target)
        self.model.fit(np.asarray(X),np.asarray(y)); self.ready=True

    def forecast(self, history_map, states, horizon=5):
        by={(s['junction'],s['approach']):s for s in states}
        keys=list(by)
        result={}
        for key in keys:
            h=list(history_map.get(key,[]))
            current=float(by[key]['vehicle_count'])
            if len(h)<5: h=[current]*5
            others=[]
            j=key[0]
            for k,v in by.items():
                if k[0]!=j: others.append(v['vehicle_count'])
            neighbor=float(np.mean(others)) if others else current
            vals=[]; seq=h[-5:]
            for step in range(1,horizon+1):
                lag=seq[-1]; lag2=seq[-2] if len(seq)>1 else lag; lag5=seq[-5] if len(seq)>4 else seq[0]
                minute=(step*60 + len(h)*15)%1440; rush=np.exp(-((minute-540)/130)**2)+np.exp(-((minute-1080)/150)**2)
                x=np.array([[lag,lag2,lag5,neighbor,by[key]['avg_speed'],minute,rush]])
                pred=float(max(1,self.model.predict(x)[0]))
                vals.append(round(pred,1)); seq.append(pred)
        return result
