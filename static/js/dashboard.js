document.addEventListener('DOMContentLoaded', () => {
    const vlanTableBody = document.getElementById('vlan-table-body');
    const vlanForm = document.getElementById('vlan-form');
    const vlanModal = document.getElementById('vlan-modal');
    const btnOpenModal = document.getElementById('btn-open-modal');
    const closeModal = document.querySelector('.close-modal');
    const modalTitle = document.getElementById('modal-title');
    const inputVlanId = document.getElementById('vlan-id');
    const auditLogContainer = document.getElementById('audit-log');
    const statusIndicator = document.querySelector('.status-indicator');
    const auditText = document.getElementById('global-audit-text');
    
    let isEditing = false;
    let currentVlanId = null;

    // --- Règles Réseau Cisco ---
    const RESERVED_VLANS = [1, 1002, 1003, 1004, 1005];
    const VLAN_NAME_REGEX = /^[a-zA-Z0-9_-]+$/;

    function validateNetworkRules(id, name) {
        const v_id = parseInt(id);
        if (RESERVED_VLANS.includes(v_id)) {
            showToast(`L'ID ${v_id} est réservé par Cisco.`, 'error');
            return false;
        }
        if (v_id < 1 || v_id > 4094) {
            showToast("L'ID doit être entre 1 et 4094.", 'error');
            return false;
        }
        if (!VLAN_NAME_REGEX.test(name)) {
            showToast("Nom invalide (utiliser a-z, 0-9, -, _).", 'error');
            return false;
        }
        return true;
    }

    // --- Fonctions API ---

    async function fetchVlans() {
        setAuditStatus('syncing', 'Audit: Synchronisation...');
        try {
            const response = await fetch('/api/vlans');
            const data = await response.json();
            
            if (data.error) {
                setAuditStatus('', 'Erreur Audit');
                showToast(data.error, 'error');
                return;
            }
            
            renderVlans(data);
            document.getElementById('total-vlans').textContent = data.length;
            setAuditStatus('online', 'Audit: Synchronisé');
            fetchHistory();
        } catch (error) {
            setAuditStatus('', 'Déconnecté');
            showToast('Erreur réseau', 'error');
        }
    }

    async function fetchHistory() {
        try {
            const response = await fetch('/api/history');
            const logs = await response.json();
            renderHistory(logs);
        } catch (e) { }
    }

    async function handleVlanSubmit(e) {
        e.preventDefault();
        const formData = new FormData(vlanForm);
        const v_id = formData.get('id');
        const v_name = formData.get('name');

        if (!validateNetworkRules(v_id, v_name)) return;

        const url = isEditing ? `/api/vlans/${currentVlanId}` : '/api/vlans';
        const method = isEditing ? 'PUT' : 'POST';

        showToast("Synchronisation avec le Switch...", "info");

        try {
            const response = await fetch(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ id: v_id, name: v_name })
            });
            const result = await response.json();

            if (response.ok) {
                showToast(result.success, 'success');
                closeVlanModal();
                setTimeout(fetchVlans, 1000);
            } else {
                showToast(result.error || 'Échec de l\'opération', 'error');
            }
        } catch (error) {
            showToast('Erreur serveur', 'error');
        }
    }

    // --- RÉPARTITION ET DÉLÉGATION D'ÉVÉNEMENTS (PRO) ---
    vlanTableBody.addEventListener('click', (e) => {
        // On récupère le bouton le plus proche au cas où l'utilisateur clique sur l'icône
        const btn = e.target.closest('.btn-action');
        if (!btn) return;

        const id = btn.getAttribute('data-id');
        const name = btn.getAttribute('data-name');

        if (btn.classList.contains('edit')) {
            openEditModal(id, name);
        } else if (btn.classList.contains('delete')) {
            confirmDelete(id);
        }
    });

    async function confirmDelete(id) {
        const confirmMsg = ` AUDIT RÉSEAU : Confirmez-vous la DESTRUCTION du VLAN ${id} sur l'équipement Cisco ?`;
        if (confirm(confirmMsg)) {
            showToast(`Audit: Suppression du VLAN ${id} lancée...`, "info");
            try {
                const response = await fetch(`/api/vlans/${id}`, { method: 'DELETE' });
                const result = await response.json();

                if (response.ok) {
                    showToast(result.success, 'success');
                    setTimeout(fetchVlans, 1000);
                } else {
                    showToast(result.error || 'Échec de suppression', 'error');
                }
            } catch (error) {
                showToast('Erreur serveur', 'error');
            }
        }
    }

    // --- Navigation et UI ---
    const navItems = document.querySelectorAll('.nav-item');
    const appViews = document.querySelectorAll('.app-view');
    const viewTitle = document.getElementById('view-title');

    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const viewId = item.getAttribute('data-view');
            navItems.forEach(i => i.classList.remove('active'));
            item.classList.add('active');
            appViews.forEach(view => {
                view.classList.toggle('hidden', view.id !== `view-${viewId}`);
            });

            if (viewId === 'dashboard') viewTitle.textContent = 'Tableau de Bord';
            if (viewId === 'vlans') {
                viewTitle.textContent = 'Gestion des VLANs';
                fetchVlans();
            }
            if (viewId === 'settings') viewTitle.textContent = 'Paramètres Système';
        });
    });

    function renderVlans(vlans) {
        vlanTableBody.innerHTML = vlans.map(vlan => {
            const isReserved = RESERVED_VLANS.includes(parseInt(vlan.id));
            return `
                <tr>
                    <td><strong>${vlan.id}</strong> ${isReserved ? '<i class="fas fa-lock" title="Réservé"></i>' : ''}</td>
                    <td>${vlan.name}</td>
                    <td class="actions">
                        <button class="btn-action edit" data-id="${vlan.id}" data-name="${vlan.name}" ${isReserved ? 'disabled style="opacity:0.3; pointer-events:none"' : ''}>
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn-action delete" data-id="${vlan.id}" ${isReserved ? 'disabled style="opacity:0.3; pointer-events:none"' : ''}>
                            <i class="fas fa-trash"></i>
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
    }

    function renderHistory(logs) {
        if (!logs || logs.length === 0) {
            auditLogContainer.innerHTML = '<div class="audit-entry empty">Aucun historique disponible</div>';
            return;
        }
        auditLogContainer.innerHTML = logs.map(log => `
            <div class="audit-entry ${log.status.includes('Succès') ? 'success' : 'error'}">
                <span class="time">${log.timestamp}</span>
                <span class="action">${log.action}</span> : VLAN ${log.vlan_id}
                <div style="font-size:0.75rem; color:var(--text-muted)">Statut: ${log.status}</div>
            </div>
        `).join('');
    }

    function setAuditStatus(className, text) {
        statusIndicator.className = 'status-indicator ' + className;
        auditText.textContent = text;
    }

    function openEditModal(id, name) {
        isEditing = true;
        currentVlanId = id;
        modalTitle.textContent = `Modifier le VLAN ${id}`;
        vlanForm.id.value = id;
        vlanForm.name.value = name;
        inputVlanId.disabled = true;
        vlanModal.classList.add('show');
    }

    function openCreateModal() {
        isEditing = false;
        currentVlanId = null;
        modalTitle.textContent = 'Créer un VLAN';
        vlanForm.reset();
        inputVlanId.disabled = false;
        vlanModal.classList.add('show');
    }

    const closeVlanModal = () => vlanModal.classList.remove('show');
    btnOpenModal.onclick = openCreateModal;
    closeModal.onclick = closeVlanModal;
    vlanForm.onsubmit = handleVlanSubmit;
    window.onclick = (e) => { if (e.target == vlanModal) closeVlanModal(); };

    function showToast(message, type = 'success') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `
            <div class="toast-body">
                <i class="fas ${type === 'success' ? 'fa-check-circle' : type === 'info' ? 'fa-info-circle' : 'fa-exclamation-circle'}"></i>
                <span>${message}</span>
            </div>
        `;
        container.appendChild(toast);
        setTimeout(() => {
            toast.style.opacity = '0';
            setTimeout(() => toast.remove(), 500);
        }, 4000);
    }

    fetchVlans();
    setInterval(fetchHistory, 5000); // Rafraîchir l'historique toutes les 5s
});
