import React, {
  useState,
  useEffect,
  useRef,
  useCallback
} from 'react';


// Navigation pages for the security operations centre.
const navigation = [
  { name: 'Overview', icon: '▦' },
  { name: 'Incidents', icon: '◈' },
  { name: 'Event Log', icon: '☷' },
  { name: 'AI Analytics', icon: '▥' },
  { name: 'Simulation Lab', icon: '▷' },
  { name: 'Settings', icon: '⚙' }
];


// Send requests to our Python FastAPI server.
async function request(path, token, method = 'GET', body) {

  const headers = {};

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  if (body) {
    headers['Content-Type'] = 'application/json';
  }

  const response = await fetch(`/api${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined
  });

  if (!response.ok) {

    const result = await response.json().catch(() => ({}));

    const message = Array.isArray(result.detail)
      ? result.detail.map(item => item.msg).join(', ')
      : result.detail;

    const error = new Error(
      message || 'Unable to connect to the server'
    );

    error.status = response.status;

    throw error;
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}


// Convert Unix timestamps into readable dates.
function formatDate(timestamp) {

  return new Date(
    timestamp * 1000
  ).toLocaleString();

}


// Convert decimal model scores into percentages.
function percentage(value) {

  return `${Math.round((value || 0) * 100)}%`;

}


// Reusable branding component.
function Brand() {

  return (
    <div className="brand">

      <div className="brand-icon">◎</div>

      <div>

        <h2>CyberShield <span>AI</span></h2>

        <small>SECURITY OPERATIONS</small>

      </div>

    </div>
  );

}


// Display severity and incident status.
function Badge({ value }) {

  return (

    <span className={`badge ${value.toLowerCase()}`}>

      <span className="badge-dot"></span>

      {value}

    </span>

  );

}


// Reusable dashboard statistics card.
function StatCard({ title, value, description, colour, icon }) {

  return (

    <article className="stat-card">

      <div className="stat-header">

        <span>{title}</span>

        <span className={`stat-icon ${colour}`}>
          {icon}
        </span>

      </div>

      <h2>{value}</h2>

      <p>{description}</p>

    </article>

  );

}


// User login and registration screen.
function Login({ onLogin }) {

  const [register, setRegister] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);


  async function handleSubmit(event) {

    event.preventDefault();

    setError('');
    setMessage('');
    setLoading(true);

    try {

      const result = await request(
        register ? '/register' : '/login',
        null,
        'POST',
        { username, password }
      );

      if (register) {

        setRegister(false);
        setPassword('');

        setMessage(
          'Account created. You can now sign in.'
        );

      } else {

        onLogin(result);

      }

    } catch (error) {

      setError(error.message);

    } finally {

      setLoading(false);

    }
  }


  return (

    <main className="login-page">

      <section className="login-intro">

        <Brand />

        <div className="login-hero">

          <div className="security-symbol">
            ◎
          </div>

          <p className="eyebrow">
            CYBERSECURITY TRAINING PLATFORM
          </p>

          <h1>
            See the signals.
            <br />
            Investigate the threats.
          </h1>

          <p>
            Monitor synthetic security events, investigate
            incidents and explore machine learning.
          </p>

        </div>

        <small>

          CyberShield AI | Developed by Ludgero De Gouveia

        </small>

      </section>


      <section className="login-form-section">

        <form
          className="login-form"
          onSubmit={handleSubmit}
        >

          <p className="eyebrow">YOUR SECURITY WORKSPACE</p>

          <h1>

            {register
              ? 'Create your account'
              : 'Welcome back'}

          </h1>

          <p>

            {register
              ? 'Create your private training workspace.'
              : 'Sign in to your security operations centre.'}

          </p>


          <label>

            Username

            <input
              type="text"
              placeholder="Enter username"
              value={username}
              required
              minLength={3}
              maxLength={40}
              autoComplete="username"
              onChange={event => setUsername(event.target.value)}
            />

          </label>


          <label>

            Password

            <input
              type="password"
              placeholder="Enter password"
              value={password}
              required
              minLength={register ? 12 : 1}
              maxLength={128}
              autoComplete={
                register ? 'new-password' : 'current-password'
              }
              onChange={event => setPassword(event.target.value)}
            />

          </label>


          {error && (

            <div className="error-message" role="alert">
              {error}
            </div>

          )}


          {message && (

            <div className="success-message" role="status">
              {message}
            </div>

          )}


          <button
            className="primary-button"
            disabled={loading}
          >

            {loading
              ? 'Please wait...'
              : register
                ? 'Create account'
                : 'Sign in'}

          </button>


          <div className="register-link">

            {register
              ? 'Already have an account?'
              : 'Do not have an account?'}

            <button
              type="button"
              className="text-button"
              onClick={() => {

                setRegister(!register);
                setPassword('');
                setError('');
                setMessage('');

              }}
            >

              {register ? 'Sign in' : 'Register'}

            </button>

          </div>

          <p className="training-label">

            Synthetic security data only

          </p>

        </form>

      </section>

    </main>

  );

}


// Chart showing synthetic security events over the last 24 hours.
function ActivityChart({ trend }) {

  const maximum = Math.max(
    4,
    Math.ceil(
      Math.max(
        1,
        ...trend.map(item => item.normal + item.suspicious)
      ) / 4
    ) * 4
  );


  return (

    <section className="panel">

      <div className="panel-header">

        <h3>Security event activity</h3>

        <p>Last 24 hours · two-hour intervals</p>

      </div>


      <div className="chart-legend">

        <span>
          <i className="normal-dot"></i>
          Normal activity
        </span>

        <span>
          <i className="suspicious-dot"></i>
          Suspicious activity
        </span>

      </div>


      <div className="activity-chart">

        <div className="chart-axis">

          {[1, 0.75, 0.5, 0.25, 0].map(number => (

            <span key={number}>
              {maximum * number}
            </span>

          ))}

        </div>


        <div className="chart-bars">

          {trend.map((item, index) => (

            <div
              className="bar-column"
              key={item.timestamp}
              title={`${formatDate(item.timestamp)}: ${item.normal} normal, ${item.suspicious} suspicious`}
            >

              <div className="bar-area">

                <div
                  className="bar-stack"
                  style={{
                    height: `${(
                      (item.normal + item.suspicious) /
                      maximum
                    ) * 100}%`
                  }}
                >

                  <div
                    className="suspicious-bar"
                    style={{ flex: item.suspicious }}
                  />

                  <div
                    className="normal-bar"
                    style={{ flex: item.normal }}
                  />

                </div>

              </div>


              <small>

                {index % 2 === 0
                  ? new Date(
                      item.timestamp * 1000
                    ).toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit'
                    })
                  : ''}

              </small>

            </div>

          ))}

        </div>

      </div>

    </section>

  );

}


// Display the incident severity distribution.
function SeverityChart({ severity }) {

  const colours = {
    Critical: '#fb647f',
    High: '#ffad58',
    Medium: '#e3ce62',
    Low: '#40cba4'
  };

  const total = Object.values(severity).reduce(
    (sum, value) => sum + value,
    0
  );

  let start = 0;

  const segments = Object.entries(severity).map(
    ([key, count]) => {

      const end = start + (
        total ? count / total * 100 : 0
      );

      const segment = `${colours[key]} ${start}% ${end}%`;

      start = end;

      return segment;
    }
  );


  return (

    <section className="panel">

      <div className="panel-header">

        <h3>Incident severity</h3>

        <p>Distribution of recorded incidents</p>

      </div>


      <div
        className="donut-chart"
        style={{

          background: total
            ? `conic-gradient(${segments.join(',')})`
            : '#263449'

        }}
        role="img"
        aria-label={
          Object.entries(severity)
            .map(([key, count]) => `${key}: ${count}`)
            .join(', ')
        }
      >

        <div className="donut-centre">

          <h2>{total}</h2>

          <small>INCIDENTS</small>

        </div>

      </div>


      <div className="severity-legend">

        {Object.entries(severity).map(([key, count]) => (

          <div key={key}>

            <Badge value={key} />

            <strong>{count}</strong>

          </div>

        ))}

      </div>

    </section>

  );

}


// Display incident records and allow users to review them.
function IncidentTable({ incidents, onReview }) {

  return (

    <div className="table-container">

      <table>

        <thead>

          <tr>

            <th>Incident</th>
            <th>Severity</th>
            <th>Status</th>
            <th>Detected</th>
            <th>Action</th>

          </tr>

        </thead>


        <tbody>

          {incidents.map(incident => (

            <tr key={incident.id}>

              <td>

                <strong>{incident.title}</strong>

                <small>{incident.source}</small>

              </td>

              <td>
                <Badge value={incident.severity} />
              </td>

              <td>
                <Badge value={incident.status} />
              </td>

              <td>
                {formatDate(incident.timestamp)}
              </td>

              <td>

                <button
                  className="text-button"
                  onClick={() => onReview(incident)}
                >

                  Review ›

                </button>

              </td>

            </tr>

          ))}


          {!incidents.length && (

            <tr>

              <td colSpan="5" className="empty-state">
                No matching incidents found.
              </td>

            </tr>

          )}

        </tbody>

      </table>

    </div>

  );

}


// Search, filter and paginate security records.
function Records({ records, type, onReview }) {

  const [search, setSearch] = useState('');
  const [severity, setSeverity] = useState('All');
  const [status, setStatus] = useState('All');
  const [page, setPage] = useState(1);

  const isIncident = type === 'Incidents';

  const filteredRecords = records.filter(record => {

    const content = Object.values(record)
      .join(' ')
      .toLowerCase();

    return (

      content.includes(search.toLowerCase()) &&

      (
        severity === 'All' ||
        record.severity === severity
      ) &&

      (
        !isIncident ||
        status === 'All' ||
        record.status === status
      )

    );
  });

  const pageSize = 12;

  const pageCount = Math.max(
    1,
    Math.ceil(filteredRecords.length / pageSize)
  );

  const currentPage = Math.min(page, pageCount);

  const visibleRecords = filteredRecords.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize
  );


  return (

    <section className="panel">

      <div className="panel-header">

        <h3>{type}</h3>

        <p>
          {isIncident
            ? 'Latest 200 security incidents'
            : 'Latest 300 security events'}
        </p>

      </div>


      <div className="filters">

        <input
          placeholder="Search records..."
          value={search}
          aria-label="Search records"
          onChange={event => {

            setSearch(event.target.value);
            setPage(1);

          }}
        />


        <select
          value={severity}
          aria-label="Filter severity"
          onChange={event => {

            setSeverity(event.target.value);
            setPage(1);

          }}
        >

          <option value="All">All severities</option>
          <option>Critical</option>
          <option>High</option>
          <option>Medium</option>
          <option>Low</option>

          {!isIncident && <option>Info</option>}

        </select>


        {isIncident && (

          <select
            value={status}
            aria-label="Filter status"
            onChange={event => {

              setStatus(event.target.value);
              setPage(1);

            }}
          >

            <option value="All">All statuses</option>
            <option>Open</option>
            <option>Investigating</option>
            <option>Resolved</option>

          </select>

        )}

      </div>


      {isIncident ? (

        <IncidentTable
          incidents={visibleRecords}
          onReview={onReview}
        />

      ) : (

        <div className="table-container">

          <table>

            <thead>

              <tr>

                <th>Event</th>
                <th>Source IP</th>
                <th>Account</th>
                <th>Severity</th>
                <th>AI Score</th>
                <th>Time</th>

              </tr>

            </thead>

            <tbody>

              {visibleRecords.map(event => (

                <tr key={event.id}>

                  <td>{event.message}</td>
                  <td>{event.source_ip}</td>
                  <td>{event.account}</td>

                  <td>
                    <Badge value={event.severity} />
                  </td>

                  <td>{percentage(event.ai_score)}</td>

                  <td>{formatDate(event.timestamp)}</td>

                </tr>

              ))}


              {!visibleRecords.length && (

                <tr>

                  <td colSpan="6" className="empty-state">
                    No matching events found.
                  </td>

                </tr>

              )}

            </tbody>

          </table>

        </div>

      )}


      <div className="pagination">

        <span>
          {filteredRecords.length} matching records
        </span>

        <div>

          <button
            className="secondary-button"
            disabled={currentPage === 1}
            onClick={() => setPage(currentPage - 1)}
          >

            Previous

          </button>

          <span>
            {currentPage} / {pageCount}
          </span>

          <button
            className="secondary-button"
            disabled={currentPage === pageCount}
            onClick={() => setPage(currentPage + 1)}
          >

            Next

          </button>

        </div>

      </div>

    </section>

  );

}


// Display the performance of the machine learning model.
function Analytics({ model }) {

  if (!model) {

    return (
      <section className="panel panel-padding">
        Loading machine learning metrics...
      </section>
    );

  }

  const matrix = model.confusion_matrix;


  return (

    <>

      <div className="information-banner">

        <strong>Synthetic model evaluation</strong>

        <p>
          This model uses fictional training data.
          Results do not represent real-world threat
          detection accuracy.
        </p>

      </div>


      <div className="stats-grid">

        {[
          ['Accuracy', model.accuracy],
          ['Precision', model.precision],
          ['Recall', model.recall],
          ['F1 Score', model.f1]
        ].map(([label, score]) => (

          <StatCard
            key={label}
            title={label}
            value={percentage(score)}
            description="Synthetic testing dataset"
            colour="blue"
            icon="%"
          />

        ))}

      </div>


      <div className="analysis-grid">

        <section className="panel">

          <div className="panel-header">

            <h3>Confusion matrix</h3>

            <p>{model.test_samples} unseen synthetic examples</p>

          </div>


          <div className="matrix">

            <div></div>
            <span>Predicted normal</span>
            <span>Predicted suspicious</span>

            <span>Actual normal</span>

            <div className="matrix-good">
              <strong>{matrix.tn}</strong>
              <small>True negative</small>
            </div>

            <div className="matrix-bad">
              <strong>{matrix.fp}</strong>
              <small>False positive</small>
            </div>


            <span>Actual suspicious</span>

            <div className="matrix-bad">
              <strong>{matrix.fn}</strong>
              <small>False negative</small>
            </div>

            <div className="matrix-good">
              <strong>{matrix.tp}</strong>
              <small>True positive</small>
            </div>

          </div>

        </section>


        <section className="panel">

          <div className="panel-header">

            <h3>Model information</h3>

          </div>

          <dl className="details">

            <dt>Algorithm</dt>
            <dd>Logistic Regression</dd>

            <dt>Training samples</dt>
            <dd>{model.training_samples}</dd>

            <dt>Testing samples</dt>
            <dd>{model.test_samples}</dd>

            <dt>Data source</dt>
            <dd>Synthetic examples</dd>

            <dt>Random seed</dt>
            <dd>42</dd>

          </dl>

        </section>

      </div>

    </>

  );

}


// Provide safe fictional security scenarios.
function SimulationLab({ onSimulate, loading }) {

  const scenarios = [

    {
      id: 'normal',
      title: 'Normal activity',
      description: 'Generate eight successful fictional user logins.'
    },

    {
      id: 'brute_force',
      title: 'Repeated login failures',
      description: 'Generate fictional repeated authentication failures.'
    },

    {
      id: 'distributed',
      title: 'Distributed login failures',
      description: 'Generate fictional failures across multiple sources.'
    },

    {
      id: 'endpoint',
      title: 'Endpoint warning',
      description: 'Generate a synthetic endpoint protection warning.'
    }

  ];


  return (

    <>

      <div className="information-banner">

        <strong>Safe and isolated training environment</strong>

        <p>
          These simulations create database records only.
          They do not send network attacks or contact
          real systems.
        </p>

      </div>


      <div className="scenario-grid">

        {scenarios.map(scenario => (

          <section
            className="panel scenario-card"
            key={scenario.id}
          >

            <h3>{scenario.title}</h3>

            <p>{scenario.description}</p>

            <button
              className="primary-button"
              disabled={loading}
              onClick={() => onSimulate(scenario.id)}
            >

              {loading
                ? 'Generating...'
                : 'Generate events'}

            </button>

          </section>

        ))}

      </div>

    </>

  );

}


// Incident investigation dialog.
function IncidentDialog({ incident, onClose, onSave, loading }) {

  const [status, setStatus] = useState(incident.status);

  const dialogRef = useRef(null);


  useEffect(() => {

    const dialog = dialogRef.current;

    dialog.showModal();

    return () => dialog.close();

  }, []);


  return (

    <dialog
      className="incident-dialog"
      ref={dialogRef}
      onCancel={event => {

        event.preventDefault();
        onClose();

      }}
    >

      <div className="dialog-heading">

        <h2>{incident.title}</h2>

        <button
          className="secondary-button"
          onClick={onClose}
          aria-label="Close incident"
        >

          ×

        </button>

      </div>


      <Badge value={incident.severity} />

      <p>{incident.description}</p>

      <dl className="details">

        <dt>Source</dt>
        <dd>{incident.source}</dd>

        <dt>Detected</dt>
        <dd>{formatDate(incident.timestamp)}</dd>

        <dt>AI risk score</dt>
        <dd>{percentage(incident.ai_score)}</dd>

      </dl>


      <label>

        Incident status

        <select
          value={status}
          onChange={event => setStatus(event.target.value)}
        >

          <option>Open</option>
          <option>Investigating</option>
          <option>Resolved</option>

        </select>

      </label>


      <div className="dialog-actions">

        <button
          className="secondary-button"
          onClick={onClose}
        >

          Cancel

        </button>

        <button
          className="primary-button"
          disabled={loading}
          onClick={() => onSave(incident.id, status)}
        >

          {loading ? 'Saving...' : 'Save changes'}

        </button>

      </div>

    </dialog>

  );

}


// Main CyberShield AI application.
export default function App() {

  // Authentication is kept in memory rather than local storage.
  const [session, setSession] = useState(null);

  const [page, setPage] = useState('Overview');
  const [dashboard, setDashboard] = useState(null);
  const [model, setModel] = useState(null);

  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  const [loading, setLoading] = useState(false);
  const [connected, setConnected] = useState(false);

  const [incident, setIncident] = useState(null);
  const [theme, setTheme] = useState('dark');
  const [menuOpen, setMenuOpen] = useState(false);

  const token = session?.token;

  const activeToken = useRef(token);
  activeToken.current = token;


  // Retrieve the latest dashboard data.
  const refreshDashboard = useCallback(async () => {

    if (!token) return;

    try {

      const data = await request('/dashboard', token);

      // Ignore responses from a previous session.
      if (activeToken.current !== token) return;

      setDashboard(data);
      setConnected(true);
      setError('');

    } catch (error) {

      if (activeToken.current !== token) return;

      setConnected(false);
      setError(error.message);

      if (error.status === 401) {

        setSession(null);
        setDashboard(null);

      }
    }

  }, [token]);


  // Automatically refresh the dashboard every eight seconds.
  useEffect(() => {

    if (!token) return;

    let cancelled = false;

    refreshDashboard();

    request('/model', token)
      .then(data => {

        if (!cancelled) setModel(data);

      })
      .catch(error => {

        if (!cancelled) setError(error.message);

      });

    const interval = setInterval(
      refreshDashboard,
      8000
    );

    return () => {

      cancelled = true;
      clearInterval(interval);

    };

  }, [token, refreshDashboard]);


  function handleLogin(result) {

    setDashboard(null);
    setModel(null);
    setError('');
    setMessage('');
    setPage('Overview');
    setSession(result);

  }


  async function handleLogout() {

    try {

      await request('/logout', token, 'POST');

    } catch (error) {

      console.error(error.message);

    } finally {

      setSession(null);
      setDashboard(null);
      setModel(null);
      setIncident(null);
      setConnected(false);

    }
  }


  // Run a synthetic simulation.
  async function handleSimulation(scenario) {

    try {

      setLoading(true);

      const result = await request(
        '/simulate',
        token,
        'POST',
        { scenario }
      );

      await refreshDashboard();

      setMessage(result.message);

    } catch (error) {

      setError(error.message);

    } finally {

      setLoading(false);

    }
  }


  // Update an incident's investigation status.
  async function saveIncident(id, status) {

    try {

      setLoading(true);

      await request(
        `/incidents/${id}`,
        token,
        'PATCH',
        { status }
      );

      setIncident(null);

      await refreshDashboard();

      setMessage('Incident successfully updated.');

    } catch (error) {

      setError(error.message);

    } finally {

      setLoading(false);

    }
  }


  // Download a CSV incident report.
  async function downloadReport() {

    try {

      const response = await fetch('/api/report', {

        headers: {
          Authorization: `Bearer ${token}`
        }

      });

      if (!response.ok) {

        throw new Error('Unable to download report');

      }

      const blob = await response.blob();

      const url = URL.createObjectURL(blob);

      const link = document.createElement('a');

      link.href = url;
      link.download = 'cybershield-report.csv';

      link.click();

      setTimeout(() => URL.revokeObjectURL(url), 1000);

      setMessage('Incident report downloaded.');

    } catch (error) {

      setError(error.message);

    }
  }


  // Display the login page until the user authenticates.
  if (!session) {

    return <Login onLogin={handleLogin} />;

  }


  return (

    <div className={`app-container ${theme}-theme`}>

      {menuOpen && (

        <button
          className="mobile-overlay"
          aria-label="Close navigation"
          onClick={() => setMenuOpen(false)}
        />

      )}


      <aside className={`sidebar ${menuOpen ? 'open' : ''}`}>

        <Brand />

        <p className="navigation-label">WORKSPACE</p>


        <nav>

          {navigation.map(item => (

            <button
              key={item.name}
              className={
                page === item.name ? 'nav-button active' : 'nav-button'
              }
              onClick={() => {

                setPage(item.name);
                setMenuOpen(false);
                setMessage('');

              }}
            >

              <span>{item.icon}</span>
              {item.name}

            </button>

          ))}

        </nav>


        <div className="sidebar-bottom">

          <div className="connection-status">

            <span className={
              connected ? 'online-dot' : 'offline-dot'
            }></span>

            {connected ? 'Backend connected' : 'Backend offline'}

          </div>


          <div className="user-profile">

            <div className="avatar">

              {session.username.slice(0, 2).toUpperCase()}

            </div>

            <div>

              <strong>{session.username}</strong>

              <small>Security analyst</small>

            </div>

          </div>


          <button
            className="secondary-button"
            onClick={handleLogout}
          >

            Sign out

          </button>

        </div>

      </aside>


      <main className="workspace">

        <header className="topbar">

          <div className="breadcrumb">

            <button
              className="secondary-button menu-button"
              onClick={() => setMenuOpen(true)}
              aria-label="Open navigation"
            >

              ☰

            </button>

            <span>Workspace / </span>
            <strong>{page}</strong>

          </div>


          <div className="topbar-actions">

            <span className={
              connected ? 'online-dot' : 'offline-dot'
            }></span>

            <span>{connected ? 'Online' : 'Offline'}</span>

            <button
              className="secondary-button"
              onClick={() => setTheme(
                theme === 'dark' ? 'light' : 'dark'
              )}
              aria-label="Change theme"
            >

              {theme === 'dark' ? '☀' : '☾'}

            </button>

          </div>

        </header>


        <div className="workspace-content">

          <div className="page-heading">

            <div>

              <h1>{page === 'Overview'
                ? 'Security overview'
                : page}
              </h1>

              <p>CyberShield AI security operations centre</p>

            </div>


            <div className="heading-actions">

              <button
                className="secondary-button"
                onClick={refreshDashboard}
              >

                ↻ Refresh

              </button>

              <button
                className="primary-button"
                onClick={downloadReport}
              >

                ↓ Export CSV

              </button>

            </div>

          </div>


          {error && (

            <div className="error-message" role="alert">

              {error}

            </div>

          )}


          {message && (

            <div className="success-message" role="status">

              {message}

            </div>

          )}


          {!dashboard ? (

            <div className="panel panel-padding">

              Connecting to the Python backend...

            </div>

          ) : (

            <>

              {page === 'Overview' && (

                <>

                  <div className="information-banner">

                    <div>

                      <strong>Security training environment</strong>

                      <p>All security events are synthetic.</p>

                    </div>

                    <button
                      className="secondary-button"
                      onClick={() => setPage('Simulation Lab')}
                    >

                      Simulation lab ›

                    </button>

                  </div>


                  <div className="stats-grid">

                    <StatCard
                      title="Total Events"
                      value={dashboard.stats.total_events}
                      description="Recorded security events"
                      colour="blue"
                      icon="≋"
                    />

                    <StatCard
                      title="Active Incidents"
                      value={dashboard.stats.active}
                      description="Awaiting investigation"
                      colour="orange"
                      icon="◈"
                    />

                    <StatCard
                      title="High / Critical"
                      value={dashboard.stats.critical}
                      description="Priority incidents"
                      colour="red"
                      icon="!"
                    />

                    <StatCard
                      title="Resolved Incidents"
                      value={dashboard.stats.resolved}
                      description="Completed investigations"
                      colour="green"
                      icon="✓"
                    />

                  </div>


                  <div className="analysis-grid">

                    <ActivityChart trend={dashboard.trend} />

                    <SeverityChart severity={dashboard.severity} />

                  </div>


                  <section className="panel">

                    <div className="panel-header row-header">

                      <div>

                        <h3>Recent incidents</h3>

                        <p>Latest security detections</p>

                      </div>

                      <button
                        className="text-button"
                        onClick={() => setPage('Incidents')}
                      >

                        View all ›

                      </button>

                    </div>

                    <IncidentTable
                      incidents={dashboard.incidents.slice(0, 5)}
                      onReview={setIncident}
                    />

                  </section>

                </>

              )}


              {page === 'Incidents' && (

                <Records
                  key="incidents"
                  records={dashboard.incidents}
                  type="Incidents"
                  onReview={setIncident}
                />

              )}


              {page === 'Event Log' && (

                <Records
                  key="events"
                  records={dashboard.events}
                  type="Event Log"
                />

              )}


              {page === 'AI Analytics' && (

                <Analytics model={model} />

              )}


              {page === 'Simulation Lab' && (

                <SimulationLab
                  onSimulate={handleSimulation}
                  loading={loading}
                />

              )}


              {page === 'Settings' && (

                <section className="panel panel-padding">

                  <h3>Account and preferences</h3>

                  <dl className="details">

                    <dt>Username</dt>
                    <dd>{session.username}</dd>

                    <dt>Workspace</dt>
                    <dd>Private training environment</dd>

                    <dt>Theme</dt>
                    <dd>{theme}</dd>

                  </dl>

                  <button
                    className="secondary-button"
                    onClick={() => setTheme(
                      theme === 'dark' ? 'light' : 'dark'
                    )}
                  >

                    Change appearance

                  </button>

                </section>

              )}

            </>

          )}


          <footer>

            CyberShield AI · Developed by Ludgero De Gouveia
            · Synthetic training platform

          </footer>

        </div>

      </main>


      {incident && (

        <IncidentDialog
          key={incident.id}
          incident={incident}
          onClose={() => setIncident(null)}
          onSave={saveIncident}
          loading={loading}
        />

      )}

    </div>

  );

}
