const API_BASE = '/api';

const app = {
    token: localStorage.getItem('nekobank_token'),
    
    init() {
        this.bindEvents();
        if (this.token) {
            this.loadDashboard();
        } else {
            this.showView('login-view');
        }
    },

    bindEvents() {
        document.getElementById('login-form').addEventListener('submit', this.handleLogin.bind(this));
        document.getElementById('logout-btn').addEventListener('click', this.handleLogout.bind(this));
        document.getElementById('deposit-form').addEventListener('submit', this.handleDeposit.bind(this));
        document.getElementById('withdraw-form').addEventListener('submit', this.handleWithdraw.bind(this));
        document.getElementById('transfer-form').addEventListener('submit', this.handleTransfer.bind(this));
    },

    showView(viewId) {
        document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
        document.querySelectorAll('.view').forEach(v => v.classList.add('hidden'));
        
        const view = document.getElementById(viewId);
        view.classList.remove('hidden');
        view.classList.add('active');
    },

    showNotification(message, type = 'error') {
        const notif = document.getElementById('notification');
        notif.textContent = message;
        notif.className = type;
        
        setTimeout(() => {
            notif.classList.add('hidden');
        }, 4000);
    },

    async request(endpoint, method = 'GET', body = null) {
        const headers = { 'Content-Type': 'application/json' };
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        try {
            const response = await fetch(`${API_BASE}${endpoint}`, {
                method,
                headers,
                body: body ? JSON.stringify(body) : null
            });
            const data = await response.json();
            
            if (!response.ok) {
                if (response.status === 401 || response.status === 403) {
                    this.handleLogout();
                }
                throw new Error(data.detail || 'Ocurrió un error');
            }
            return data;
        } catch (error) {
            this.showNotification(error.message, 'error');
            throw error;
        }
    },

    async handleLogin(e) {
        e.preventDefault();
        const accountNumber = document.getElementById('account-number').value;
        const pin = document.getElementById('pin').value;

        try {
            const data = await this.request('/auth/login', 'POST', { account_number: accountNumber, pin });
            this.token = data.token;
            localStorage.setItem('nekobank_token', this.token);
            e.target.reset();
            this.loadDashboard();
        } catch (error) {
            // error already handled in request
        }
    },

    handleLogout() {
        this.token = null;
        localStorage.removeItem('nekobank_token');
        this.showView('login-view');
        this.showNotification('Sesión cerrada correctamente.', 'success');
    },

    async loadDashboard() {
        try {
            const user = await this.request('/me');
            document.getElementById('user-name').textContent = user.owner_name;
            document.getElementById('account-badge-number').textContent = user.account_number;
            this.updateBalance(user.balance);
            this.showView('dashboard-view');
        } catch (error) {
            // Error handled
        }
    },

    updateBalance(balance) {
        const formatted = new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP' }).format(balance);
        document.getElementById('balance-amount').textContent = formatted;
    },

    async handleDeposit(e) {
        e.preventDefault();
        const amount = parseFloat(document.getElementById('deposit-amount').value);
        try {
            const tx = await this.request('/deposit', 'POST', { amount });
            e.target.reset();
            this.showReceipt(tx.id);
        } catch (error) {}
    },

    async handleWithdraw(e) {
        e.preventDefault();
        const amount = parseFloat(document.getElementById('withdraw-amount').value);
        try {
            const tx = await this.request('/withdraw', 'POST', { amount });
            e.target.reset();
            this.showReceipt(tx.id);
        } catch (error) {}
    },

    async handleTransfer(e) {
        e.preventDefault();
        const amount = parseFloat(document.getElementById('transfer-amount').value);
        const target = document.getElementById('transfer-target').value;
        try {
            const tx = await this.request('/transfer', 'POST', { amount, target_account_number: target });
            e.target.reset();
            this.showReceipt(tx.id);
        } catch (error) {}
    },

    async loadHistory() {
        try {
            const txs = await this.request('/transactions');
            const list = document.getElementById('history-list');
            list.innerHTML = '';
            
            if (txs.length === 0) {
                list.innerHTML = '<div style="text-align: center; color: var(--text-secondary); padding: 20px;">No hay movimientos.</div>';
                return;
            }

            txs.forEach(tx => {
                const item = document.createElement('div');
                item.className = 'history-item';
                item.onclick = () => this.showReceipt(tx.id);
                
                let typeName = '';
                let amountClass = '';
                let prefix = '';
                
                if (tx.type === 'deposit') {
                    typeName = 'Depósito'; amountClass = 'amount-positive'; prefix = '+';
                } else if (tx.type === 'withdrawal') {
                    typeName = 'Retiro'; amountClass = 'amount-negative'; prefix = '-';
                } else if (tx.type === 'transfer_out') {
                    typeName = 'Transferencia Enviada'; amountClass = 'amount-negative'; prefix = '-';
                } else if (tx.type === 'transfer_in') {
                    typeName = 'Transferencia Recibida'; amountClass = 'amount-positive'; prefix = '+';
                }

                const date = new Date(tx.created_at).toLocaleString('es-CO');
                const amount = new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP' }).format(tx.amount);

                item.innerHTML = `
                    <div class="history-info">
                        <span class="history-type">${typeName}</span>
                        <span class="history-date">${date}</span>
                    </div>
                    <div class="history-amount ${amountClass}">${prefix} ${amount}</div>
                `;
                list.appendChild(item);
            });
        } catch (error) {}
    },

    async showReceipt(txId) {
        try {
            const receipt = await this.request(`/receipt/${txId}`);
            const container = document.getElementById('receipt-details');
            
            let typeName = receipt.type;
            if (receipt.type === 'deposit') typeName = 'Depósito';
            if (receipt.type === 'withdrawal') typeName = 'Retiro';
            if (receipt.type === 'transfer_out') typeName = 'Transferencia Enviada';
            if (receipt.type === 'transfer_in') typeName = 'Transferencia Recibida';

            const formatMoney = (val) => new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP' }).format(val);

            let html = `
                <div class="receipt-row"><span class="label">ID Transacción:</span><span>#${receipt.id}</span></div>
                <div class="receipt-row"><span class="label">Fecha:</span><span>${new Date(receipt.created_at).toLocaleString('es-CO')}</span></div>
                <div class="receipt-row"><span class="label">Operación:</span><span>${typeName}</span></div>
                <div class="receipt-row"><span class="label">Cuenta Origen:</span><span>${receipt.account_number}</span></div>
            `;

            if (receipt.target_account_number) {
                html += `<div class="receipt-row"><span class="label">Cuenta Destino:</span><span>${receipt.target_account_number}</span></div>`;
            }

            html += `
                <div class="receipt-row"><span class="label">Detalle:</span><span>${receipt.description}</span></div>
                <div class="receipt-row total"><span class="label">Monto:</span><span>${formatMoney(receipt.amount)}</span></div>
                <div class="receipt-row"><span class="label">Saldo Anterior:</span><span>${formatMoney(receipt.previous_balance)}</span></div>
                <div class="receipt-row"><span class="label">Saldo Actual:</span><span>${formatMoney(receipt.new_balance)}</span></div>
            `;

            container.innerHTML = html;
            this.showView('receipt-view');
            
            // Reload dashboard data in background so balance is updated when returning
            const user = await this.request('/me');
            this.updateBalance(user.balance);

        } catch (error) {}
    }
};

document.addEventListener('DOMContentLoaded', () => {
    app.init();
});
