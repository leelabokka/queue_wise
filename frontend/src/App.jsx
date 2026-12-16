
import React, { useEffect, useState, createContext, useContext } from "react";
import { Routes, Route, Link, Navigate, useNavigate, useParams } from "react-router-dom";
import { apiFetch, saveTokens, clearTokens, getAccessToken, todayISO } from "./api";

const AuthContext = createContext(null);
const useAuth = () => useContext(AuthContext);

function App() {
  const [user, setUser] = useState(null), [loaded, setLoaded] = useState(false);

  const refresh = async () => {
    if (!getAccessToken()) {
      setUser(null);
      setLoaded(true);
      return;
    }
    try {
      const { data } = await apiFetch("/api/users/profile/");
      setUser(data);
    } catch {
      clearTokens();
      setUser(null);
    } finally {
      setLoaded(true);
    }
  };

  useEffect(() => { refresh(); }, []);

  const logout = async () => {
    try {
      await apiFetch("/api/users/logout/", {
        method: "POST",
        body: JSON.stringify({
          refresh: (await import("js-cookie")).default.get("refresh_token")
        })
      });
    } catch {}
    clearTokens();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, setUser, loaded, refresh, logout }}>
      <header>
        <Link className="brand" to="/services">QueueWise<span>●</span></Link>
        <nav>
          <Link to="/services">Services</Link>
          {user && <Link to="/bookings">My bookings</Link>}
          {user?.is_staff_member && <Link to="/counter">Counter</Link>}
          {user ? (
            <button className="linkbtn" onClick={logout}>Logout</button>
          ) : (
            <>
              <Link to="/login">Login</Link>
              <Link className="navcta" to="/register">Create account</Link>
            </>
          )}
        </nav>
      </header>

      <main>
        <Routes>
          <Route path="/" element={<Navigate to="/services" />} />
          <Route path="/services" element={<Services />} />
          <Route path="/services/:id" element={<ServiceDetail />} />
          <Route path="/services/:id/book" element={<Guard><Book /></Guard>} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/bookings" element={<Guard><Bookings /></Guard>} />
          <Route path="/bookings/:id" element={<Guard><BookingDetail /></Guard>} />
          <Route path="/counter/*" element={<StaffGuard><Counter /></StaffGuard>} />
          <Route path="*" element={<h2>Page not found</h2>} />
        </Routes>
      </main>

      <footer>QueueWise · Your service, your slot, your token.</footer>
    </AuthContext.Provider>
  );
}

function Guard({ children }) {
  const { user, loaded } = useAuth();
  if (!loaded) return <p>Checking your account…</p>;
  return user ? children : <Navigate to="/login" />;
}

function StaffGuard({ children }) {
  const { user, loaded } = useAuth();
  if (!loaded) return <p>Checking your account…</p>;
  return user?.is_staff_member ? children : <Navigate to="/services" />;
}

function Services() {
  const [data, setData] = useState({ results: [], count: 0 });
  const [q, setQ] = useState("");
  const [cat, setCat] = useState("");
  const [dept, setDept] = useState("");
  const [mode, setMode] = useState("");
  const [rating, setRating] = useState("");
  const [ordering, setOrdering] = useState("name");
  const [page, setPage] = useState(1);
  const [departments, setDepartments] = useState([]);
  const [err, setErr] = useState("");

  const load = async () => {
    try {
      let p = new URLSearchParams({ page, page_size: 5 });
      if (q) p.set("search", q);
      if (cat) p.set("category", cat);
      if (dept) p.set("department", dept);
      if (mode) p.set("mode", mode);
      if (rating) p.set("rating", rating);
      if (ordering) p.set("ordering", ordering);

      const { data } = await apiFetch(`/api/services/?${p}`);
      setData(data);
      setErr("");
    } catch (e) {
      setErr(e.message);
    }
  };

  useEffect(() => {
    apiFetch("/api/departments/")
      .then(x => setDepartments(x.data))
      .catch(() => {});
  }, []);

  useEffect(() => { load(); }, [q, cat, dept, mode, rating, ordering, page]);

  return (
    <>
      <section className="hero">
        <div>
          <p className="eyebrow">CITY SERVICES, MADE SIMPLE</p>
          <h1>Less waiting.<br /><em>More doing.</em></h1>
          <p>Book your appointment, get your token, and follow your place in the queue — all from one screen.</p>
          <a className="primary" href="#catalogue">Explore services</a>
        </div>
        <div className="hero-art">
          <div className="ticket">
            <small>YOUR QUEUE TOKEN</small>
            <strong>014</strong>
            <span>We'll keep your place.</span>
          </div>
          <div className="orb">Q</div>
        </div>
      </section>

      <section id="catalogue">
        <div className="sectionhead">
          <div>
            <p className="eyebrow">THE SERVICE BOARD</p>
            <h2>What can we help with?</h2>
          </div>
          <span>{data.count} services</span>
        </div>

        <div className="filters">
          <input placeholder="Search service or department…" value={q}
            onChange={e => { setQ(e.target.value); setPage(1); }} />

          <select value={cat} onChange={e => { setCat(e.target.value); setPage(1); }}>
            <option value="">All categories</option>
            {["Certificates", "Licences", "Property & Tax", "Health Services", "Pension Services"].map(x => <option key={x}>{x}</option>)}
          </select>

          <select value={dept} onChange={e => { setDept(e.target.value); setPage(1); }}>
            <option value="">All departments</option>
            {departments.map(x => <option key={x}>{x}</option>)}
          </select>

          <select value={mode} onChange={e => { setMode(e.target.value); setPage(1); }}>
            <option value="">All modes</option>
            <option>In Person</option>
            <option>Online</option>
          </select>

          <select value={rating} onChange={e => { setRating(e.target.value); setPage(1); }}>
            <option value="">Any rating</option>
            <option value="4">4+ stars</option>
            <option value="3">3+ stars</option>
          </select>

          <select value={ordering} onChange={e => setOrdering(e.target.value)}>
            <option value="name">Name A-Z</option>
            <option value="-fee">Price high-low</option>
            <option value="fee">Price low-high</option>
            <option value="-rating">Top rated</option>
          </select>
        </div>

        {err && <p className="error">{err}</p>}

        <div className="cards">
          {data.results.map(s => (
            <article className="service" key={s.id}>
              <div className="servicepic">
                <span>{s.category}</span>
                <img
                  src={s.image_url || s.imageUrl || "/images/service.svg"}
                  alt={s.name}
                  onError={e => {
                    e.currentTarget.onerror = null;
                    e.currentTarget.src = "/images/service.svg";
                  }}
                  style={{
                    width: "100%",
                    height: "100%",
                    objectFit: "cover",
                    display: "block"
                  }}
                />
              </div>

              <div className="servicebody">
                <small>{s.department} · {s.mode}</small>
                <h3>{s.name}</h3>
                <p>{s.description}</p>
                <div className="meta">
                  <b>₹{Number(s.fee).toFixed(0)}</b>
                  <span>{s.duration_minutes} min</span>
                  <span>★ {s.rating}</span>
                </div>
                <Link className="textlink" to={`/services/${s.id}`}>
                  View availability →
                </Link>
              </div>
            </article>
          ))}
        </div>

        <div className="pager">
          <button disabled={!data.previous} onClick={() => setPage(p => p - 1)}>← Previous</button>
          <span>Page {page}</span>
          <button disabled={!data.next} onClick={() => setPage(p => p + 1)}>Next →</button>
        </div>
      </section>
    </>
  );
}

function ServiceDetail() {
  const { id } = useParams();
  const [s, setS] = useState(null);
  const [slots, setSlots] = useState([]);
  const [day, setDay] = useState(todayISO());
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch(`/api/services/${id}/`)
      .then(x => setS(x.data))
      .catch(e => setError(e.message));
  }, [id]);

  useEffect(() => {
    apiFetch(`/api/services/${id}/availability/?date=${day}`)
      .then(x => setSlots(x.data))
      .catch(e => setError(e.message));
  }, [id, day]);

  if (error) return <p className="error">{error}</p>;
  if (!s) return <p>Loading service…</p>;

  return (
    <section className="detail">
      <Link to="/services">← All services</Link>
      <p className="eyebrow">{s.department} / {s.category}</p>
      <h1>{s.name}</h1>
      <p>{s.description}</p>
      <div className="detailstats">
        <b>₹{Number(s.fee).toFixed(2)}</b>
        <span>{s.duration_minutes} minutes</span>
        <span>{s.mode}</span>
        <span>Capacity {s.capacity_per_slot}/slot</span>
      </div>
      <h2>Choose a date and time</h2>
      <input type="date" min={todayISO()} value={day} onChange={e => setDay(e.target.value)} />
      <div className="slots">
        {slots.map(x => (
          <Link key={x.slot_time}
            className={`slot ${x.is_full ? "full" : ""}`}
            onClick={e => x.is_full && e.preventDefault()}
            to={`/services/${id}/book?date=${day}&slot=${x.slot_time}`}>
            <b>{x.slot_time}</b>
            <small>{x.is_full ? "Full" : `${x.remaining} seats left`}</small>
          </Link>
        ))}
      </div>
    </section>
  );
}

function Login() {
  const [form, setForm] = useState({ username: "", password: "" });
  const [err, setErr] = useState("");
  const { setUser, refresh } = useAuth();
  const nav = useNavigate();

  const submit = async e => {
    e.preventDefault();
    try {
      const { data } = await apiFetch("/api/users/login/", {
        method: "POST",
        body: JSON.stringify(form)
      });
      saveTokens(data.access, data.refresh);
      setUser(data.user);
      await refresh();
      nav(data.user.is_staff_member ? "/counter" : "/services");
    } catch (e) {
      setErr(e.message);
    }
  };

  return (
    <AuthForm title="Welcome back" subtitle="Sign in to manage your appointments." submit={submit} error={err}>
      <input placeholder="Username" value={form.username}
        onChange={e => setForm({ ...form, username: e.target.value })} />
      <input type="password" placeholder="Password" value={form.password}
        onChange={e => setForm({ ...form, password: e.target.value })} />
    </AuthForm>
  );
}

function Register() {
  const [f, setF] = useState({ username: "", email: "", password: "" });
  const [err, setErr] = useState("");
  const nav = useNavigate();

  const submit = async e => {
    e.preventDefault();
    try {
      await apiFetch("/api/users/register/", {
        method: "POST",
        body: JSON.stringify(f)
      });
      nav("/login");
    } catch (e) {
      setErr(e.message);
    }
  };

  return (
    <AuthForm title="Create your account" subtitle="Join the queue without standing in one." submit={submit} error={err}>
      <input placeholder="Username" value={f.username}
        onChange={e => setF({ ...f, username: e.target.value })} />
      <input placeholder="Email (optional)" value={f.email}
        onChange={e => setF({ ...f, email: e.target.value })} />
      <input type="password" placeholder="Password (minimum 6 characters)" value={f.password}
        onChange={e => setF({ ...f, password: e.target.value })} />
    </AuthForm>
  );
}

function AuthForm({ title, subtitle, submit, children, error }) {
  return (
    <form className="auth" onSubmit={submit}>
      <p className="eyebrow">QUEUEWISE ACCOUNT</p>
      <h1>{title}</h1>
      <p>{subtitle}</p>
      {children}
      {error && <p className="error">{error}</p>}
      <button className="primary">Continue</button>
    </form>
  );
}

function Book() {
  const { id } = useParams();
  const [f, setF] = useState({ visitor_name: "", visitor_phone: "", notes: "" });
  const [error, setError] = useState("");
  const nav = useNavigate();
  const params = new URLSearchParams(location.search);

  const submit = async e => {
    e.preventDefault();
    try {
      const { data } = await apiFetch("/api/bookings/", {
        method: "POST",
        body: JSON.stringify({
          service_id: Number(id),
          booking_date: params.get("date"),
          slot_time: params.get("slot"),
          ...f
        })
      });
      nav(`/bookings/${data.id}`);
    } catch (e) {
      setError(e.status === 409
        ? "This slot has just filled. Return to the slot grid and choose another time."
        : e.message);
    }
  };

  return (
    <form className="auth" onSubmit={submit}>
      <p className="eyebrow">CONFIRM YOUR VISIT</p>
      <h1>Booking details</h1>
      <p>{params.get("date")} · {params.get("slot")}</p>
      <input required placeholder="Your full name" value={f.visitor_name}
        onChange={e => setF({ ...f, visitor_name: e.target.value })} />
      <input required placeholder="Phone number" value={f.visitor_phone}
        onChange={e => setF({ ...f, visitor_phone: e.target.value })} />
      <textarea placeholder="Notes (optional)" value={f.notes}
        onChange={e => setF({ ...f, notes: e.target.value })} />
      {error && <p className="error">{error}</p>}
      <button className="primary">Get my token</button>
    </form>
  );
}

function Bookings() {
  const [rows, setRows] = useState([]);
  const load = () => apiFetch("/api/bookings/").then(x => setRows(x.data.results || x.data));

  useEffect(() => { load(); }, []);

  return (
    <section>
      <p className="eyebrow">YOUR APPOINTMENTS</p>
      <h1>My bookings</h1>
      {rows.map(b => (
        <article className="rowcard" key={b.id}>
          <b>Token #{b.token_number} · {b.service_name}</b>
          <span>{b.booking_date} · {b.slot_time}</span>
          <span className={`status ${b.status}`}>{b.status}</span>
          <Link to={`/bookings/${b.id}`}>View token →</Link>
        </article>
      ))}
    </section>
  );
}

function BookingDetail() {
  const { id } = useParams();
  const [b, setB] = useState(null);
  const nav = useNavigate();

  const load = () => apiFetch(`/api/bookings/${id}/`).then(x => setB(x.data));

  useEffect(() => {
    load();
    const t = setInterval(load, 15000);
    return () => clearInterval(t);
  }, [id]);

  if (!b) return <p>Loading token…</p>;

  return (
    <section className="tokenpanel">
      <p className="eyebrow">YOUR PLACE IN THE QUEUE</p>
      <div className="tokenbig">{b.token_number}</div>
      <h2>{b.service_name}</h2>
      <p>{b.booking_date} · {b.slot_time}</p>
      <p>Status: <b>{b.status}</b></p>
      <p>Position in queue: <b>{b.position_in_queue}</b></p>
      <p>Now serving: <b>{b.now_serving ?? "Not started"}</b></p>
      <p>Fee: ₹{Number(b.fee_charged).toFixed(2)}</p>
      {b.can_cancel && (
        <button onClick={async () => {
          await apiFetch(`/api/bookings/${id}/`, { method: "DELETE" });
          nav("/bookings");
        }}>Cancel booking</button>
      )}
    </section>
  );
}

function Counter() {
  const [queue, setQueue] = useState([]);
  const [date, setDate] = useState(todayISO());
  const [dash, setDash] = useState(null);

  const load = () => {
    apiFetch(`/api/counter/queue/?date=${date}`).then(x => setQueue(x.data));
    apiFetch(`/api/counter/dashboard/?date=${date}`).then(x => setDash(x.data));
  };

  useEffect(() => { load(); }, [date]);

  const action = async (id, kind) => {
    try {
      await apiFetch(`/api/counter/bookings/${id}/${kind}/`, { method: "POST" });
      load();
    } catch (e) {
      alert(e.message);
    }
  };

  return (
    <section>
      <p className="eyebrow">STAFF WORKSPACE</p>
      <h1>Counter dashboard</h1>
      <input type="date" value={date} onChange={e => setDate(e.target.value)} />

      {dash && (
        <div className="stats">
          {[
            ["Total", dash.total_bookings],
            ["Waiting", dash.waiting],
            ["Serving", dash.serving],
            ["Served", dash.served],
            ["Revenue", `₹${dash.revenue_today}`]
          ].map(([a, b]) => (
            <div key={a}><small>{a}</small><strong>{b}</strong></div>
          ))}
        </div>
      )}

      <h2>Live queue</h2>
      {queue.map(b => (
        <article className="rowcard" key={b.id}>
          <b>#{b.token_number} · {b.visitor_name}</b>
          <span>{b.service_name} · {b.slot_time}</span>
          <span className={`status ${b.status}`}>{b.status}</span>
          <button onClick={() => action(b.id, "advance")}>
            {b.status === "booked" ? "Check in" : b.status === "checked_in" ? "Call token" : "Mark served"}
          </button>
          {["booked", "checked_in"].includes(b.status) && (
            <button className="secondary" onClick={() => action(b.id, "no-show")}>No show</button>
          )}
        </article>
      ))}
    </section>
  );
}

export default App;
