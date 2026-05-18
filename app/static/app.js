const state = {
  token: localStorage.getItem("carecontext.token") || "",
  user: JSON.parse(localStorage.getItem("carecontext.user") || "null"),
};

const $ = (id) => document.getElementById(id);

function setFreshDemoNhsNumber() {
  $("nhsNumber").value = String(Date.now()).slice(-10);
}

function authHeaders() {
  return state.token ? { Authorization: `Bearer ${state.token}` } : {};
}

function showToast(message, isError = false) {
  const toast = $("toast");
  toast.textContent = message;
  toast.classList.toggle("error", isError);
  toast.classList.add("show");
  window.setTimeout(() => toast.classList.remove("show"), 3200);
}

function setSession(user) {
  state.user = user;
  $("sessionLabel").textContent = user ? `${user.username} (${user.role})` : "Signed out";
  localStorage.setItem("carecontext.user", JSON.stringify(user));
}

function clearSession() {
  state.token = "";
  state.user = null;
  localStorage.removeItem("carecontext.token");
  localStorage.removeItem("carecontext.user");
  $("sessionLabel").textContent = "Signed out";
}

async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...authHeaders(),
      ...(options.headers || {}),
    },
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(body.detail || `Request failed with ${response.status}`);
  }
  return body;
}

async function login(username, password) {
  const token = await request("/auth/token", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
  state.token = token.access_token;
  localStorage.setItem("carecontext.token", state.token);
  const user = await request("/auth/me");
  setSession(user);
  showToast(`Signed in as ${user.role}`);
}

function syncPatientIds(id) {
  $("consentPatientId").value = id;
  $("encounterPatientId").value = id;
  $("summaryPatientId").value = id;
  $("auditPatientId").value = id;
}

function renderSummary(summary) {
  $("summaryCard").classList.remove("empty");
  $("summaryCard").innerHTML = `
    <div class="summary-meta">
      <span class="pill">Patient ${summary.patient_id}</span>
      <span class="pill">${summary.llm_provider}</span>
      <span class="pill">${summary.redaction_count} redactions</span>
    </div>
    <p>${summary.summary}</p>
  `;
}

function renderAudit(events) {
  if (!events.length) {
    $("auditList").innerHTML = '<span class="muted">No audit events found.</span>';
    return;
  }
  $("auditList").innerHTML = events
    .map(
      (event) => `
        <article class="audit-event">
          <strong>${event.action}</strong>
          <span>Actor: ${event.actor_id} | Purpose: ${event.purpose}</span>
        </article>
      `,
    )
    .join("");
}

$("loginForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await login($("username").value, $("password").value);
  } catch (error) {
    showToast(error.message, true);
  }
});

$("clinicianLogin").addEventListener("click", () => {
  $("username").value = "clinician@example.com";
  $("password").value = "clinician-demo";
  setFreshDemoNhsNumber();
});

$("adminLogin").addEventListener("click", () => {
  $("username").value = "admin@example.com";
  $("password").value = "admin-demo";
  setFreshDemoNhsNumber();
});

$("logoutButton").addEventListener("click", () => {
  clearSession();
  showToast("Signed out");
});

$("patientForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const patient = await request("/patients", {
      method: "POST",
      body: JSON.stringify({
        full_name: $("fullName").value,
        date_of_birth: $("dateOfBirth").value,
        nhs_number: $("nhsNumber").value,
      }),
    });
    syncPatientIds(patient.id);
    showToast(`Created patient ${patient.id}`);
  } catch (error) {
    showToast(error.message, true);
  }
});

$("consentForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const patientId = $("consentPatientId").value;
    await request(`/patients/${patientId}/consents`, {
      method: "POST",
      body: JSON.stringify({
        scope: "llm_context_summary",
        granted: true,
        lawful_basis: $("lawfulBasis").value,
      }),
    });
    showToast("Consent recorded");
  } catch (error) {
    showToast(error.message, true);
  }
});

$("encounterForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const patientId = $("encounterPatientId").value;
    await request(`/patients/${patientId}/encounters`, {
      method: "POST",
      body: JSON.stringify({
        clinician_id: $("clinicianId").value,
        note: $("encounterNote").value,
      }),
    });
    showToast("Encounter saved");
  } catch (error) {
    showToast(error.message, true);
  }
});

$("summaryForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const patientId = $("summaryPatientId").value;
    const summary = await request(`/patients/${patientId}/context-summary`, {
      method: "POST",
      body: JSON.stringify({
        clinician_id: $("clinicianId").value,
        reason: $("summaryReason").value,
      }),
    });
    renderSummary(summary);
    showToast("Summary generated");
  } catch (error) {
    showToast(error.message, true);
  }
});

$("loadAudit").addEventListener("click", async () => {
  try {
    const patientId = $("auditPatientId").value;
    const path = patientId ? `/audit-events?patient_id=${patientId}` : "/audit-events";
    renderAudit(await request(path));
  } catch (error) {
    showToast(error.message, true);
  }
});

if (state.user) {
  setSession(state.user);
}

setFreshDemoNhsNumber();
