/**
 * LifeLink app.js
 * Handles all fetch() calls to the FastAPI backend.
 * Resource types use lowercase enums matching the DB schema:
 *   blood | platelets | plasma | bone_marrow
 * Urgency uses: critical | moderate | low
 */

const API = window.location.origin;

/* ─── Utility ──────────────────────────────────────────────────────────── */
function flash(id, msg, ok = true) {
    const el = document.getElementById(id);
    if (!el) return;
    el.textContent = msg;
    el.className = 'alert ' + (ok ? 'alert-success' : 'alert-error');
    el.style.display = 'block';
    setTimeout(() => { el.style.display = 'none'; }, 6000);
}

function urgencyLabel(n) {
    const v = parseInt(n);
    if (v >= 8) return 'critical';
    if (v >= 4) return 'moderate';
    return 'low';
}

function resourceLabel(r) {
    return { blood: 'Blood', platelets: 'Platelets',
             plasma: 'Plasma', bone_marrow: 'Bone Marrow' }[r] || r;
}

/* ─── Donor Registration ────────────────────────────────────────────────── */
const donorForm = document.getElementById('donorForm');
if (donorForm) {
    donorForm.addEventListener('submit', async e => {
        e.preventDefault();
        const btn = document.getElementById('submitDonor');
        btn.disabled = true; btn.textContent = 'Registering…';

        const rt = document.getElementById('resource_type').value;
        const resource_types = rt === 'both' ? ['blood', 'bone_marrow'] : [rt];

        const body = {
            name:           document.getElementById('name').value.trim(),
            blood_group:    document.getElementById('blood_group').value,
            hla_type:       document.getElementById('hla_type').value.trim() || null,
            city:           document.getElementById('city').value.trim(),
            contact:        document.getElementById('contact').value.trim(),
            resource_types,
        };

        try {
            const res = await fetch(`${API}/donor`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body),
            });
            const data = await res.json();
            if (res.ok) {
                flash('donorAlert', `✓ ${data.message} (ID: ${data.donor_id})`);
                donorForm.reset();
            } else {
                flash('donorAlert', `Error: ${data.detail}`, false);
            }
        } catch {
            flash('donorAlert', 'Network error — is the server running?', false);
        } finally {
            btn.disabled = false;
            btn.innerHTML = 'Register Now <i class="fas fa-arrow-right"></i>';
        }
    });
}

/* ─── Patient Registration + Match Search ───────────────────────────────── */
let lastPatientId = null;

const searchForm = document.getElementById('searchForm');
if (searchForm) {
    searchForm.addEventListener('submit', async e => {
        e.preventDefault();
        const btn       = document.getElementById('searchBtn');
        const resultsEl = document.getElementById('searchResults');
        btn.disabled = true; btn.textContent = 'Searching…';
        resultsEl.innerHTML = '<p style="padding:2rem;text-align:center;color:var(--text-muted)">Registering patient & scanning donors…</p>';

        const resource = document.getElementById('search_resource').value;
        const urgency  = urgencyLabel(document.getElementById('p_urgency').value);

        const patient = {
            name:            document.getElementById('p_name').value.trim(),
            blood_grp_needed:document.getElementById('search_group').value || null,
            resource_needed: resource,
            hla_type_needed: document.getElementById('search_hla').value.trim() || null,
            city:            document.getElementById('search_city').value.trim(),
            phone:           document.getElementById('p_phone').value.trim(),
            urgency,
        };

        try {
            /* 1. Register patient */
            const pRes = await fetch(`${API}/patient`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(patient),
            });
            if (!pRes.ok) throw new Error((await pRes.json()).detail);
            const pData = await pRes.json();
            lastPatientId = pData.patient_id;

            /* 2. Find matching donors */
            let url = `${API}/match?city=${encodeURIComponent(patient.city)}&resource_type=${encodeURIComponent(resource)}`;
            if (patient.blood_grp_needed) url += `&blood_group=${encodeURIComponent(patient.blood_grp_needed)}`;
            if (patient.hla_type_needed)  url += `&hla_type=${encodeURIComponent(patient.hla_type_needed)}`;

            const mRes  = await fetch(url);
            const donors = await mRes.json();

            /* 3. Render */
            if (!donors.length) {
                resultsEl.innerHTML = `
                  <div style="grid-column:1/-1;text-align:center;padding:3rem;color:var(--text-muted)">
                    <i class="fas fa-user-slash" style="font-size:2.5rem;opacity:.4;display:block;margin-bottom:.8rem"></i>
                    Patient registered (ID: ${lastPatientId}), but no available donors match right now.
                  </div>`;
            } else {
                const cards = donors.map(d => `
                  <div class="glass-card">
                    <h3 style="color:var(--primary);margin-bottom:.5rem">${d.name}</h3>
                    <div style="display:flex;gap:.4rem;flex-wrap:wrap;margin-bottom:.8rem">
                      <span class="badge badge-red">${d.blood_group}</span>
                      ${d.hla_type ? `<span class="badge badge-blue">HLA: ${d.hla_type}</span>` : ''}
                    </div>
                    <p style="font-size:.88rem;color:var(--text-muted)">
                      <i class="fas fa-map-marker-alt"></i> ${d.city}
                    </p>
                    <p style="font-size:.88rem;color:var(--text-muted);margin-top:.3rem">
                      <i class="fas fa-phone"></i> ${d.phone}
                    </p>
                    <button onclick="selectDonor(${lastPatientId},${d.donor_id},'${resource}')"
                            class="btn btn-primary" style="width:100%;margin-top:1rem">
                      Select This Donor
                    </button>
                  </div>`).join('');

                resultsEl.innerHTML = `
                  <div style="grid-column:1/-1;margin-bottom:.5rem;color:var(--text-muted);font-size:.9rem">
                    Patient registered (ID: ${lastPatientId}) — ${donors.length} donor(s) found for ${resourceLabel(resource)} in ${patient.city}:
                  </div>
                  ${cards}`;
            }
        } catch (err) {
            resultsEl.innerHTML = `<div style="grid-column:1/-1;color:var(--danger);padding:1rem">${err.message}</div>`;
        } finally {
            btn.disabled = false;
            btn.innerHTML = 'Register & Search <i class="fas fa-search"></i>';
        }
    });
}

window.selectDonor = async function(patientId, donorId, resourceType) {
    if (!confirm('Confirm match? This will mark the donor as unavailable and update patient status.')) return;
    try {
        const res = await fetch(`${API}/match`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ patient_id: patientId, donor_id: donorId, resource_type: resourceType }),
        });
        const data = await res.json();
        if (res.ok) {
            alert(`✓ ${data.message}`);
            window.location.reload();
        } else {
            alert(`Error: ${data.detail}`);
        }
    } catch {
        alert('Network error.');
    }
};

/* ─── Centers / Inventory (Admin) ───────────────────────────────────────── */
if (window.location.pathname.includes('centers.html')) {
    document.addEventListener('DOMContentLoaded', loadInventory);
}
async function loadInventory() {
    const grid = document.getElementById('inventoryGrid');
    if (!grid) return;
    grid.innerHTML = '<p style="color:var(--text-muted);padding:1rem">Loading inventory…</p>';
    try {
        const res  = await fetch(`${API}/inventory`);
        const rows = await res.json();
        if (!rows.length) {
            grid.innerHTML = '<p style="color:var(--text-muted);padding:1rem">No inventory data found.</p>';
            return;
        }
        grid.innerHTML = rows.map(r => `
          <div class="glass-card" style="padding:1.2rem">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.8rem">
              <strong style="color:var(--primary)">${r.center_name}</strong>
              <span class="badge badge-green">${r.units_available} units</span>
            </div>
            <p style="font-size:.85rem;color:var(--text-muted)"><i class="fas fa-map-marker-alt"></i> ${r.city}</p>
            <div style="display:flex;gap:.4rem;margin-top:.7rem;flex-wrap:wrap">
              <span class="badge badge-blue">${resourceLabel(r.resource_type)}</span>
              <span class="badge badge-red">${r.blood_group}</span>
            </div>
          </div>`).join('');
    } catch {
        grid.innerHTML = '<p style="color:var(--danger);padding:1rem">Network error loading inventory.</p>';
    }
}
