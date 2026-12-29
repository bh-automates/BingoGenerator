const store = {
  key(name, tail) { return SAVED[name][0] + (tail || ''); },
  get(name, tail) {
    const [, def, ok] = SAVED[name];
    const fresh = () => def && typeof def === 'object' ? JSON.parse(JSON.stringify(def)) : def;   // a new copy each time
    try {
      const raw = localStorage.getItem(store.key(name, tail));
      if (raw === null) return fresh();
      const v = JSON.parse(raw);
      return (ok ? ok(v) : kind(v) === kind(def)) ? v : fresh();
    } catch (e) { return fresh(); }
  },
  set(name, v, tail) { try { localStorage.setItem(store.key(name, tail), JSON.stringify(v)); } catch (e) {} },
  del(name, tail) { try { localStorage.removeItem(store.key(name, tail)); } catch (e) {} }
};
