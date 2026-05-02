/**
 * LifeLink Frontend Application Logic
 */

const API_BASE_URL = window.location.origin;

// Setup utility functions
function showAlert(id, message, isError = false) {
    const alertEl = document.getElementById(id);
    if (!alertEl) return;
    
    alertEl.textContent = message;
    alertEl.style.display = 'block';
    
    if (isError) {
        alertEl.classList.remove('alert-success');
        alertEl.classList.add('alert-error');
    } else {
        alertEl.classList.remove('alert-error');
        alertEl.classList.add('alert-success');
    }
    
    setTimeout(() => {
        alertEl.style.display = 'none';
    }, 5000);
}

// Donor Registration Form Handler
const donorForm = document.getElementById('donorForm');
if (donorForm) {
    donorForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const submitBtn = document.getElementById('submitDonor');
        submitBtn.disabled = true;
        submitBtn.innerHTML = 'Registering...';
        
        const formData = {
            name: document.getElementById('name').value,
            blood_group: document.getElementById('blood_group').value,
            city: document.getElementById('city').value,
            contact: document.getElementById('contact').value,
            resource_type: document.getElementById('resource_type').value
        };

        try {
            const response = await fetch(`${API_BASE_URL}/donors/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });
            
            if (response.ok) {
                showAlert('donorAlert', 'Donor successfully registered! Thank you for choosing to save lives.');
                donorForm.reset();
            } else {
                const errorData = await response.json();
                showAlert('donorAlert', `Error: ${errorData.detail || 'Could not register donor'}`, true);
            }
        } catch (error) {
            showAlert('donorAlert', 'Network Error: Cannot reach server.', true);
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = 'Register Now <i class="fas fa-arrow-right"></i>';
        }
    });
}

// Patient Search Form Handler
const searchForm = document.getElementById('searchForm');
if (searchForm) {
    searchForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const searchBtn = document.getElementById('searchBtn');
        searchBtn.innerHTML = 'Searching...';
        
        const resultsContainer = document.getElementById('searchResults');
        resultsContainer.innerHTML = '<div style="text-align:center; padding: 2rem;">Searching database...</div>';
        
        const bloodGroup = document.getElementById('search_group').value;
        const city = document.getElementById('search_city').value;
        
        // Build query params
        let url = `${API_BASE_URL}/donors/search/blood?blood_group=${encodeURIComponent(bloodGroup)}`;
        if (city) {
            url += `&city=${encodeURIComponent(city)}`;
        }
        
        try {
            const response = await fetch(url);
            
            if (response.ok) {
                const donors = await response.json();
                
                if (donors.length === 0) {
                    resultsContainer.innerHTML = `
                        <div style="grid-column: 1 / -1; text-align: center; padding: 3rem; color: var(--text-muted);">
                            <i class="fas fa-search-minus" style="font-size: 3rem; margin-bottom: 1rem; opacity: 0.5;"></i>
                            <p>No matching donors found. Please try adjusting your criteria.</p>
                        </div>
                    `;
                } else {
                    let html = '';
                    donors.forEach(donor => {
                        html += `
                            <div class="glass-card" style="padding: 1.5rem;">
                                <h3 style="margin-bottom: 0.5rem; color: var(--primary);">${donor.name}</h3>
                                <div style="display: flex; gap: 0.5rem; margin-bottom: 1rem;">
                                    <span class="badge badge-red">${donor.blood_group}</span>
                                </div>
                                <p style="color: var(--text-muted); font-size: 0.9rem; margin-bottom: 0.5rem;">
                                    <i class="fas fa-map-marker-alt"></i> ${donor.city}
                                </p>
                                <p style="color: var(--text-muted); font-size: 0.9rem;">
                                    <i class="fas fa-phone"></i> ${donor.phone}
                                </p>
                                <a href="tel:${donor.phone}" class="btn btn-secondary" style="width: 100%; margin-top: 1rem; padding: 0.5rem;">
                                    Contact Donor
                                </a>
                            </div>
                        `;
                    });
                    resultsContainer.innerHTML = html;
                }
            } else {
                resultsContainer.innerHTML = `<div style="grid-column: 1 / -1; color: var(--danger);">Error fetching results.</div>`;
            }
        } catch (error) {
            resultsContainer.innerHTML = `<div style="grid-column: 1 / -1; color: var(--danger);">Network error: Cannot reach server.</div>`;
        } finally {
            searchBtn.innerHTML = 'Search Matches <i class="fas fa-search"></i>';
        }
    });
}

// Fetch Centers on Load (if on centers page)
if (window.location.pathname.includes('centers.html')) {
    document.addEventListener('DOMContentLoaded', async () => {
        const resultsContainer = document.querySelector('.results-grid');
        if (!resultsContainer) return;
        
        resultsContainer.innerHTML = '<div style="grid-column: 1 / -1; text-align:center; padding: 2rem;">Loading centers from database...</div>';
        
        try {
            const response = await fetch(`${API_BASE_URL}/centers/`);
            if (response.ok) {
                const centers = await response.json();
                
                if (centers.length === 0) {
                    resultsContainer.innerHTML = `
                        <div style="grid-column: 1 / -1; text-align: center; padding: 3rem; color: var(--text-muted);">
                            <p>No partnered centers found in the database.</p>
                        </div>
                    `;
                } else {
                    let html = '';
                    centers.forEach(center => {
                        html += `
                            <div class="glass-card">
                                <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                                    <h3 style="color: var(--primary);">${center.name}</h3>
                                    <span class="badge badge-red"><i class="fas fa-star"></i> Verified</span>
                                </div>
                                <p style="color: var(--text-muted); margin-bottom: 0.5rem;">
                                    <i class="fas fa-map-marker-alt" style="width: 20px;"></i> ${center.city}
                                </p>
                                <p style="color: var(--text-muted); margin-bottom: 1.5rem;">
                                    <i class="fas fa-phone" style="width: 20px;"></i> ${center.phone || 'N/A'}
                                </p>
                                <div style="display: flex; gap: 0.5rem;">
                                    <span class="badge" style="background: rgba(255,255,255,0.1); text-transform: capitalize;">
                                        ${center.type.replace('_', ' ')}
                                    </span>
                                </div>
                            </div>
                        `;
                    });
                    resultsContainer.innerHTML = html;
                }
            } else {
                resultsContainer.innerHTML = `<div style="grid-column: 1 / -1; color: var(--danger);">Error loading centers.</div>`;
            }
        } catch (error) {
            resultsContainer.innerHTML = `<div style="grid-column: 1 / -1; color: var(--danger);">Network error: Cannot reach server.</div>`;
        }
    });
}
